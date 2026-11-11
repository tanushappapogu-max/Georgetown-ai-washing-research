"""Write sp493/classifier/classifier_vs_keyword_summary.csv: keyword filter and classifier side by side.

Aggregate numbers only (shares, metrics, CIs, sample sizes, status). No transcript text, unit ids, labels or
firm names. Safe to run at any time: before validation, the classifier columns say why they are empty.

Reads (whichever exist)
  sp493/analysis_full/summary_pre_post.csv          keyword filter, full corpus (existing primary measure)
  results/validation_status.json                    whether the classifier is validated, reportable, gate-passing
  results/keyword_head_to_head.csv                  out-of-fold validation metrics, both measures, same units
  results/full_corpus_pre_post.csv                  both measures re-computed on the same scored units
  results/full_corpus_prevalence_correction.csv     Rogan-Gladen corrected shares, both measures
Usage: python sp493/classifier/make_comparison_table.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clf_common as cc  # noqa: E402

FIELDS = ["section", "quantity", "subset", "keyword_estimate", "keyword_ci_lo", "keyword_ci_hi", "keyword_n",
          "classifier_estimate", "classifier_ci_lo", "classifier_ci_hi", "classifier_n", "units",
          "validation_status", "note"]


def status_text(results):
    p = Path(results) / "validation_status.json"
    if not p.exists():
        return None, "pending: no adjudicated human labels yet; classifier not trained or validated"
    st = cc.read_json(p)
    if not st.get("reportable"):
        return st, "not reportable: " + str(st.get("reportable_reason"))
    gate = "passed" if st.get("passed_quality_gate") else "FAILED"
    return st, f"validated on {st.get('n_labels')} adjudicated units; quality gate {gate}; {cc.STATUS_LABEL}"


def rows_for(results, keyword_pre_post):
    st, status = status_text(results)
    pending = st is None
    out = []
    # 1. keyword filter, full corpus (primary) -- always available
    if Path(keyword_pre_post).exists():
        kw = {r["measure"]: r for r in cc.read_rows(keyword_pre_post) if r["subset"] == "all calls"}
        r = kw.get("ai_share")
        if r:
            n = f"{r['calls_pre']} pre / {r['calls_post']} post calls, {r['firms']} firms"
            for q, est, lo, hi in (("call-mean AI share before ChatGPT (%)", r["pre_mean_pct"], "", ""),
                                   ("call-mean AI share after ChatGPT (%)", r["post_mean_pct"], "", ""),
                                   ("change after ChatGPT (pp)", r["diff_pp"], r["diff_ci_lo_pp"], r["diff_ci_hi_pp"])):
                out.append({"section": "full corpus, primary keyword measure (analysis_full)", "quantity": q,
                            "subset": "all calls", "keyword_estimate": est, "keyword_ci_lo": lo, "keyword_ci_hi": hi,
                            "keyword_n": n, "classifier_estimate": "pending" if pending else "see rows below",
                            "validation_status": status,
                            "note": "keyword CI: firm bootstrap of the difference only (summarize.py)"})
    # 2. validation head-to-head
    h = Path(results) / "keyword_head_to_head.csv"
    if h.exists() and not pending:
        rows = [r for r in cc.read_rows(h) if r["weighting"] == "population"]
        by = {(r["subset"], r["model"]): r for r in rows}
        for subset in dict.fromkeys(r["subset"] for r in rows):
            k, c = by.get((subset, "keyword_filter")), by.get((subset, "classifier"))
            if not (k and c):
                continue
            for m in ("precision", "recall", "specificity", "f1", "kappa"):
                out.append({"section": "validation, out-of-fold on adjudicated units (population-weighted)",
                            "quantity": m, "subset": subset, "keyword_estimate": k[m], "keyword_n": k["n"],
                            "classifier_estimate": c[m], "classifier_n": c["n"], "validation_status": status,
                            "note": "same units for both; CIs for 'all labeled units' in validation_metrics.csv"})
        vm = Path(results) / "validation_metrics.csv"
        if vm.exists():
            pop = {r["model"]: r for r in cc.read_rows(vm) if r["weighting"] == "population"}
            for row in out:
                if row["subset"] == "all labeled units" and row["quantity"] in ("precision", "recall", "specificity",
                                                                                "f1", "kappa"):
                    q = row["quantity"]
                    row["keyword_ci_lo"] = pop.get("keyword_filter", {}).get(f"{q}_ci_lo", "")
                    row["keyword_ci_hi"] = pop.get("keyword_filter", {}).get(f"{q}_ci_hi", "")
                    row["classifier_ci_lo"] = pop.get("classifier", {}).get(f"{q}_ci_lo", "")
                    row["classifier_ci_hi"] = pop.get("classifier", {}).get(f"{q}_ci_hi", "")
    elif pending:
        out.append({"section": "validation, out-of-fold on adjudicated units", "quantity": "precision/recall/F1/kappa",
                    "subset": "all labeled units", "keyword_estimate": "pending", "classifier_estimate": "pending",
                    "validation_status": status,
                    "note": "needs the finished, adjudicated human coding sample (prepare_labels.py, train_evaluate.py)"})
    # 3. full corpus re-computed on the same units
    f = Path(results) / "full_corpus_pre_post.csv"
    if f.exists() and not pending:
        rows = {(r["subset"], r["measure"]): r for r in cc.read_rows(f)}
        for subset in dict.fromkeys(s for s, _ in rows):
            k, c = rows.get((subset, "keyword_share")), rows.get((subset, "classifier_share"))
            if not (k and c):
                continue
            for q, col in (("call-mean AI share before ChatGPT (%)", "pre_pct"),
                           ("call-mean AI share after ChatGPT (%)", "post_pct"), ("change after ChatGPT (pp)", "diff_pct")):
                out.append({"section": "full corpus, both measures on the same scored units", "quantity": q,
                            "subset": subset, "keyword_estimate": k[col], "keyword_ci_lo": k[f"{col}_ci_lo"],
                            "keyword_ci_hi": k[f"{col}_ci_hi"], "keyword_n": f"{k['calls_pre']}/{k['calls_post']} calls",
                            "classifier_estimate": c[col], "classifier_ci_lo": c[f"{col}_ci_lo"],
                            "classifier_ci_hi": c[f"{col}_ci_hi"], "classifier_n": f"{c['firms']} firms",
                            "validation_status": status, "note": "95% CIs: firm bootstrap"})
    elif pending:
        out.append({"section": "full corpus, both measures on the same scored units",
                    "quantity": "pre/post ChatGPT shares", "subset": "all calls", "classifier_estimate": "pending",
                    "validation_status": status, "note": "score_full_corpus.py runs only after a passing validation"})
    p = Path(results) / "full_corpus_prevalence_correction.csv"
    if p.exists() and not pending:
        rows = {(r["period"], r["measure"]): r for r in cc.read_rows(p)}
        for period in ("all", "pre", "post"):
            k, c = rows.get((period, "keyword_filter")), rows.get((period, "classifier"))
            if not (k and c):
                continue
            out.append({"section": "Rogan-Gladen corrected unit-level AI share", "quantity": "corrected share",
                        "subset": f"period: {period}", "keyword_estimate": k["corrected_share_all_units"],
                        "keyword_ci_lo": k["ci_lo"], "keyword_ci_hi": k["ci_hi"],
                        "classifier_estimate": c["corrected_share_all_units"], "classifier_ci_lo": c["ci_lo"],
                        "classifier_ci_hi": c["ci_hi"], "units": c["units"], "validation_status": status,
                        "note": f"guardrails: keyword {k['guardrail']}; classifier {c['guardrail']}"})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results-dir", default=str(cc.RESULTS))
    ap.add_argument("--keyword-pre-post", default=str(cc.KEYWORD_PRE_POST))
    ap.add_argument("--out", default=str(cc.SUMMARY_CSV))
    args = ap.parse_args(argv)
    rows = rows_for(args.results_dir, args.keyword_pre_post)
    cc.write_public_csv(args.out, rows, FIELDS)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    cc.run_cli(main)
