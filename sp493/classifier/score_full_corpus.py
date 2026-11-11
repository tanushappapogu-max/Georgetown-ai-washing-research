"""Score the full S&P 493 corpus with the VALIDATED classifier (robustness check only).

Refuses to run unless all of these hold:
  --validated-model PATH is given and its SHA-256 matches results/validation_status.json;
  that status file says validation_completed, reportable (adjudicated human labels, real encoder) and
  passed_quality_gate;
  the model's encoder and feature settings match the status file.
(--allow-test-encoder relaxes "reportable" for unit tests only; outputs are then stamped NOT REPORTABLE.)

Reads    sp493/analysis_full/sentences.csv.gz (local only; from run_measure.py: every unit, its keyword verdict, text)
Context  the unit before and after within the same call (same rule as the coding sample and training).
Scope    every unit is in the denominator. Units the sampling design treats as unable to carry AI content
         (keyword verdict "out" and fewer than 6 words; build_sample.py MIN_WORDS) are not encoded and count as
         not-AI for both measures; all other units are encoded and scored.
Writes   private/full_corpus/unit_predictions.csv.gz   unit id, keyword verdict, probability, prediction (no text)
         private/full_corpus/call_shares.csv           per call counts and shares
         results/full_corpus_pre_post.csv              call-mean shares before/after ChatGPT with firm-bootstrap
                                                       95% CIs: keyword filter vs classifier, all calls and by tier
         results/full_corpus_by_quarter.csv            call-mean shares by calendar quarter
         results/full_corpus_prevalence_correction.csv Rogan-Gladen corrected unit-level shares (see below)
         results/fig_classifier_vs_keyword_by_quarter.png
         results/full_corpus_status.json
Rogan-Gladen  corrected = (observed + specificity - 1) / (sensitivity + specificity - 1), applied to the pooled
         unit-level share among scored units, then rescaled to all units. Sensitivity and specificity are the
         population-weighted out-of-fold values from validation (period-specific when that period has at least
         --rg-min-period-labels labeled units, otherwise pooled, and the table says which). Not estimated when
         Youden J = sens + spec - 1 is below --rg-min-youden; flagged "unstable" when more than 5% of bootstrap
         draws of J fall below that floor; clipped to [0, 1] with a flag. The CI pairs a firm-bootstrap draw of the
         corpus share with a firm-bootstrap draw of sensitivity/specificity from validation.

Usage: python sp493/classifier/score_full_corpus.py --validated-model sp493/classifier/private/model/classifier.joblib
"""
from __future__ import annotations

import argparse
import collections
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_features as bf  # noqa: E402
import clf_common as cc  # noqa: E402

MEASURES = {"keyword_share": "keyword filter (frozen primary measure)",
            "classifier_share": "classifier, thresholded (robustness check)",
            "classifier_expected_share": "classifier, mean probability (robustness check)"}


# ----------------------------------------------------------------------------------------------- gate
def check_validation(model_path, status_path, allow_test_encoder=False):
    """Return (bundle, status) or stop with the reason scoring is not allowed."""
    import joblib
    if not model_path:
        cc.stop("full-corpus scoring needs --validated-model PATH (the model written by train_evaluate.py after "
                "validation on adjudicated human labels)")
    model_path, status_path = Path(model_path), Path(status_path)
    if not status_path.exists():
        cc.stop(f"no validation results at {status_path}: run train_evaluate.py on adjudicated labels first")
    if not model_path.exists():
        cc.stop(f"model file not found: {model_path}")
    st = cc.read_json(status_path)
    if st.get("validation_completed") is not True:
        cc.stop("validation_status.json does not record a completed validation")
    if not st.get("reportable") and not allow_test_encoder:
        cc.stop(f"validation is not reportable ({st.get('reportable_reason')}); refusing to score the corpus")
    if st.get("passed_quality_gate") is not True:
        cc.stop(f"the validated classifier did not pass the quality gate (kappa {st.get('oof_kappa')}, "
                f"Youden J {st.get('oof_youden')}); refusing to score the corpus")
    if cc.sha256_file(model_path) != st.get("model_sha256"):
        cc.stop("model file does not match the model recorded in validation_status.json (retrained or replaced?)")
    bundle = joblib.load(model_path)
    for k in ("encoder", "encoder_revision", "context_max_words"):
        if bundle.get(k) != st.get(k):
            cc.stop(f"model {k} ({bundle.get(k)}) differs from the validated one ({st.get(k)})")
    if bundle.get("feature_format") != bf.FORMAT_VERSION:
        cc.stop("feature format changed since validation; retrain and revalidate")
    return bundle, st


# ----------------------------------------------------------------------------------------------- scoring
def iter_calls(path):
    """Yield (call_id, [unit rows sorted by idx]) from sentences.csv.gz (rows are written call by call)."""
    cur, rows = None, []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            cid = r["unit_id"].rsplit("_", 1)[0]
            if cid != cur and rows:
                yield cur, sorted(rows, key=lambda u: int(u["idx"]))
                rows = []
            cur = cid
            rows.append(r)
    if rows:
        yield cur, sorted(rows, key=lambda u: int(u["idx"]))


def encodable(u):
    return not (u["kind"] == "out" and int(u["words"] or 0) < cc.MIN_WORDS)


def score_corpus(sentences, bundle, encoder, cache_dir, block_units, unit_out):
    model, thr, maxw = bundle["model"], bundle["threshold"], bundle["context_max_words"]
    calls = []
    buf = []                                             # [(call meta, units)]

    def flush(uw):
        strings, where = [], []
        for ci, (_, units) in enumerate(buf):
            for ui, u in enumerate(units):
                if encodable(u):
                    prev = units[ui - 1]["text"] if ui > 0 else ""
                    nxt = units[ui + 1]["text"] if ui + 1 < len(units) else ""
                    strings.append(bf.context_string(prev, u["text"], nxt, maxw))
                    where.append((ci, ui))
        prob = {}
        if strings:
            X = bf.embed_strings(strings, encoder, cache_dir, shard_size=max(len(strings), 1), max_words=maxw)
            for (ci, ui), p in zip(where, model.predict_proba(X)[:, 1]):
                prob[(ci, ui)] = float(p)
        for ci, (meta, units) in enumerate(buf):
            c = collections.Counter()
            for ui, u in enumerate(units):
                p = prob.get((ci, ui))
                pred = int(p is not None and p >= thr)
                c["units"] += 1
                c["eligible"] += p is not None
                c["kw_ai"] += u["kind"] == "ai"
                c["clf_ai"] += pred
                c["prob_sum"] += p or 0.0
                uw.writerow({"unit_id": u["unit_id"], "kind": u["kind"], "uncertain": u["uncertain"],
                             "scored": int(p is not None), "prob": "" if p is None else round(p, 6), "pred": pred})
            calls.append({**meta, **c})
        buf.clear()

    unit_out.parent.mkdir(parents=True, exist_ok=True)
    n_units = 0
    with gzip.open(unit_out, "wt", encoding="utf-8", newline="") as g:
        uw = csv.DictWriter(g, fieldnames=["unit_id", "kind", "uncertain", "scored", "prob", "pred"])
        uw.writeheader()
        for cid, units in iter_calls(sentences):
            u0 = units[0]
            buf.append(({"call_id": cid, "ticker": u0["ticker"], "calendar_year": u0["calendar_year"],
                         "calendar_quarter": u0["calendar_quarter"], "post_chatgpt": int(u0["post_chatgpt"]),
                         "source_tier": u0["source_tier"]}, units))
            n_units += len(units)
            if sum(len(x[1]) for x in buf) >= block_units:
                flush(uw)
                print(f"  scored {len(calls):,} calls, {n_units:,} units", flush=True)
        if buf:
            flush(uw)
    for c in calls:
        n = c["units"]
        c["keyword_share"] = c["kw_ai"] / n if n else np.nan
        c["classifier_share"] = c["clf_ai"] / n if n else np.nan
        c["classifier_expected_share"] = c["prob_sum"] / n if n else np.nan
    return calls


# ----------------------------------------------------------------------------------------------- aggregates
def firm_boot_pre_post(calls, measure, reps, seed):
    """Call-mean pre, post, post - pre; 95% CIs by resampling firms."""
    firms = sorted({c["ticker"] for c in calls})
    fi = {f: i for i, f in enumerate(firms)}
    S, N = np.zeros((len(firms), 2)), np.zeros((len(firms), 2))
    for c in calls:
        v = c[measure]
        if v == v:
            S[fi[c["ticker"]], c["post_chatgpt"]] += v
            N[fi[c["ticker"]], c["post_chatgpt"]] += 1
    point = [S[:, k].sum() / N[:, k].sum() if N[:, k].sum() else np.nan for k in (0, 1)]
    out = {"pre": point[0], "post": point[1], "diff": point[1] - point[0],
           "calls_pre": int(N[:, 0].sum()), "calls_post": int(N[:, 1].sum()), "firms": len(firms)}
    if len(firms) < 2:
        out.update({f"{k}_ci_{s}": cc.INSUFFICIENT for k in ("pre", "post", "diff") for s in ("lo", "hi")})
        return out
    M = np.random.default_rng(seed).multinomial(len(firms), [1 / len(firms)] * len(firms), size=reps)
    with np.errstate(invalid="ignore", divide="ignore"):
        pre, post = (M @ S[:, 0]) / (M @ N[:, 0]), (M @ S[:, 1]) / (M @ N[:, 1])
    for k, d in (("pre", pre), ("post", post), ("diff", post - pre)):
        d = d[np.isfinite(d)]
        out[f"{k}_ci_lo"], out[f"{k}_ci_hi"] = ((float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)))
                                                if len(d) >= 20 else (cc.INSUFFICIENT, cc.INSUFFICIENT))
    return out


def rogan_gladen(obs, sens, spec):
    j = sens + spec - 1
    return (obs + spec - 1) / j, j


def load_sens_spec_draws(path):
    if not Path(path).exists():
        return []
    rows = cc.read_rows(path)
    return [{k: float(v) for k, v in r.items() if v not in ("", None) and k != "draw"} for r in rows]


def prevalence_correction(calls, status, draws, reps, seed, min_youden, min_period_labels):
    rng = np.random.default_rng(seed)
    out = []
    ssp = status.get("sens_spec_population", {})
    for period, keep in (("all", lambda c: True), ("pre", lambda c: c["post_chatgpt"] == 0),
                         ("post", lambda c: c["post_chatgpt"] == 1)):
        sub = [c for c in calls if keep(c)]
        if not sub:
            continue
        firms = sorted({c["ticker"] for c in sub})
        fi = {f: i for i, f in enumerate(firms)}
        units, elig = np.zeros(len(firms)), np.zeros(len(firms))
        hits = {"keyword_filter": np.zeros(len(firms)), "classifier": np.zeros(len(firms))}
        for c in sub:
            i = fi[c["ticker"]]
            units[i] += c["units"]
            elig[i] += c["eligible"]
            hits["keyword_filter"][i] += c["kw_ai"]
            hits["classifier"][i] += c["clf_ai"]
        M = rng.multinomial(len(firms), [1 / len(firms)] * len(firms), size=reps) if len(firms) > 1 else None
        for model, h in hits.items():
            spec_key = "pooled" if period == "all" else period
            ss = ssp.get(model, {}).get(spec_key) or {}
            basis = spec_key
            if period != "all" and (ss.get("n", 0) < min_period_labels or not cc_num(ss.get("sensitivity"))):
                ss, basis = ssp.get(model, {}).get("pooled") or {}, "pooled (too few labels in period)"
            sens, spec = ss.get("sensitivity"), ss.get("specificity")
            obs = h.sum() / elig.sum() if elig.sum() else np.nan
            row = {"period": period, "measure": model, "calls": len(sub), "units": int(units.sum()),
                   "scored_units": int(elig.sum()), "observed_share_scored": obs,
                   "observed_share_all_units": h.sum() / units.sum() if units.sum() else np.nan,
                   "sens_spec_basis": basis, "sensitivity": sens, "specificity": spec,
                   "status_label": cc.STATUS_LABEL}
            if not (cc_num(sens) and cc_num(spec)):
                row.update(youden_j=cc.INSUFFICIENT, corrected_share_all_units=cc.INSUFFICIENT,
                           guardrail="not estimated: sensitivity/specificity undefined")
                out.append(row)
                continue
            corr, j = rogan_gladen(obs, sens, spec)
            row["youden_j"] = j
            if j < min_youden:
                row.update(corrected_share_all_units="not estimated",
                           guardrail=f"Youden J {j:.3f} below {min_youden}: denominator unstable")
                out.append(row)
                continue
            flags = []
            if corr < 0 or corr > 1:
                flags.append("clipped to [0, 1]")
            scale = elig.sum() / units.sum()
            row["corrected_share_all_units"] = min(1.0, max(0.0, corr)) * scale
            # CI: corpus firm bootstrap x validation firm-bootstrap sens/spec draws
            sk = "" if period == "all" or basis.startswith("pooled") else f"_{period}"
            dr = [(d.get(f"{model}_recall{sk}"), d.get(f"{model}_specificity{sk}")) for d in draws]
            dr = [(a, b) for a, b in dr if a is not None and b is not None]
            if M is not None and dr:
                obs_b = (M @ h) / np.maximum(M @ elig, 1)
                scale_b = (M @ elig) / np.maximum(M @ units, 1)
                pick = rng.integers(0, len(dr), size=reps)
                se = np.array([dr[i][0] for i in pick])
                sp = np.array([dr[i][1] for i in pick])
                jb = se + sp - 1
                low_j = float(np.mean(jb < min_youden))
                if low_j > 0.05:
                    flags.append(f"unstable: {low_j:.0%} of bootstrap draws have J below {min_youden}")
                ok = jb >= min_youden
                cb = np.clip((obs_b[ok] + sp[ok] - 1) / jb[ok], 0, 1) * scale_b[ok]
                if len(cb) >= 20:
                    row["ci_lo"], row["ci_hi"] = float(np.percentile(cb, 2.5)), float(np.percentile(cb, 97.5))
            else:
                row["ci_lo"] = row["ci_hi"] = cc.INSUFFICIENT
            row["guardrail"] = "; ".join(flags) or "ok"
            out.append(row)
    return out


def cc_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--validated-model", help="model file from train_evaluate.py (required)")
    ap.add_argument("--validation-status", default=str(cc.STATUS_FILE))
    ap.add_argument("--sentences", default=str(cc.SENTENCES))
    ap.add_argument("--sens-spec-draws", default=None,
                    help="default: sens_spec_bootstrap.csv next to the validation status file")
    ap.add_argument("--block-units", type=int, default=20000)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--bootstrap-reps", type=int, default=1000)
    ap.add_argument("--rg-min-youden", type=float, default=0.3)
    ap.add_argument("--rg-min-period-labels", type=int, default=100)
    ap.add_argument("--seed", type=int, default=cc.SEED)
    ap.add_argument("--results-dir", default=str(cc.RESULTS))
    ap.add_argument("--private-dir", default=str(cc.PRIVATE))
    ap.add_argument("--allow-test-encoder", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    bundle, status = check_validation(args.validated_model, args.validation_status, args.allow_test_encoder)
    if not Path(args.sentences).exists():
        cc.stop(f"sentence file not found: {args.sentences} (run sp493/analysis_full/run_measure.py first)")
    res, priv = Path(args.results_dir), Path(args.private_dir)
    label = cc.STATUS_LABEL + ("" if status.get("reportable") else "; TEST ENCODER, NOT REPORTABLE")
    enc = bf.get_encoder(bundle["encoder"], None if bundle["encoder_revision"] in ("unpinned", "builtin")
                         else bundle["encoder_revision"], args.batch_size)
    calls = score_corpus(Path(args.sentences), bundle, enc, priv / "embedding_cache", args.block_units,
                         priv / "full_corpus" / "unit_predictions.csv.gz")
    if not calls:
        cc.stop("the sentence file holds no units")
    cfields = ["call_id", "ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "source_tier", "units",
               "eligible", "kw_ai", "clf_ai", "prob_sum"] + list(MEASURES)
    cc.write_private_csv(priv / "full_corpus" / "call_shares.csv", calls, cfields)

    pp = []
    tiers = sorted({c["source_tier"] for c in calls})
    for name, sub in [("all calls", calls)] + [(f"tier: {t}", [c for c in calls if c["source_tier"] == t])
                                               for t in tiers]:
        for m, desc in MEASURES.items():
            b = firm_boot_pre_post(sub, m, args.bootstrap_reps, args.seed)
            pp.append({"subset": name, "measure": m, "description": desc, **b, "status_label": label})
    for r in pp:
        for k in ("pre", "post", "diff", "pre_ci_lo", "pre_ci_hi", "post_ci_lo", "post_ci_hi", "diff_ci_lo",
                  "diff_ci_hi"):
            dest = k + "_pct" if not k.endswith(("lo", "hi")) else k.replace("_ci_", "_pct_ci_")
            r[dest] = 100 * r[k] if cc_num(r.get(k)) else r.get(k)
    cc.write_public_csv(res / "full_corpus_pre_post.csv", pp,
                        ["subset", "measure", "description", "calls_pre", "calls_post", "firms", "pre_pct",
                         "pre_pct_ci_lo", "pre_pct_ci_hi", "post_pct", "post_pct_ci_lo", "post_pct_ci_hi",
                         "diff_pct", "diff_pct_ci_lo", "diff_pct_ci_hi", "status_label"])

    byq = collections.defaultdict(list)
    for c in calls:
        byq[f"{c['calendar_year']}Q{c['calendar_quarter']}"].append(c)
    qrows = [{"quarter": q, "calls": len(cs), "firms": len({c['ticker'] for c in cs}),
              **{f"mean_{m}_pct": 100 * float(np.nanmean([c[m] for c in cs])) for m in MEASURES}}
             for q, cs in sorted(byq.items())]
    cc.write_public_csv(res / "full_corpus_by_quarter.csv", qrows,
                        ["quarter", "calls", "firms"] + [f"mean_{m}_pct" for m in MEASURES])

    draws = load_sens_spec_draws(args.sens_spec_draws or Path(args.validation_status).with_name(
        "sens_spec_bootstrap.csv"))
    rg = prevalence_correction(calls, status, draws, args.bootstrap_reps, args.seed, args.rg_min_youden,
                               args.rg_min_period_labels)
    for r in rg:
        r["status_label"] = label
    cc.write_public_csv(res / "full_corpus_prevalence_correction.csv", rg,
                        ["period", "measure", "calls", "units", "scored_units", "observed_share_scored",
                         "observed_share_all_units", "sens_spec_basis", "sensitivity", "specificity", "youden_j",
                         "corrected_share_all_units", "ci_lo", "ci_hi", "guardrail", "status_label"])
    try:
        from figures import quarterly_plot
        quarters = [r["quarter"] for r in qrows]
        quarterly_plot(quarters, {"classifier (thresholded)": {r["quarter"]: r["mean_classifier_share_pct"]
                                                               for r in qrows},
                                  "keyword filter (primary)": {r["quarter"]: r["mean_keyword_share_pct"]
                                                               for r in qrows}},
                       res / "fig_classifier_vs_keyword_by_quarter.png", f"{len(calls):,} calls. {label}.")
    except ImportError:
        print("matplotlib not installed: figure skipped")
    cc.write_json(res / "full_corpus_status.json", {
        "status_label": label, "created_utc": cc.now_utc(), "calls": len(calls),
        "units": int(sum(c["units"] for c in calls)), "scored_units": int(sum(c["eligible"] for c in calls)),
        "model_sha256": status["model_sha256"], "encoder": bundle["encoder"], "threshold": bundle["threshold"],
        "sentences_file": Path(args.sentences).name})
    print(f"scored {len(calls):,} calls; aggregate tables in {res}. Label: {label}")


if __name__ == "__main__":
    cc.run_cli(main)
