"""Tests for the sp493/classifier robustness-check pipeline. Tiny synthetic data only; offline test encoder."""
import csv
import gzip
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sp493" / "classifier"))
import clf_common as cc  # noqa: E402
import make_comparison_table  # noqa: E402
import prepare_labels  # noqa: E402
import score_full_corpus  # noqa: E402
import train_evaluate  # noqa: E402

AI = ["We launched a generative AI assistant for our service teams.",
      "Machine learning models now help us price risk.",
      "Our AI copilot drafts responses for advisors.",
      "Customers are adopting our artificial intelligence platform quickly.",
      "We are training large language models on our own data."]
NOT_AI = ["Revenue grew eight percent in the quarter.",
          "Our operating model keeps costs low across regions.",
          "We opened twelve new stores during the period.",
          "Free cash flow improved on working capital gains.",
          "The model year lineup sold well at dealers."]
SECRET = "Zyxwv synthetic marker sentence"   # must never appear in results/


def write(path, rows, fields=None):
    fields = fields or list(rows[0])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def quiet(fn, *a, **k):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        return fn(*a, **k)


def synthetic_sample(d, n_firms=16, per_firm=10):
    """Key, sample text, two coder files, adjudication; every unit labeled identically by both coders."""
    key, sample, c1, c2, adj = [], [], [], [], []
    i = 0
    for f in range(n_firms):
        for j in range(per_firm):
            i += 1
            uid, y = f"V{i:04d}", (i % 2)
            text = (AI if y else NOT_AI)[(i // 2) % 5] + f" {SECRET} {i}."
            tier = ("core" if j % 3 else "weak") if y else ("weak" if j % 4 == 0 else "none")
            key.append({"unit_id": uid, "source_unit_id": f"T{f:02d}_2023Q1_{j}", "ticker": f"T{f:02d}",
                        "calendar_year": "2023" if j % 2 else "2021", "calendar_quarter": "1",
                        "period": "post" if j % 2 else "pre", "source_tier": ["fool", "secondary"][f % 2],
                        "filter_tier": tier, "matched_terms": "model (bare)" if tier == "weak" else "AI",
                        "cell_population": "100", "cell_sample": "10", "weight": str(1 + (j % 3))})
            row = {"unit_id": uid, "ticker": f"T{f:02d}", "previous_unit": "Thanks, operator.", "text": text,
                   "next_unit": "Next question please.", "coder1_about_ai": "", "coder1_tone": "",
                   "coder1_notes": "", "coder2_about_ai": "", "coder2_tone": "", "coder2_notes": ""}
            sample.append(dict(row))
            c1.append({**row, "coder1_about_ai": str(y)})
            c2.append({**row, "coder2_about_ai": str(y)})
            adj.append({"unit_id": uid, "adjudicated_about_ai": str(y), "exclude": "", "exclusion_reason": ""})
    paths = {k: d / f"{k}.csv" for k in ("key", "sample", "c1", "c2", "adj")}
    for k, rows in zip(paths, (key, sample, c1, c2, adj)):
        write(paths[k], rows)
    return paths, {"key": key, "c1": c1, "c2": c2, "adj": adj}


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.d = Path(self._t.name)
        self.paths, self.rows = synthetic_sample(self.d)
        self.priv, self.res = self.d / "private", self.d / "results"

    def tearDown(self):
        self._t.cleanup()

    def prepare(self, *extra, adj=None, c2=None):
        return quiet(prepare_labels.main, [
            "--coder-files", str(self.paths["c1"]), str(c2 or self.paths["c2"]),
            "--adjudication", str(adj or self.paths["adj"]), "--key", str(self.paths["key"]),
            "--sample", str(self.paths["sample"]), "--universe", str(self.d / "none.csv"),
            "--out", str(self.priv / "labels.csv"), "--manifest", str(self.priv / "labels_manifest.json"),
            "--audit-out", str(self.res / "label_audit_summary.csv"), *extra])

    def train(self, *extra):
        return quiet(train_evaluate.main, [
            "--labels", str(self.priv / "labels.csv"), "--manifest", str(self.priv / "labels_manifest.json"),
            "--encoder", cc.TEST_ENCODER, "--bootstrap-reps", "40", "--min-kappa", "0.2", "--min-youden", "0.2",
            "--results-dir", str(self.res), "--private-dir", str(self.priv), *extra])


class LabelTests(Base):
    def test_no_training_without_adjudicated_labels(self):
        with self.assertRaisesRegex(cc.PipelineStop, "no adjudicated human labels"):
            self.train()

    def test_complete_labels_pass_and_counts_are_reported(self):
        self.prepare()
        man = json.loads((self.priv / "labels_manifest.json").read_text())
        self.assertEqual(man["status"], "complete")
        self.assertEqual(man["counts"]["eligible"], 160)
        self.assertEqual(man["counts"]["unresolved"], 0)

    def test_unresolved_disagreement_blocks_and_writes_no_labels(self):
        c2 = [dict(r) for r in self.rows["c2"]]
        c2[0]["coder2_about_ai"] = "0" if c2[0]["coder2_about_ai"] == "1" else "1"
        adj = [dict(r) for r in self.rows["adj"]]
        adj[0]["adjudicated_about_ai"] = ""
        write(self.d / "c2b.csv", c2)
        write(self.d / "adjb.csv", adj)
        with self.assertRaisesRegex(cc.PipelineStop, "1 unresolved"):
            self.prepare("--accept-coder-agreement", adj=self.d / "adjb.csv", c2=self.d / "c2b.csv")
        self.assertFalse((self.priv / "labels.csv").exists())
        self.assertEqual(json.loads((self.priv / "labels_manifest.json").read_text())["status"], "incomplete")
        with self.assertRaises(cc.PipelineStop):
            self.train()

    def test_adjudication_is_gold_when_coders_disagree(self):
        c2 = [dict(r) for r in self.rows["c2"]]
        y0 = self.rows["adj"][0]["adjudicated_about_ai"]
        c2[0]["coder2_about_ai"] = "0" if y0 == "1" else "1"
        write(self.d / "c2b.csv", c2)
        self.prepare(c2=self.d / "c2b.csv")
        lab = {r["unit_id"]: r for r in cc.read_rows(self.priv / "labels.csv")}
        self.assertEqual(lab["V0001"]["gold_about_ai"], y0)
        self.assertEqual(lab["V0001"]["gold_source"], "adjudicated")

    def test_one_coder_alone_is_never_gold(self):
        adj = [dict(r, adjudicated_about_ai="") for r in self.rows["adj"]]
        write(self.d / "adjb.csv", adj)
        c2 = [dict(r) for r in self.rows["c2"]]
        c2[5]["coder2_about_ai"] = ""                   # only coder 1 labeled V0006
        write(self.d / "c2b.csv", c2)
        with self.assertRaisesRegex(cc.PipelineStop, "1 missing"):
            self.prepare("--accept-coder-agreement", adj=self.d / "adjb.csv", c2=self.d / "c2b.csv")

    def test_without_adjudication_default_is_missing(self):
        adj = [dict(r, adjudicated_about_ai="") for r in self.rows["adj"]]
        write(self.d / "adjb.csv", adj)
        with self.assertRaisesRegex(cc.PipelineStop, "160 missing"):
            self.prepare(adj=self.d / "adjb.csv")
        self.prepare("--accept-coder-agreement", adj=self.d / "adjb.csv")        # explicit opt-in works
        self.assertTrue((self.priv / "labels.csv").exists())

    def test_unclear_blocks_unless_explicitly_excluded(self):
        adj = [dict(r) for r in self.rows["adj"]]
        adj[2]["adjudicated_about_ai"] = "unclear"
        write(self.d / "adjb.csv", adj)
        with self.assertRaisesRegex(cc.PipelineStop, "unclear not excluded"):
            self.prepare(adj=self.d / "adjb.csv")
        self.prepare("--exclude-unclear", adj=self.d / "adjb.csv")
        man = json.loads((self.priv / "labels_manifest.json").read_text())
        self.assertEqual((man["counts"]["excluded"], man["counts"]["eligible"]), (1, 159))
        adj[2]["exclude"] = "1"                         # per-unit explicit exclusion also works
        write(self.d / "adjc.csv", adj)
        self.prepare(adj=self.d / "adjc.csv")
        labels = {r["unit_id"] for r in cc.read_rows(self.priv / "labels.csv")}
        self.assertNotIn("V0003", labels)

    def test_unclear_in_label_file_is_refused_by_training(self):
        self.prepare()
        rows = cc.read_rows(self.priv / "labels.csv")
        rows[0]["gold_about_ai"] = "unclear"
        write(self.priv / "labels.csv", rows, cc.LABEL_COLUMNS)
        with self.assertRaisesRegex(cc.PipelineStop, "does not match its manifest"):
            self.train()
        man_path = self.priv / "labels_manifest.json"            # even with a matching hash, unclear is refused
        man = json.loads(man_path.read_text())
        man["labels_sha256"] = cc.sha256_file(self.priv / "labels.csv")
        man_path.write_text(json.dumps(man))
        with self.assertRaisesRegex(cc.PipelineStop, "gold label other than 0/1"):
            self.train()

    def test_adjudication_file_with_text_is_refused(self):
        adj = [dict(r, text="x") for r in self.rows["adj"]]
        write(self.d / "adjb.csv", adj)
        with self.assertRaisesRegex(cc.PipelineStop, "must not hold sentence text"):
            self.prepare(adj=self.d / "adjb.csv")

    def test_audit_summary_has_no_text_or_ids(self):
        self.prepare()
        body = (self.res / "label_audit_summary.csv").read_text(encoding="utf-8")
        self.assertNotIn(SECRET, body)
        self.assertNotIn("V0001", body)


class SplitTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.groups = np.repeat([f"T{i:02d}" for i in range(15)], 12)
        self.y = np.tile([0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1], 15)
        self.X = rng.normal(size=(len(self.y), 8)) + self.y[:, None]

    def test_grouped_split_prevents_ticker_leakage(self):
        seen = []

        def spy(X, y, g, *a):
            seen.append(set(g.tolist()))
            return train_evaluate.tune(X, y, g, *a)
        _, _, fold, recs = train_evaluate.nested_cv(self.X, self.y, self.groups, 5, 3, (0.1, 1.0), tuner=spy)
        tested = set()
        for r, tuned in zip(recs, seen):
            self.assertFalse(set(r["train_groups"]) & set(r["test_groups"]))
            self.assertFalse(tuned & set(r["test_groups"]))           # tuning saw no held-out firm
            self.assertFalse(tested & set(r["test_groups"]))          # each firm is tested once
            tested |= set(r["test_groups"])
        self.assertEqual(tested, set(self.groups))
        for g in set(self.groups):                                    # a firm's units all share one fold
            self.assertEqual(len(set(fold[self.groups == g])), 1)

    def test_threshold_tuning_does_not_use_held_out_groups(self):
        _, _, fold, recs = train_evaluate.nested_cv(self.X, self.y, self.groups, 5, 3)
        X2 = self.X.copy()
        held = fold == 0
        X2[held] = np.random.default_rng(1).normal(size=X2[held].shape) * 50     # scramble held-out firms
        _, _, _, recs2 = train_evaluate.nested_cv(X2, self.y, self.groups, 5, 3)
        self.assertEqual(recs[0]["test_groups"], recs2[0]["test_groups"])
        self.assertEqual((recs[0]["C"], recs[0]["threshold"]), (recs2[0]["C"], recs2[0]["threshold"]))
        self.assertAlmostEqual(recs[0]["inner_log_loss"], recs2[0]["inner_log_loss"])

    def test_small_strata_report_insufficient(self):
        m = train_evaluate.metrics([1, 0, 1], [1, 0, 0], [0.9, 0.2, 0.4], min_n=20)
        self.assertEqual(m["precision"], cc.INSUFFICIENT)
        m = train_evaluate.metrics([0] * 30, [0] * 30, [0.1] * 30, min_n=20)
        self.assertEqual(m["roc_auc"], cc.INSUFFICIENT)                # one class: AUC undefined
        self.assertEqual(m["recall"], cc.INSUFFICIENT)


class EndToEndTests(Base):
    def sentences(self):
        rows = []
        for f in range(6):
            for post, (y, q) in enumerate([(2021, 2), (2023, 3)]):
                for i in range(12):
                    t = (AI if i % 3 == 0 else NOT_AI)[i % 5] + f" {SECRET}."
                    rows.append({"unit_id": f"F{f}_{y}Q{q}_{i}", "ticker": f"F{f}", "calendar_year": y,
                                 "calendar_quarter": q, "post_chatgpt": post, "source_tier": "fool",
                                 "section": "prepared", "turn": 0, "idx": i,
                                 "kind": "ai" if i % 3 == 0 and post else ("out" if i != 7 else "auto"),
                                 "uncertain": 0, "terms": "", "words": 3 if i == 11 else 9, "ai_words": 0,
                                 "text": t})
        p = self.d / "sentences.csv.gz"
        with gzip.open(p, "wt", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        return p

    def score(self, *extra):
        return quiet(score_full_corpus.main, [
            "--validation-status", str(self.res / "validation_status.json"), "--sentences", str(self.sentences()),
            "--bootstrap-reps", "40", "--results-dir", str(self.res), "--private-dir", str(self.priv), *extra])

    def test_pipeline_end_to_end_and_scoring_gate(self):
        model = str(self.priv / "model" / "classifier.joblib")
        with self.assertRaisesRegex(cc.PipelineStop, "no validation results"):
            self.score("--validated-model", model)
        self.prepare()
        self.train()
        st = json.loads((self.res / "validation_status.json").read_text())
        self.assertTrue(st["validation_completed"])
        self.assertFalse(st["reportable"])                              # test encoder is never reportable
        for name in ("validation_metrics.csv", "validation_by_stratum.csv", "keyword_head_to_head.csv",
                     "calibration_bins.csv", "cv_folds.csv", "model_card.md"):
            self.assertTrue((self.res / name).exists(), name)
        h2h = cc.read_rows(self.res / "keyword_head_to_head.csv")
        self.assertIn("weak-only bare 'model' matches", {r["subset"] for r in h2h})

        with self.assertRaisesRegex(cc.PipelineStop, "needs --validated-model"):
            self.score()
        with self.assertRaisesRegex(cc.PipelineStop, "not reportable"):
            self.score("--validated-model", model)
        bad = dict(st, passed_quality_gate=False)
        (self.res / "validation_status.json").write_text(json.dumps(bad))
        with self.assertRaisesRegex(cc.PipelineStop, "did not pass the quality gate"):
            self.score("--validated-model", model, "--allow-test-encoder")
        (self.res / "validation_status.json").write_text(json.dumps(dict(st, model_sha256="0" * 64)))
        with self.assertRaisesRegex(cc.PipelineStop, "does not match"):
            self.score("--validated-model", model, "--allow-test-encoder")
        (self.res / "validation_status.json").write_text(json.dumps(st))
        if not st["passed_quality_gate"]:
            self.skipTest("synthetic model missed the gate")
        self.score("--validated-model", model, "--allow-test-encoder")
        pp = cc.read_rows(self.res / "full_corpus_pre_post.csv")
        self.assertTrue(all("NOT REPORTABLE" in r["status_label"] for r in pp))
        self.assertTrue((self.res / "full_corpus_prevalence_correction.csv").exists())
        calls = cc.read_rows(self.priv / "full_corpus" / "call_shares.csv")
        self.assertEqual(len(calls), 12)
        self.assertTrue(all(r["units"] == "12" and r["eligible"] == "11" for r in calls))   # short 'out' unit skipped
        # nothing under results/ contains synthetic sentence text or unit ids
        for p in self.res.iterdir():
            if p.suffix in (".csv", ".json", ".md"):
                body = p.read_text(encoding="utf-8")
                self.assertNotIn(SECRET, body, p.name)
                self.assertNotIn("V0001", body, p.name)
        out = self.d / "summary.csv"
        quiet(make_comparison_table.main, ["--results-dir", str(self.res), "--out", str(out),
                                           "--keyword-pre-post", str(self.d / "absent.csv")])
        self.assertIn("not reportable", out.read_text(encoding="utf-8"))


class PrivacyTests(unittest.TestCase):
    def test_public_writer_refuses_text_ids_and_labels(self):
        with tempfile.TemporaryDirectory() as d:
            for col in ("text", "unit_id", "gold_about_ai"):
                with self.assertRaises(cc.PipelineStop):
                    cc.write_public_csv(Path(d) / "x.csv", [{col: "a"}], [col])
            with self.assertRaises(cc.PipelineStop):
                cc.write_public_csv(Path(d) / "x.csv", [{"note": "w " * 200}], ["note"])

    def test_pending_comparison_table(self):
        with tempfile.TemporaryDirectory() as d:
            kw = Path(d) / "kw.csv"
            write(kw, [{"subset": "all calls", "measure": "ai_share", "calls_pre": "10", "calls_post": "20",
                        "firms": "5", "pre_mean_pct": "0.7", "post_mean_pct": "2.1", "diff_pp": "1.4",
                        "diff_ci_lo_pp": "1.1", "diff_ci_hi_pp": "1.6", "ratio": "3"}])
            out = Path(d) / "s.csv"
            quiet(make_comparison_table.main, ["--results-dir", str(Path(d) / "none"), "--keyword-pre-post",
                                               str(kw), "--out", str(out)])
            rows = cc.read_rows(out)
            self.assertEqual(rows[0]["keyword_estimate"], "0.7")
            self.assertTrue(all(r["validation_status"].startswith("pending") for r in rows))

    @unittest.skipUnless(shutil.which("git"), "git not available")
    def test_private_outputs_are_git_ignored(self):
        ignored = ["sp493/classifier/private/labels.csv", "sp493/classifier/private/labels_manifest.json",
                   "sp493/classifier/private/embedding_cache/enc/abc.npy",
                   "sp493/classifier/private/model/classifier.joblib",
                   "sp493/classifier/private/oof_predictions.csv",
                   "sp493/classifier/private/full_corpus/unit_predictions.csv.gz",
                   "sp493/classifier/private/full_corpus/call_shares.csv",
                   "sp493/classifier/model.joblib", "sp493/analysis_full/sentences.csv.gz",
                   "sp493/validation/sample.csv", "sp493/validation/sample_labels_JS.csv",
                   "sp493/validation/adjudication.csv"]
        public = ["sp493/classifier/results/validation_metrics.csv", "sp493/classifier/classifier_vs_keyword_summary.csv",
                  "sp493/classifier/train_evaluate.py"]
        for p in ignored:
            r = subprocess.run(["git", "check-ignore", "-q", "--no-index", p], cwd=ROOT)
            self.assertEqual(r.returncode, 0, f"{p} is not git-ignored")
        for p in public:
            r = subprocess.run(["git", "check-ignore", "-q", "--no-index", p], cwd=ROOT)
            self.assertEqual(r.returncode, 1, f"{p} should be committable")


if __name__ == "__main__":
    unittest.main()
