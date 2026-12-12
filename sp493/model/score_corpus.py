"""Stage 3: score every sentence, roll up per call, and correct with the human sample (DSL).

Cross-fitting  Each firm is scored by the fold model that never trained on that firm's coded sentences (finetune.py
               --stage human keeps all five). The human-vs-model gap that DSL corrects for is measured with those same
               models, so it is the right gap. final.pt (trained on everything) supplies the temperatures and is for
               new text.
Per sentence (local only)  P(each category) for every head, calibrated: out/scores/probs.npy, float16, columns in
               config.HEADS order.
Per call (committed)       sentences, AI sentences (model says P >= 0.5), model AI share, and the keyword filter's core
               share for comparison. Counting calls at 0.5, rather than adding up probabilities, matters: the model
               learned from a sample that is 21% AI, and even a 1% average probability on 5 million ordinary sentences
               would add as many phantom AI sentences as there are real ones.
               tone / specificity / actuality mixes, and the "washing" share (positive x vague x not realized), are
               written only for heads that have human labels. Weak-label-only heads are not results.
Corrected estimates        before vs after ChatGPT, tech vs non-tech:
               ai_share                        all sentences, corrected with every coded sentence. Unbiased but noisy: one
                                               AI sentence among the unflagged ("none") ones stands for thousands.
               ai_share_unflagged_uncorrected  the same, but the unflagged sentences are taken at the model's word.
                                               Steadier; assumes the model is right about them.
               positive_ai_share_of_core       of sentences the filter's core terms flag: about AI and positive
               *_of_core_ai                    task 2's measures, if task 2 is ever coded
v2 (SP493_MODEL=v2) adds, per call: time_<future|present|past>_share (mean probability over all the call's sentences),
               time_future_share_of_ai and _of_non_ai, positive_future_share_of_ai (mean of P(positive) x P(future) over
               AI sentences) and positive_unrealized_share_of_ai (P(positive) x (1 - P(realized)): positive talk about
               something planned or hoped for). The time columns are written whether or not time has human labels,
               because the head is asked of every sentence: eval_report.md says if it is validated.
               And as corrected estimates, with the tone sample (v2_labels.py) over the population it was drawn from
               (the "tone frame": sentences both the filter's core terms and run 1 call AI):
               ai / positive_ai / realized_ai / planned_ai / hypothetical_ai / positive_realized_ai /
               positive_unrealized_ai _share_of_tone_frame. Each item is weighted by its stratum's population / the
               stratum's items that carry the labels the measure needs.
               future_share (all sentences) is added once the time sheet is coded.
Reads   out/checkpoints/human_fold*.pt and final.pt, out/windows/, out/human_labels/oof_predictions.csv, sp493/universe.csv
        (v2: under out/v2/, plus out/v2/human_labels/human_labels.csv and tone_frame.npy)
Writes  out/scores/probs.npy (+ progress.json, so a stopped run resumes); sp493/model/results/call_scores.csv, corrected_estimates.csv
        (v2: out/v2/scores/ and results_v2/)
Usage:  python sp493/model/score_corpus.py [--smoke]
"""
import argparse
import csv
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint as ck  # noqa: E402
import windows as W  # noqa: E402
from config import (CHECKPOINTS, CONTENT_HEADS, HEADS, HUMAN_LABELS, RESULTS, ROOT, SCORES,  # noqa: E402
                    FinetuneConfig, ModelConfig)
from dsl import dsl_ci  # noqa: E402
from finetune import fingerprint, make_model, predict_logits, sections  # noqa: E402
from labels import fold_of  # noqa: E402
from pretrain import device  # noqa: E402

COLS = [f"{h}:{c}" for h in HEADS for c in HEADS[h]]


def meta_rows(n):
    """The first n rows of the windows' metadata."""
    csv.field_size_limit(10 ** 8)
    with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if i >= n:
                return
            yield i, r


def score_all(smoke):
    """Resumable: probabilities go straight into out/scores/probs.npy chunk by chunk, and progress.json records how
    far it got, so a rerun continues there (it starts over only if a model changed). Returns (probs, human labels
    per head)."""
    pre, k_folds = "smoke_" if smoke else "", FinetuneConfig().folds
    path = CHECKPOINTS / f"{pre}final.pt"
    fold_paths = [CHECKPOINTS / f"{pre}human_fold{k}.pt" for k in range(k_folds)]
    gone = [x.name for x in [path] + fold_paths if not x.exists()]
    if gone:
        sys.exit(f"{', '.join(gone)} not found: run finetune.py --stage human first")
    st = ck.load(path)
    c, temps = ModelConfig(**st["config"]), st["temperatures"]
    if any(ck.load(x)["inputs_sha256"] != st["inputs_sha256"] for x in fold_paths):
        sys.exit("the fold models and final.pt come from different runs: rerun finetune.py --stage human")
    model_id = fingerprint(path, *fold_paths)
    dev = device()
    ids_mm, info = W.load()
    sec = sections()
    n = 2000 if smoke else info["windows"]
    cache = {}
    fold = np.empty(n, dtype=np.int8)
    for i, r in meta_rows(n):
        tk = r["ticker"]
        fold[i] = cache[tk] if tk in cache else cache.setdefault(tk, fold_of(tk, k_folds))
    SCORES.mkdir(parents=True, exist_ok=True)
    out_path, prog_path = SCORES / f"{pre}probs.npy", SCORES / f"{pre}progress.json"
    prog = json.loads(prog_path.read_text()) if prog_path.exists() else {}
    resume = out_path.exists() and prog.get("model") == model_id and prog.get("rows") == n
    out = np.lib.format.open_memmap(out_path, mode="r+" if resume else "w+", dtype=np.float16, shape=(n, len(COLS)))
    done = prog.get("done", 0) if resume else 0
    if done:
        print(f"resuming scoring at row {done:,} of {n:,}")
    ck.run_info(CHECKPOINTS, "score_corpus.py", resumed_from=done, rows=n)
    step, before = 4096, 0                                   # before = rows belonging to the folds already passed
    for k in range(k_folds):
        mine = np.flatnonzero(fold == k)
        if before + len(mine) > done:
            m = make_model(c, dev, fold_paths[k])
            for j, i in enumerate(range(max(0, done - before), len(mine), step)):
                rows = mine[i:i + step]
                lg = predict_logits(m, ids_mm, sec, rows, dev, bs=512)
                out[rows] = np.concatenate([torch.softmax(lg[h] / temps[h], -1).numpy() for h in HEADS], 1)
                if j % 25 == 0 or i + step >= len(mine):
                    out.flush()
                    so_far = before + i + len(rows)
                    prog_path.write_text(json.dumps({"model": model_id, "rows": n, "done": so_far}))
                    print(f"  scored {so_far:,} / {n:,}", flush=True)
        before += len(mine)
    out.flush()
    return np.asarray(out), st["human_labels_per_head"]


def call_rollup(probs, human, smoke):
    """human: how many human labels each head had. Heads with none are left out of the table."""
    heads = [h for h in CONTENT_HEADS if human.get(h)]
    left_out = [h for h in CONTENT_HEADS if h not in heads]
    washing = not left_out
    if left_out:
        print("not written (no human labels, so not validated):", ", ".join(left_out + ["washing"]))
    U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))}
    j = {cname: i for i, cname in enumerate(COLS)}
    timed = "time" in HEADS                                   # v2
    crossed = [c for c, needs in (("positive_future", ["tone"]), ("positive_unrealized", ["tone", "actuality"]))
               if timed and all(h in heads for h in needs)]
    agg = defaultdict(lambda: defaultdict(float))
    info = {}
    for i, r in meta_rows(len(probs)):
        p = probs[i].astype(np.float64)
        key = r["unit_id"].rsplit("_", 1)[0]
        a = agg[key]
        a["sentences"] += 1
        a["keyword_core"] += r["kind"] == "ai" and r["uncertain"] == "0"
        info[key] = (r["ticker"], r["calendar_year"], r["calendar_quarter"], r["post_chatgpt"])
        if timed:
            for cat in HEADS["time"]:
                a[f"time:{cat}"] += p[j[f"time:{cat}"]]
            a["future_ai" if p[j["about_ai:1"]] >= 0.5 else "future_rest"] += p[j["time:future"]]
        if p[j["about_ai:1"]] < 0.5:
            continue
        a["ai"] += 1
        for h in heads:
            for cat in HEADS[h]:
                a[f"{h}:{cat}"] += p[j[f"{h}:{cat}"]]
        a["washing"] += p[j["tone:positive"]] * p[j["specificity:vague"]] * (1 - p[j["actuality:realized"]])
        if timed:
            a["positive_future"] += p[j["tone:positive"]] * p[j["time:future"]]
            a["positive_unrealized"] += p[j["tone:positive"]] * (1 - p[j["actuality:realized"]])
    RESULTS.mkdir(exist_ok=True)
    out_path = RESULTS / ("smoke_call_scores.csv" if smoke else "call_scores.csv")
    share = lambda x, n: round(x / n, 4) if n else ""  # noqa: E731
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "sector", "tech", "sentences",
                    "ai_sentences", "model_ai_share", "keyword_core_share"]
                   + [f"{h}_{c}_share_of_ai" for h in heads for c in HEADS[h]]
                   + (["washing_share_of_ai"] if washing else [])
                   + ([f"time_{c}_share" for c in HEADS["time"]] + ["time_future_share_of_ai",
                                                                   "time_future_share_of_non_ai"] if timed else [])
                   + [f"{c}_share_of_ai" for c in crossed])
        for key, a in agg.items():
            tk, y, q, post = info[key]
            sector = U.get(tk, {}).get("gics_sector", "")
            ai = a["ai"]
            mix = [f"{h}:{c}" for h in heads for c in HEADS[h]] + (["washing"] if washing else [])
            w.writerow([tk, y, q, post, sector, int(sector == "Information Technology"), int(a["sentences"]), int(ai),
                        round(ai / a["sentences"], 6), round(a["keyword_core"] / a["sentences"], 6)]
                       + [round(a[m] / ai, 4) if ai else "" for m in mix]
                       + ([share(a[f"time:{c}"], a["sentences"]) for c in HEADS["time"]]
                          + [share(a["future_ai"], ai), share(a["future_rest"], a["sentences"] - ai)] if timed else [])
                       + [share(a[c], ai) for c in crossed])
    print("wrote", out_path)


def corrected(probs):
    """DSL estimates by period x group. Needs oof_predictions.csv from finetune.py --stage human."""
    oof_path = HUMAN_LABELS / "oof_predictions.csv"
    if not oof_path.exists():
        print("no human labels yet: skipping the corrected estimates")
        return
    U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))}
    tech = lambda tk: U.get(tk, {}).get("gics_sector") == "Information Technology"  # noqa: E731
    j = {cname: i for i, cname in enumerate(COLS)}
    post = np.zeros(len(probs), dtype=bool)
    is_tech = np.zeros(len(probs), dtype=bool)
    core = np.zeros(len(probs), dtype=bool)
    for i, r in meta_rows(len(probs)):
        post[i], is_tech[i] = r["post_chatgpt"] == "1", tech(r["ticker"])
        core[i] = r["kind"] == "ai" and r["uncertain"] == "0"
    oof = list(csv.DictReader(open(oof_path, encoding="utf-8")))
    p = probs.astype(np.float64)
    pos, vague, real = p[:, j["tone:positive"]], p[:, j["specificity:vague"]], p[:, j["actuality:realized"]]
    fp = lambda r, k: float(r[k])  # noqa: E731
    ai = (p[:, j["about_ai:1"]] >= 0.5).astype(float)
    oof_ai = lambda r: float(fp(r, "p_about_ai_1") >= 0.5)  # noqa: E731
    task1 = lambda *tiers: lambda r: r["task"] == "1" and r["cell"].rsplit("|", 1)[-1] in tiers  # noqa: E731
    task2 = lambda r: r["task"] == "2"  # noqa: E731
    # name: (which coded items, needed labels, only keyword-core windows?, model score per window, gold, out-of-fold score)
    is_ai = lambda r: r["about_ai_label"] == "1"  # noqa: E731
    targets = {
        "ai_share": (task1("core", "weak", "borderline", "none"), ["about_ai"], False, ai, is_ai, oof_ai),
        "ai_share_unflagged_uncorrected": (task1("core", "weak", "borderline"), ["about_ai"], False, ai, is_ai, oof_ai),
        "positive_ai_share_of_core": (task1("core"), ["about_ai"], True, ai * pos,
                                      lambda r: is_ai(r) and r["tone_label"] == "positive",
                                      lambda r: oof_ai(r) * fp(r, "p_tone_positive")),
        "positive_share_of_core_ai": (task2, ["tone"], True, pos,
                                      lambda r: r["tone_label"] == "positive", lambda r: fp(r, "p_tone_positive")),
        "vague_share_of_core_ai": (task2, ["specificity"], True, vague,
                                   lambda r: r["specificity_label"] == "vague", lambda r: fp(r, "p_specificity_vague")),
        "realized_share_of_core_ai": (task2, ["actuality"], True, real,
                                      lambda r: r["actuality_label"] == "realized",
                                      lambda r: fp(r, "p_actuality_realized")),
        "washing_share_of_core_ai": (task2, ["tone", "specificity", "actuality"], True, pos * vague * (1 - real),
                                     lambda r: (r["tone_label"] == "positive" and r["specificity_label"] == "vague"
                                                and r["actuality_label"] != "realized"),
                                     lambda r: fp(r, "p_tone_positive") * fp(r, "p_specificity_vague")
                                     * (1 - fp(r, "p_actuality_realized"))),
    }
    groups = {"all": None, "tech": True, "non-tech": False}
    out = []

    def estimate(name, used, population, score, gold, oof_score, weight):
        """name's estimates by group and period. used: the coded items; population: bool per window, or True."""
        for gname, want_tech in groups.items():
            for period, is_post in (("before ChatGPT", False), ("after ChatGPT", True)):
                mask = (post == is_post) & population
                if want_tech is not None:
                    mask &= is_tech == want_tech
                items = [r for r in used
                         if post[int(r["row"])] == is_post and (want_tech is None or tech(r["ticker"]) == want_tech)]
                if not mask.any() or len(items) < 5:
                    continue
                est, lo, hi = dsl_ci(score[mask].sum(), mask.sum(), [gold(r) for r in items],
                                     [oof_score(r) for r in items], [weight(r) for r in items],
                                     [r["cell"] for r in items])
                out.append([name, gname, period, round(float(score[mask].mean()), 5), round(float(est), 5),
                            round(float(lo), 5), round(float(hi), 5), len(items), int(mask.sum())])

    for name, (wanted, needed, core_only, score, gold, oof_score) in targets.items():
        estimate(name, [r for r in oof if wanted(r) and all(r[f"{h}_label"] for h in needed)],
                 core if core_only else True, score, gold, oof_score, lambda r: float(r["weight"]))
    if "time" in HEADS:                                          # v2: the tone sample, and time once it is coded
        labels = {r["row"]: r for r in csv.DictReader(open(HUMAN_LABELS / "human_labels.csv", encoding="utf-8"))}

        def reweighted(used):                                    # stratum population / the stratum's items used
            n = Counter(r["cell"] for r in used)
            return lambda r: float(labels[r["row"]]["cell_population"]) / n[r["cell"]]

        not_ai = lambda r: r["about_ai_label"] == "0"  # noqa: E731
        has = lambda *hs: lambda r: not_ai(r) or all(r[f"{h}_label"] for h in hs)  # noqa: E731
        positive = lambda r: is_ai(r) and r["tone_label"] == "positive"  # noqa: E731
        oof_pos = lambda r: oof_ai(r) * fp(r, "p_tone_positive")  # noqa: E731
        frame_targets = {
            "ai_share_of_tone_frame": (has(), ai, is_ai, oof_ai),
            "positive_ai_share_of_tone_frame": (has("tone"), ai * pos, positive, oof_pos),
            **{f"{c}_ai_share_of_tone_frame": (
                has("actuality"), ai * p[:, j[f"actuality:{c}"]],
                lambda r, c=c: is_ai(r) and r["actuality_label"] == c,
                lambda r, c=c: oof_ai(r) * fp(r, f"p_actuality_{c}")) for c in HEADS["actuality"]},
            "positive_realized_ai_share_of_tone_frame": (
                has("tone", "actuality"), ai * pos * real,
                lambda r: positive(r) and r["actuality_label"] == "realized",
                lambda r: oof_pos(r) * fp(r, "p_actuality_realized")),
            "positive_unrealized_ai_share_of_tone_frame": (
                has("tone", "actuality"), ai * pos * (1 - real),
                lambda r: positive(r) and r["actuality_label"] != "realized",
                lambda r: oof_pos(r) * (1 - fp(r, "p_actuality_realized"))),
        }
        frame_path = HUMAN_LABELS / "tone_frame.npy"
        if frame_path.exists():
            frame = np.load(frame_path)[:len(probs)]
            sample = [r for r in oof if r["task"] == "tone" and r["about_ai_label"]]
            for name, (usable, score, gold, oof_score) in frame_targets.items():
                used = [r for r in sample if usable(r)]
                estimate(name, used, frame, score, gold, oof_score, reweighted(used))
        else:
            print("no tone_frame.npy (v2_labels.py writes it): the tone sample's corrected estimates are skipped")
        timed = [r for r in oof if r["task"] == "1" and r["time_label"] and labels[r["row"]]["cell_population"]]
        if timed:
            estimate("future_share", timed, True, p[:, j["time:future"]], lambda r: r["time_label"] == "future",
                     lambda r: fp(r, "p_time_future"), reweighted(timed))
    with open(RESULTS / "corrected_estimates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["measure", "group", "period", "model_only", "corrected", "ci_lo", "ci_hi", "coded_sentences",
                    "population_sentences"])
        w.writerows(out)
    print(f"wrote {len(out)} corrected estimates")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    probs, human = score_all(a.smoke)
    call_rollup(probs, human, a.smoke)
    if not a.smoke:
        corrected(probs)


if __name__ == "__main__":
    main()
