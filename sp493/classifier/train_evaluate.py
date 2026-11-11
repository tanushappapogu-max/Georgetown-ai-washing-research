"""Train and validate the AI-sentence classifier on the adjudicated human labels (robustness check only).

Model     context-window embeddings (build_features.py) -> L2-regularised logistic regression.
          Class weighting is off by default (the decision threshold is tuned instead); --class-weight balanced
          turns it on, and the choice is written to the model card either way.
Validation (nothing from a held-out firm is used to fit, tune or pick the threshold for that firm's predictions)
  outer loop  StratifiedGroupKFold by ticker (--outer-folds, default 5): every firm is in exactly one test fold.
  inner loop  on the outer-training firms only: StratifiedGroupKFold by ticker (--inner-folds, default 4)
              picks C from GRID_C by out-of-fold log loss, then the threshold that maximises F1 on those
              inner out-of-fold probabilities. The outer-training fit with that C scores the held-out firms.
Reports (out-of-fold, for the classifier and, on the same units, the keyword filter: flagged = core or weak tier)
  precision, recall, specificity, F1, Cohen's kappa vs the gold label, ROC-AUC and PR-AUC (classifier only, where
  both classes are present), Brier score, expected calibration error, confusion matrix; each both unweighted
  ("sample") and with the sampling weights from sample_key.csv ("population"); firm-bootstrap 95% CIs for the
  population-weighted overall figures; by period, source tier, GICS sector and keyword-filter tier; a
  head-to-head on all units, weak-only units and weak-only bare "model" units; a calibration table and plot.
  Strata with fewer than --min-stratum-n labeled units, or without the needed class, say
  "insufficient labeled observations" instead of a number.
Final model  the same tuning procedure on all labeled units, then one fit on all of them (private/model/).
Quality gate validation_status.json records whether the out-of-fold classifier reaches --min-kappa and
  --min-youden. score_full_corpus.py scores the corpus only for a reportable, gate-passing validation.

Writes (results/ is aggregate-only and safe to commit; private/ is git-ignored)
  results/validation_metrics.csv     overall metrics, both models, both weightings, with CIs
  results/validation_by_stratum.csv  the same by stratum
  results/keyword_head_to_head.csv   classifier vs keyword filter, incl. weak-only "model" matches, McNemar test
  results/calibration_bins.csv, results/calibration_plot.png
  results/cv_folds.csv               per outer fold: sizes, chosen C and threshold (no firm names)
  results/sens_spec_bootstrap.csv    firm-bootstrap draws of population-weighted sensitivity/specificity
  results/model_card.md, results/validation_status.json
  private/oof_predictions.csv, private/cv_fold_firms.json, private/model/classifier.joblib

Usage: python sp493/classifier/train_evaluate.py [--encoder NAME] [--encoder-revision COMMIT]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_features as bf  # noqa: E402
import clf_common as cc  # noqa: E402

GRID_C = (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0)
THRESHOLDS = np.round(np.arange(0.05, 0.951, 0.01), 2)
MIN_ELIGIBLE, MIN_PER_CLASS = 40, 10
NA_SCORE = "n/a (binary rule, no score)"
METRIC_KEYS = ["precision", "recall", "specificity", "f1", "kappa", "accuracy", "roc_auc", "pr_auc", "brier",
               "tp", "fp", "fn", "tn"]
CI_METRICS = ("precision", "recall", "specificity", "f1", "kappa")


# ----------------------------------------------------------------------------------------------- model + CV
def make_model(C, class_weight, seed):
    from sklearn.linear_model import LogisticRegression
    return LogisticRegression(C=C, class_weight=class_weight, max_iter=5000, random_state=seed)  # L2 is the default


def fit_predict(Xtr, ytr, Xte, C, class_weight, seed):
    if len(np.unique(ytr)) < 2:                    # a training split with one class cannot fit a classifier
        return np.full(len(Xte), float(ytr.mean()) if len(ytr) else 0.5)
    return make_model(C, class_weight, seed).fit(Xtr, ytr).predict_proba(Xte)[:, 1]


def group_splits(y, groups, n_splits, seed):
    from sklearn.model_selection import StratifiedGroupKFold
    k = min(n_splits, len(np.unique(groups)))
    if k < 2:
        cc.stop("grouped cross-validation needs at least two firms in this split")
    return list(StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed).split(np.zeros(len(y)), y, groups))


def best_threshold(y, prob):
    """Threshold on THRESHOLDS maximising F1; ties go to the threshold closest to 0.5."""
    from sklearn.metrics import f1_score
    scored = [(f1_score(y, (prob >= t).astype(int), zero_division=0), -abs(t - 0.5), t) for t in THRESHOLDS]
    return float(max(scored)[2])


def tune(X, y, groups, Cs=GRID_C, n_inner=4, class_weight=None, seed=cc.SEED):
    """Pick C and the threshold using ONLY the rows passed in (an outer fold's training firms)."""
    from sklearn.metrics import log_loss
    splits = group_splits(y, groups, n_inner, seed)
    best = None
    for C in Cs:
        oof = np.zeros(len(y))
        for tr, te in splits:
            oof[te] = fit_predict(X[tr], y[tr], X[te], C, class_weight, seed)
        ll = log_loss(y, np.clip(oof, 1e-6, 1 - 1e-6), labels=[0, 1])
        if best is None or ll < best[0] - 1e-12:     # ties keep the smaller C (stronger regularisation)
            best = (ll, C, oof)
    ll, C, oof = best
    return {"C": C, "threshold": best_threshold(y, oof), "inner_log_loss": ll, "inner_folds": len(splits),
            "tuning_groups": sorted(set(groups.tolist()))}


def nested_cv(X, y, groups, n_outer=5, n_inner=4, Cs=GRID_C, class_weight=None, seed=cc.SEED, tuner=tune):
    """Grouped nested CV. Returns out-of-fold probabilities, predictions, fold ids and per-fold records."""
    groups = np.asarray(groups)
    prob, pred, fold = np.full(len(y), np.nan), np.zeros(len(y), int), np.full(len(y), -1)
    records = []
    for k, (tr, te) in enumerate(group_splits(y, groups, n_outer, seed)):
        t = tuner(X[tr], y[tr], groups[tr], Cs, n_inner, class_weight, seed + k)
        p = fit_predict(X[tr], y[tr], X[te], t["C"], class_weight, seed)
        prob[te], pred[te], fold[te] = p, (p >= t["threshold"]).astype(int), k
        records.append({"fold": k, "n_train": len(tr), "n_test": len(te),
                        "train_groups": sorted(set(groups[tr].tolist())),
                        "test_groups": sorted(set(groups[te].tolist())), **t})
    return prob, pred, fold, records


# ----------------------------------------------------------------------------------------------- metrics
def _ratio(a, b):
    return float(a / b) if b > 0 else cc.INSUFFICIENT


def is_num(v):
    return isinstance(v, (int, float, np.floating)) and not isinstance(v, bool) and v == v


def metrics(y, pred, prob=None, w=None, min_n=20):
    from sklearn.metrics import average_precision_score, roc_auc_score
    y, pred = np.asarray(y, int), np.asarray(pred, int)
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    out = {"n": len(y), "n_positive": int(y.sum()), "n_negative": int(len(y) - y.sum())}
    if len(y) < min_n or len(y) == 0:
        out.update({k: cc.INSUFFICIENT for k in METRIC_KEYS})
        return out
    tp, fp = w[(y == 1) & (pred == 1)].sum(), w[(y == 0) & (pred == 1)].sum()
    fn, tn = w[(y == 1) & (pred == 0)].sum(), w[(y == 0) & (pred == 0)].sum()
    W = tp + fp + fn + tn
    P, R, S = _ratio(tp, tp + fp), _ratio(tp, tp + fn), _ratio(tn, tn + fp)
    F = (2 * P * R / (P + R) if P + R > 0 else 0.0) if is_num(P) and is_num(R) else cc.INSUFFICIENT
    po = (tp + tn) / W
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / W ** 2
    both = 0 < y.sum() < len(y)
    out.update(precision=P, recall=R, specificity=S, f1=F, accuracy=float(po),
               kappa=float((po - pe) / (1 - pe)) if pe < 1 else cc.INSUFFICIENT,
               tp=float(tp), fp=float(fp), fn=float(fn), tn=float(tn))
    if prob is None:
        out.update(roc_auc=NA_SCORE, pr_auc=NA_SCORE, brier=NA_SCORE)
    else:
        prob = np.asarray(prob, float)
        out["brier"] = float(np.average((prob - y) ** 2, weights=w))
        out["roc_auc"] = float(roc_auc_score(y, prob, sample_weight=w)) if both else cc.INSUFFICIENT
        out["pr_auc"] = float(average_precision_score(y, prob, sample_weight=w)) if both else cc.INSUFFICIENT
    return out


def calibration(y, prob, w=None, bins=10):
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(prob, edges[1:-1]), 0, bins - 1)
    rows, ece, ece_w = [], 0.0, 0.0
    for b in range(bins):
        m = idx == b
        n = int(m.sum())
        row = {"bin": b + 1, "bin_lo": float(edges[b]), "bin_hi": float(edges[b + 1]), "n": n}
        if n:
            row.update(mean_predicted=float(prob[m].mean()), observed_rate=float(y[m].mean()),
                       observed_rate_population=float(np.average(y[m], weights=w[m])))
            ece += n / len(y) * abs(row["observed_rate"] - row["mean_predicted"])
            ece_w += w[m].sum() / w.sum() * abs(row["observed_rate_population"] -
                                                float(np.average(prob[m], weights=w[m])))
        rows.append(row)
    return rows, float(ece), float(ece_w)


def firm_bootstrap(df, reps, seed, fn):
    """Resample firms (tickers) with replacement; fn(sub_df) -> {name: float}. Returns {name: [draws]}."""
    rng = np.random.default_rng(seed)
    firms = df["ticker"].unique()
    by = {f: np.flatnonzero(df["ticker"].values == f) for f in firms}
    draws = {}
    for _ in range(reps):
        idx = np.concatenate([by[f] for f in rng.choice(firms, len(firms), replace=True)])
        for k, v in fn(df.iloc[idx]).items():
            if is_num(v):
                draws.setdefault(k, []).append(float(v))
    return draws


def ci(draws, min_draws=20):
    if len(draws) < min_draws:
        return cc.INSUFFICIENT, cc.INSUFFICIENT
    return float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))


def mcnemar(y, a, b):
    """Exact McNemar test between two binary predictors on the same units (unweighted)."""
    from scipy.stats import binomtest
    a_only = int(((a == y) & (b != y)).sum())
    b_only = int(((a != y) & (b == y)).sum())
    n = a_only + b_only
    return a_only, b_only, (float(binomtest(a_only, n, 0.5).pvalue) if n else cc.INSUFFICIENT)


# ----------------------------------------------------------------------------------------------- main
def subsets(df):
    weak = df["filter_tier"] == "weak"
    model_only = weak & (df["matched_terms"].str.strip().str.lower() == "model (bare)")
    return {"all labeled units": np.ones(len(df), bool), "weak-only keyword matches": weak.values,
            "weak-only bare 'model' matches": model_only.values}


def evaluate(df, prob, pred, min_n, reps, seed):
    y, kw = df["y"].values, df["filter_tier"].isin(cc.POSITIVE_TIERS).astype(int).values
    df = df.assign(prob=prob, pred=pred, kw=kw)
    overall, strata = [], []
    for scheme, w in (("sample", None), ("population", df["weight"].values)):
        for model, p, s in (("classifier", pred, prob), ("keyword_filter", kw, None)):
            overall.append({"weighting": scheme, "model": model, **metrics(y, p, s, w, min_n=1)})
            for dim in ("period", "source_tier", "sector", "filter_tier"):
                for val, g in df.groupby(dim, sort=True):
                    ww = None if w is None else g["weight"].values
                    strata.append({"weighting": scheme, "model": model, "dimension": dim, "stratum": val or "(blank)",
                                   **metrics(g["y"].values, g[("pred" if model == "classifier" else "kw")].values,
                                             g["prob"].values if model == "classifier" else None, ww, min_n)})

    def boot_fn(sub):
        out = {}
        for model, col in (("classifier", "pred"), ("keyword_filter", "kw")):
            m = metrics(sub["y"].values, sub[col].values, None, sub["weight"].values, min_n=1)
            out.update({f"{model}:{k}": m[k] for k in CI_METRICS})
            for per in ("pre", "post"):
                g = sub[sub["period"] == per]
                if len(g):
                    mp = metrics(g["y"].values, g[col].values, None, g["weight"].values, min_n=1)
                    out[f"{model}:recall:{per}"], out[f"{model}:specificity:{per}"] = mp["recall"], mp["specificity"]
        return out
    draws = firm_bootstrap(df, reps, seed, boot_fn)
    for r in overall:
        for k in CI_METRICS:
            lo, hi = ci(draws.get(f"{r['model']}:{k}", [])) if r["weighting"] == "population" else ("", "")
            r[f"{k}_ci_lo"], r[f"{k}_ci_hi"] = lo, hi

    h2h = []
    for name, m in subsets(df).items():
        g = df[m]
        a_only, b_only, p = mcnemar(g["y"].values, g["pred"].values, g["kw"].values) if len(g) else (0, 0, cc.INSUFFICIENT)
        for scheme in ("sample", "population"):
            for model, col in (("classifier", "pred"), ("keyword_filter", "kw")):
                ww = g["weight"].values if scheme == "population" else None
                mm = metrics(g["y"].values, g[col].values, g["prob"].values if model == "classifier" else None, ww,
                             min_n)
                h2h.append({"subset": name, "weighting": scheme, "model": model, **mm,
                            "share_truly_ai": (float(np.average(g["y"], weights=ww)) if len(g) >= min_n
                                               else cc.INSUFFICIENT),
                            "only_classifier_correct": a_only, "only_keyword_correct": b_only,
                            "mcnemar_exact_p": p})
    # sensitivity / specificity draws for the prevalence correction in score_full_corpus.py
    n = min(len(v) for v in draws.values()) if draws else 0
    sens_spec = []
    for i in range(n):
        row = {"draw": i}
        for key in ("recall", "specificity", "recall:pre", "specificity:pre", "recall:post", "specificity:post"):
            for model in ("classifier", "keyword_filter"):
                v = draws.get(f"{model}:{key}", [])
                row[f"{model}_{key.replace(':', '_')}"] = v[i] if i < len(v) else ""
        sens_spec.append(row)
    return overall, strata, h2h, sens_spec


def weighted_point(df, col, period=None):
    g = df if period is None else df[df["period"] == period]
    if len(g) == 0:
        return {}
    m = metrics(g["y"].values, g[col].values, None, g["weight"].values, min_n=1)
    return {"sensitivity": m["recall"], "specificity": m["specificity"], "n": len(g)}


def model_card(path, info):
    lines = [
        "# AI-sentence classifier: model card",
        "",
        f"**Status: {cc.STATUS_LABEL}.** The frozen keyword filter (`filter_earnings_calls.py`) remains the primary "
        "measure; this classifier is a robustness check and never replaces it. No firm is characterised as "
        "\"AI washing\" by this model.",
        "",
        f"- Reportable: **{info['reportable']}** ({info['reportable_reason']})",
        f"- Quality gate passed: **{info['passed_quality_gate']}** "
        f"(kappa >= {info['min_kappa']}, Youden J >= {info['min_youden']}; out-of-fold, population-weighted)",
        f"- Encoder: `{info['encoder']}` (revision `{info['encoder_revision']}`), embedding dimension "
        f"{info['embedding_dim']}, context window: one unit before and after, markers [PREV]/[TARGET]/[NEXT], "
        f"neighbours cut to {info['context_max_words']} words",
        f"- Classifier: logistic regression, L2 penalty, class weighting = `{info['class_weight']}` "
        f"({info['class_weight_reason']})",
        f"- Labels: {info['n_labels']} adjudicated units ({info['n_positive']} about AI, {info['n_negative']} not) "
        f"from {info['n_firms']} firms; label rules: {info['label_rules']}",
        f"- Validation: {info['outer_folds']}-fold grouped (by ticker) outer CV; inner {info['inner_folds']}-fold "
        "grouped CV on training firms only picks C (log loss) and the threshold (max F1)",
        f"- Final model: C = {info['final_C']}, threshold = {info['final_threshold']}",
        "",
        "## Out-of-fold performance (population-weighted)",
        "",
        "| model | precision | recall | specificity | F1 | kappa |",
        "|---|---|---|---|---|---|",
    ]
    for r in info["overall_population"]:
        lines.append("| {model} | {p} | {r} | {s} | {f} | {k} |".format(
            model=r["model"], **{x: cc.fmt(r[y]) if is_num(r[y]) else r[y]
                                 for x, y in (("p", "precision"), ("r", "recall"), ("s", "specificity"),
                                              ("f", "f1"), ("k", "kappa"))}))
    lines += ["", "See validation_metrics.csv, validation_by_stratum.csv, keyword_head_to_head.csv and "
              "calibration_bins.csv for the full tables. No sentence text is stored in any results file.", ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    import joblib
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels", default=str(cc.LABELS))
    ap.add_argument("--manifest", default=str(cc.LABELS_MANIFEST))
    ap.add_argument("--encoder", default=cc.DEFAULT_ENCODER)
    ap.add_argument("--encoder-revision")
    ap.add_argument("--context-max-words", type=int, default=bf.CONTEXT_MAX_WORDS)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--class-weight", choices=["none", "balanced"], default="none")
    ap.add_argument("--outer-folds", type=int, default=5)
    ap.add_argument("--inner-folds", type=int, default=4)
    ap.add_argument("--min-stratum-n", type=int, default=20)
    ap.add_argument("--bootstrap-reps", type=int, default=1000)
    ap.add_argument("--min-kappa", type=float, default=0.6)
    ap.add_argument("--min-youden", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=cc.SEED)
    ap.add_argument("--results-dir", default=str(cc.RESULTS))
    ap.add_argument("--private-dir", default=str(cc.PRIVATE))
    args = ap.parse_args(argv)
    res, priv = Path(args.results_dir), Path(args.private_dir)

    df, manifest = cc.load_training_labels(args.labels, args.manifest)
    n_pos, n_neg, n_firms = int(df["y"].sum()), int((1 - df["y"]).sum()), df["ticker"].nunique()
    if len(df) < MIN_ELIGIBLE or min(n_pos, n_neg) < MIN_PER_CLASS:
        cc.stop(f"too few eligible labels to train ({len(df)} units, {n_pos} AI, {n_neg} not AI; need >= "
                f"{MIN_ELIGIBLE} with >= {MIN_PER_CLASS} per class)")
    if n_firms < 2 * args.outer_folds:
        cc.stop(f"{n_firms} firms is too few for {args.outer_folds}-fold grouped CV with inner folds")
    print(f"training on {len(df)} eligible labels ({n_pos} AI / {n_neg} not AI) from {n_firms} firms")

    enc = bf.get_encoder(args.encoder, args.encoder_revision, args.batch_size)
    X = bf.embed_records(df, enc, priv / "embedding_cache", args.context_max_words)
    y, groups = df["y"].values, df["ticker"].values
    cw = None if args.class_weight == "none" else "balanced"

    prob, pred, fold, records = nested_cv(X, y, groups, args.outer_folds, args.inner_folds, GRID_C, cw, args.seed)
    for r in records:
        if set(r["tuning_groups"]) & set(r["test_groups"]):          # guard: must never happen
            cc.stop(f"fold {r['fold']}: tuning used held-out firms")
    overall, strata, h2h, sens_spec = evaluate(df, prob, pred, args.min_stratum_n, args.bootstrap_reps, args.seed)
    cal, ece, ece_w = calibration(y, prob, df["weight"].values)

    final = tune(X, y, groups, GRID_C, args.inner_folds, cw, args.seed)
    model = make_model(final["C"], cw, args.seed).fit(X, y)
    (priv / "model").mkdir(parents=True, exist_ok=True)
    model_path = priv / "model" / "classifier.joblib"
    joblib.dump({"model": model, "threshold": final["threshold"], "C": final["C"], "encoder": enc.name,
                 "encoder_revision": enc.revision, "context_max_words": args.context_max_words,
                 "feature_format": bf.FORMAT_VERSION}, model_path)

    # private, unit-level
    cc.write_private_csv(priv / "oof_predictions.csv",
                         [{"unit_id": u, "ticker": t, "fold": int(f), "prob": float(p), "pred": int(q), "gold": int(g)}
                          for u, t, f, p, q, g in zip(df["unit_id"], groups, fold, prob, pred, y)],
                         ["unit_id", "ticker", "fold", "prob", "pred", "gold"])
    cc.write_json(priv / "cv_fold_firms.json", [{k: r[k] for k in ("fold", "train_groups", "test_groups",
                                                                    "tuning_groups")} for r in records])
    # public, aggregate
    res.mkdir(parents=True, exist_ok=True)
    mfields = ["weighting", "model", "n", "n_positive", "n_negative"] + METRIC_KEYS + \
        [f"{k}_ci_{s}" for k in CI_METRICS for s in ("lo", "hi")]
    for r in overall:
        r.update(ece=ece if r["model"] == "classifier" and r["weighting"] == "sample" else
                 ece_w if r["model"] == "classifier" else NA_SCORE)
    cc.write_public_csv(res / "validation_metrics.csv", overall, mfields + ["ece"])
    cc.write_public_csv(res / "validation_by_stratum.csv", strata,
                        ["weighting", "model", "dimension", "stratum", "n", "n_positive", "n_negative"] + METRIC_KEYS)
    cc.write_public_csv(res / "keyword_head_to_head.csv", h2h,
                        ["subset", "weighting", "model", "n", "n_positive", "n_negative", "share_truly_ai"] +
                        METRIC_KEYS + ["only_classifier_correct", "only_keyword_correct", "mcnemar_exact_p"])
    cc.write_public_csv(res / "calibration_bins.csv", cal,
                        ["bin", "bin_lo", "bin_hi", "n", "mean_predicted", "observed_rate", "observed_rate_population"])
    cc.write_public_csv(res / "cv_folds.csv",
                        [{**{k: r[k] for k in ("fold", "n_train", "n_test", "C", "threshold", "inner_log_loss",
                                               "inner_folds")}, "n_test_firms": len(r["test_groups"])}
                         for r in records],
                        ["fold", "n_train", "n_test", "n_test_firms", "C", "threshold", "inner_log_loss",
                         "inner_folds"])
    if sens_spec:
        cc.write_public_csv(res / "sens_spec_bootstrap.csv", sens_spec, list(sens_spec[0]))
    test_enc = enc.name.startswith("test:")
    try:
        from figures import calibration_plot
        calibration_plot(cal, res / "calibration_plot.png",
                         f"{len(df)} adjudicated units, {n_firms} firms; {cc.STATUS_LABEL}"
                         + ("; TEST ENCODER, NOT REPORTABLE" if test_enc else ""))
    except ImportError:
        print("matplotlib not installed: calibration_plot.png skipped")

    pop = {r["model"]: r for r in overall if r["weighting"] == "population"}
    c = pop["classifier"]
    youden = (c["recall"] + c["specificity"] - 1) if is_num(c["recall"]) and is_num(c["specificity"]) else None
    passed = bool(is_num(c["kappa"]) and c["kappa"] >= args.min_kappa and youden is not None
                  and youden >= args.min_youden)
    reportable = not test_enc
    status = {
        "status_label": cc.STATUS_LABEL, "validation_completed": True, "reportable": reportable,
        "reportable_reason": "test encoder: unit-test run only" if test_enc else "adjudicated human labels",
        "passed_quality_gate": passed, "min_kappa": args.min_kappa, "min_youden": args.min_youden,
        "oof_kappa": c["kappa"], "oof_youden": youden, "created_utc": cc.now_utc(),
        "encoder": enc.name, "encoder_revision": enc.revision, "embedding_dim": int(X.shape[1]),
        "context_max_words": args.context_max_words, "feature_format": bf.FORMAT_VERSION,
        "class_weight": args.class_weight, "final_C": final["C"], "final_threshold": final["threshold"],
        "model_sha256": cc.sha256_file(model_path), "labels_sha256": manifest["labels_sha256"],
        "label_rules": manifest.get("rules", {}), "label_counts": manifest.get("counts", {}),
        "n_labels": len(df), "n_positive": n_pos, "n_negative": n_neg, "n_firms": int(n_firms),
        "outer_folds": len(records), "inner_folds": args.inner_folds,
        "sens_spec_population": {
            model: {"pooled": weighted_point(df.assign(kw=df["filter_tier"].isin(cc.POSITIVE_TIERS).astype(int),
                                                       pred=pred), col),
                    **{per: weighted_point(df.assign(kw=df["filter_tier"].isin(cc.POSITIVE_TIERS).astype(int),
                                                     pred=pred), col, per) for per in ("pre", "post")}}
            for model, col in (("classifier", "pred"), ("keyword_filter", "kw"))},
    }
    cc.write_json(res / "validation_status.json", status)
    model_card(res / "model_card.md", {
        **status, "class_weight_reason": ("default: no reweighting; class imbalance is handled by tuning the "
                                          "threshold inside each training fold") if cw is None else
        "requested with --class-weight balanced",
        "overall_population": [pop["classifier"], pop["keyword_filter"]]})
    print(f"\nOut-of-fold (population-weighted): classifier kappa {cc.fmt(c['kappa'])}, "
          f"precision {cc.fmt(c['precision'])}, recall {cc.fmt(c['recall'])}; keyword filter kappa "
          f"{cc.fmt(pop['keyword_filter']['kappa'])}")
    print(f"quality gate passed: {passed}; reportable: {reportable}. Results in {res}; model in {model_path}")


if __name__ == "__main__":
    cc.run_cli(main)
