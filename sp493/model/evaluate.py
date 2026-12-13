"""How good is the model? Compares its out-of-fold predictions with the human labels, next to the baselines.

about_ai      The headline is the plain (unweighted) F1 on the coded sentences, model vs the keyword filter's core terms, the
              study's main measure, on the same sentences. The interval resamples firms. "Better" or "worse" is said only
              if the interval of the difference leaves out 0. (Core + weak terms is shown too; it is an easy baseline.)
              Then by filter tier and era, then weighted by the sampling weights. Read the weighted recall with care:
              the sentences the filter did not flag carry 96% of the weight, so one coded sentence can move it a lot.
tone          positive or not (the sample has only 7 negatives, too few for a category of their own), plus the confusion
              matrix. specificity and actuality: accuracy, macro-F1 and the confusion matrix. Baseline: the weak rules.
A head with no human labels is listed as NOT VALIDATED.
v2 (SP493_MODEL=v2) has two coded samples. about_ai is scored on Prof. Schloetzer's sample, as in run 1, and the
tone sample is reported after it; the other heads are scored on every coded sentence and then per sample. Until
someone codes time, the time head gets two checks instead: against its own rules on the coded sentences, which it
never trained on (time_vs_rules: did it learn the rules?), and against the coders' actuality codes
(time_vs_actuality: not the same question, but the only human check there is).
Reads   out/human_labels/oof_predictions.csv (finetune.py), out/weak_labels/, sp493/validation/sample_key.csv and
        sample_v2_key.csv (for v2: the same files under out/v2/)
Writes  sp493/model/results/eval_report.md and eval_metrics.json (numbers only, no text: safe to commit; for v2 in
        results_v2/)
Usage:  python sp493/model/evaluate.py [--smoke]
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import HEADS, HUMAN_LABELS, RESULTS, ROOT, RUN_DIR, WEAK_LABELS  # noqa: E402


def kappa(a, b, k):
    a, b = np.asarray(a), np.asarray(b)
    po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in range(k))
    return float((po - pe) / (1 - pe)) if pe < 1 else 1.0


def binary(y, p, w):
    y, p, w = (np.asarray(v, dtype=float) for v in (y, p, w))
    tp, fp, fn = (np.sum(w * ((p == 1) & (y == 1))), np.sum(w * ((p == 1) & (y == 0))),
                  np.sum(w * ((p == 0) & (y == 1))))
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    return {"accuracy": float(np.sum(w * (p == y)) / np.sum(w)), "precision": float(prec), "recall": float(rec),
            "f1": float(2 * tp / (2 * tp + fp + fn)) if tp + fp + fn else float("nan")}


def macro_f1(y, p, k):
    f1s = []
    for c in range(k):
        tp, fp, fn = np.sum((p == c) & (y == c)), np.sum((p == c) & (y != c)), np.sum((p != c) & (y == c))
        if tp + fp + fn:
            f1s.append(2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f1s)) if f1s else float("nan")


def by_firm(tickers, stat, reps=2000, seed=20261210):
    """95% interval for stat(row indices), resampling whole firms (a firm's sentences are not independent)."""
    tickers = np.asarray(tickers)
    groups = [np.flatnonzero(tickers == t) for t in np.unique(tickers)]
    rng = np.random.default_rng(seed)
    draws = [stat(np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))])) for _ in range(reps)]
    return [float(x) for x in np.nanquantile(draws, [0.025, 0.975])]


def report_about_ai(lab, y, p, w, key):
    """Returns (metrics, markdown lines)."""
    ones = np.ones(len(y))
    m = {"model": binary(y, p, ones), "model_weighted": binary(y, p, w)}
    ci = by_firm([r["ticker"] for r in lab], lambda i: binary(y[i], p[i], ones[i])["f1"])
    m["model_f1_ci"] = ci
    row = lambda name, v: (f"| {name} | {v['accuracy']:.3f} | {v['precision']:.3f} | {v['recall']:.3f} | "  # noqa: E731
                           f"{v['f1']:.3f} |")
    head = ["| | accuracy | precision | recall | F1 |", "|---|---:|---:|---:|---:|"]
    md = [f"On the {len(y)} coded sentences as they are (not weighted):", ""] + head + [row("model", m["model"])]
    t1 = np.array([i for i, r in enumerate(lab) if r["task"] == "1" and r["item"] in key], dtype=int)
    if not len(t1):
        return m, md + ["", f"Model F1 95% interval: {ci[0]:.3f} to {ci[1]:.3f}.", ""]
    tier = np.array([key[lab[i]["item"]]["filter_tier"] for i in t1])
    era = np.array([key[lab[i]["item"]]["period"] for i in t1])
    yt, pt, wt, tick = y[t1], p[t1], w[t1], [lab[i]["ticker"] for i in t1]
    core, both = (tier == "core").astype(int), np.isin(tier, ["core", "weak"]).astype(int)
    one = np.ones(len(t1))
    f1 = lambda q, i: binary(yt[i], q[i], one[i])["f1"]  # noqa: E731
    m["keyword_core"], m["keyword_core_or_weak"] = binary(yt, core, one), binary(yt, both, one)
    m["keyword_core_weighted"], m["model_task1_weighted"] = binary(yt, core, wt), binary(yt, pt, wt)
    m["f1_difference"] = f1(pt, np.arange(len(t1))) - f1(core, np.arange(len(t1)))
    m["f1_difference_ci"] = by_firm(tick, lambda i: f1(pt, i) - f1(core, i))
    lo, hi = m["f1_difference_ci"]
    m["verdict"] = ("better than the keyword filter" if lo > 0 else "worse than the keyword filter" if hi < 0
                    else "no clear difference from the keyword filter")
    md += [row("keyword filter, core terms", m["keyword_core"]), row("keyword filter, core + weak terms",
                                                                      m["keyword_core_or_weak"]), "",
           f"Model F1 95% interval: {ci[0]:.3f} to {ci[1]:.3f}. Model minus core filter: {m['f1_difference']:+.3f} "
           f"({lo:+.3f} to {hi:+.3f}): **{m['verdict']}**.", "",
           "| sentences | coded | human yes | model yes | model right |", "|---|---:|---:|---:|---:|"]
    m["by_group"] = {}
    for label, values in (("tier", tier), ("era", era)):
        for v in dict.fromkeys(["core", "weak", "borderline", "none"] if label == "tier" else ["pre", "early", "agent"]):
            k = values == v
            if k.any():
                g = {"n": int(k.sum()), "human_yes": int(yt[k].sum()), "model_yes": int(pt[k].sum()),
                     "accuracy": float(np.mean(yt[k] == pt[k]))}
                m["by_group"][f"{label}:{v}"] = g
                md.append(f"| {label}: {v} | {g['n']} | {g['human_yes']} | {g['model_yes']} | {g['accuracy']:.1%} |")
    md += ["", "Weighted to all sentences (see the caution at the top of evaluate.py):", ""] + head
    md += [row("model", m["model_task1_weighted"]), row("keyword filter, core terms", m["keyword_core_weighted"])]
    return m, md


SAMPLE = {"1": "Prof. Schloetzer's sample", "2": "task 2", "tone": "the tone sample"}


def time_vs_actuality(rows):
    """(metrics, markdown lines): what the time head says about the AI sentences the coders gave an actuality."""
    cats, acts = HEADS["time"], HEADS["actuality"]
    lab = [r for r in rows if r["actuality_label"] in acts]
    if not lab:
        return {}, []
    pred = np.array([[float(r[f"p_time_{c}"]) for c in cats] for r in lab]).argmax(1)
    act = np.array([acts.index(r["actuality_label"]) for r in lab])
    table = [[int(np.sum((act == a) & (pred == t))) for t in range(len(cats))] for a in range(len(acts))]
    future = {acts[a]: (table[a][0] / sum(table[a]) if sum(table[a]) else None) for a in range(len(acts))}
    md = [f"Against the coders' actuality codes ({len(lab)} AI sentences, none seen in training). Actuality is a "
          "different question, but a planned sentence should mostly read as future and a realized one as present or "
          "past:", "", "| coded actuality \\ model's time | " + " | ".join(cats) + " | read as future |",
          "|---|" + "---:|" * (len(cats) + 1)]
    md += [f"| {acts[a]} | " + " | ".join(str(x) for x in table[a]) + " | "
           + (f"{future[acts[a]]:.0%}" if future[acts[a]] is not None else "") + " |" for a in range(len(acts))]
    return {"vs_actuality": {"n": len(lab), "table": table, "read_as_future": future}}, md + [""]


def time_vs_rules(rows, weak):
    """(metrics, markdown lines): the time head against its own rules on the coded sentences. While time has no human
    labels, neither stage trains it on a coded sentence, so these are sentences it has never seen."""
    cats = HEADS["time"]
    pred = np.array([[float(r[f"p_time_{c}"]) for c in cats] for r in rows]).argmax(1)
    rule = np.array([int(weak[int(r["row"])]) for r in rows])
    has = rule >= 0
    if not has.any():
        return {}, []
    table = [[int(np.sum((rule == a) & (pred == b))) for b in range(len(cats))] for a in range(len(cats))]
    silent = [int(np.sum(~has & (pred == b))) for b in range(len(cats))]
    agree = float(np.mean(pred[has] == rule[has]))
    md = [f"Against its own rules, on the {int(has.sum())} coded sentences the rules label (time was never trained on a "
          f"coded sentence): the model gives the rule's answer on {agree:.1%}. This checks that the head learned its "
          "rules, not that the rules are right.", "", "| rule \\ model's time | " + " | ".join(cats) + " |",
          "|---|" + "---:|" * len(cats)]
    md += [f"| {cats[a]} | " + " | ".join(str(x) for x in table[a]) + " |" for a in range(len(cats))]
    md += ["| (rules give no label) | " + " | ".join(str(x) for x in silent) + " |", ""]
    return {"vs_rules": {"n": int(has.sum()), "agreement": agree, "table": table, "rules_silent": silent}}, md


def main():
    smoke = "--smoke" in sys.argv                   # read the made-up smoke labels; write smoke_* files
    folder = RUN_DIR / "human_labels_smoke" if smoke else HUMAN_LABELS
    rows = list(csv.DictReader(open(folder / "oof_predictions.csv", encoding="utf-8")))
    key = {}                                        # item id -> hidden strata, for both task-1 samples (V#### and v2's S####)
    for name in ("sample_key.csv", "sample_v2_key.csv"):
        for r in csv.DictReader(open(ROOT / "sp493/validation" / name, encoding="utf-8")):
            key[r["unit_id"]] = r
    weak = {h: np.load(WEAK_LABELS / f"{h}.npy", mmap_mode="r") for h in HEADS}
    metrics, md = {}, ["# Model evaluation (out-of-fold, against human gold labels)", ""]
    for h, cats in HEADS.items():
        lab = [r for r in rows if r[f"{h}_label"] in cats]
        check, check_md = time_vs_actuality(rows) if h == "time" else ({}, [])
        if not lab:
            note = "Do not report this head."
            if h == "time":
                note = ("It is trained from rules alone: treat its numbers as exploratory until the time sheet is coded "
                        "(v2_labels.py --make-time-sheet).")
                more, more_md = time_vs_rules(rows, weak[h])
                check, check_md = {**more, **check}, more_md + check_md
            metrics[h] = {"n": 0, "validated": False, **check}
            md += [f"## {h}", "", f"**NOT VALIDATED: no human labels.** {note}", ""] + check_md
            continue
        other = []
        if h == "about_ai" and any(r["task"] == "1" for r in lab):     # run 1's sample is the yardstick for about_ai
            other = [r for r in lab if r["task"] != "1"]
            lab = [r for r in lab if r["task"] == "1"]
        y = np.array([cats.index(r[f"{h}_label"]) for r in lab])
        prob = np.array([[float(r[f"p_{h}_{c}"]) for c in cats] for r in lab])
        p = prob.argmax(1)
        w = np.array([float(r["weight"]) for r in lab])
        m = {"n": len(lab), "kappa": kappa(y, p, len(cats))}
        md += [f"## {h} ({len(lab)} sentences)", ""]
        if h == "about_ai":
            more, lines = report_about_ai(lab, y, p, w, key)
            m.update(more)
            md += lines
            for t in sorted({r["task"] for r in other}):
                rs = [r for r in other if r["task"] == t]
                yo = np.array([cats.index(r["about_ai_label"]) for r in rs])
                po = np.array([[float(r[f"p_about_ai_{c}"]) for c in cats] for r in rs]).argmax(1)
                m[f"sample_{t}"] = {"n": len(rs), "human_yes": int(yo.sum()), "model_yes": int(po.sum()),
                                    "accuracy": float(np.mean(yo == po))}
                md += ["", f"{SAMPLE.get(t, t).capitalize()} ({len(rs)} more sentences, not in the numbers above): the "
                       f"coders call {int(yo.sum())} about AI, the model {int(po.sum())}; they agree on "
                       f"{np.mean(yo == po):.1%}."]
        else:
            m["accuracy"], m["macro_f1"] = float(np.mean(p == y)), macro_f1(y, p, len(cats))
            wl = np.array([int(weak[h][int(r["row"])]) for r in lab])
            has = wl >= 0
            if has.any():
                m["weak_rules"] = {"covered": int(has.sum()), "accuracy": float(np.mean(wl[has] == y[has])),
                                   "macro_f1": macro_f1(y[has], wl[has], len(cats))}
            if h == "tone":
                m["positive_or_not"] = {"kappa": kappa(y == 0, p == 0, 2), **binary(y == 0, p == 0, np.ones_like(w))}
                v = m["positive_or_not"]
                md += [f"Positive or not: accuracy {v['accuracy']:.3f}, F1 {v['f1']:.3f}, kappa {v['kappa']:.3f}.", ""]
            conf = np.zeros((len(cats), len(cats)), dtype=int)
            for a, b in zip(y, p):
                conf[a, b] += 1
            m["confusion"] = conf.tolist()
            md += [f"Model: accuracy {m['accuracy']:.3f}, macro-F1 {m['macro_f1']:.3f}, kappa {m['kappa']:.3f}."]
            if "weak_rules" in m:
                wr = m["weak_rules"]
                md += [f"Weak rules (where they vote, {wr['covered']}): accuracy {wr['accuracy']:.3f}, "
                       f"macro-F1 {wr['macro_f1']:.3f}."]
            tasks = sorted({r["task"] for r in lab})
            if len(tasks) > 1:                      # v2: the samples were coded by different people, so show each
                m["by_sample"] = {}
                for t in tasks:
                    k = np.array([r["task"] == t for r in lab])
                    m["by_sample"][t] = {"n": int(k.sum()), "accuracy": float(np.mean(p[k] == y[k])),
                                         "macro_f1": macro_f1(y[k], p[k], len(cats))}
                    if h == "tone":
                        m["by_sample"][t]["positive_or_not_kappa"] = kappa(y[k] == 0, p[k] == 0, 2)
                md += ["By sample: " + "; ".join(
                    f"{SAMPLE.get(t, t)} ({v['n']}) accuracy {v['accuracy']:.3f}, macro-F1 {v['macro_f1']:.3f}"
                    + (f", positive-or-not kappa {v['positive_or_not_kappa']:.3f}" if h == "tone" else "")
                    for t, v in m["by_sample"].items()) + "."]
            md += ["", "| gold \\ predicted | " + " | ".join(cats) + " |", "|---|" + "---:|" * len(cats)]
            md += [f"| {cats[i]} | " + " | ".join(str(x) for x in conf[i]) + " |" for i in range(len(cats))]
            m.update(check)
            md += [""] + check_md if check_md else []
        md.append("")
        metrics[h] = m
    RESULTS.mkdir(exist_ok=True)
    pre = "smoke_" if smoke else ""
    (RESULTS / f"{pre}eval_metrics.json").write_text(json.dumps(metrics, indent=1))
    (RESULTS / f"{pre}eval_report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
