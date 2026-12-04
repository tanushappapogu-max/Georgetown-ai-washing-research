"""How good is the model? Compares its out-of-fold predictions with the human gold labels, next to the baselines.

about_ai      accuracy, precision, recall, F1 and Cohen's kappa against the gold label, unweighted and weighted by the
              sampling weights (weighted = what you would expect over all sentences, not just the sample). Baseline:
              the frozen keyword filter (core or weak-only hit = AI), on the same task-1 sentences.
tone, specificity, actuality
              accuracy, macro-F1 and the confusion matrix. Baseline: the weak-label rules on the same sentences.
Reads   out/human_labels/oof_predictions.csv (finetune.py), out/weak_labels/, sp493/validation/sample_key.csv
Writes  sp493/model/results/eval_report.md and eval_metrics.json (numbers only, no text: safe to commit)
Usage:  python sp493/model/evaluate.py [--smoke]
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import HEADS, MODEL_DIR, OUT, ROOT  # noqa: E402

RESULTS = MODEL_DIR / "results"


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
            "f1": float(2 * prec * rec / (prec + rec)) if prec + rec else float("nan")}


def macro_f1(y, p, k):
    f1s = []
    for c in range(k):
        tp, fp, fn = np.sum((p == c) & (y == c)), np.sum((p == c) & (y != c)), np.sum((p != c) & (y == c))
        if tp + fp + fn:
            f1s.append(2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f1s)) if f1s else float("nan")


def main():
    smoke = "--smoke" in sys.argv                   # read the made-up smoke labels; write smoke_* files
    folder = OUT / ("human_labels_smoke" if smoke else "human_labels")
    rows = list(csv.DictReader(open(folder / "oof_predictions.csv", encoding="utf-8")))
    key = {r["unit_id"]: r for r in csv.DictReader(open(ROOT / "sp493/validation/sample_key.csv", encoding="utf-8"))}
    weak = {h: np.load(OUT / "weak_labels" / f"{h}.npy", mmap_mode="r") for h in HEADS}
    metrics, md = {}, ["# Model evaluation (out-of-fold, against human gold labels)", ""]
    for h, cats in HEADS.items():
        lab = [r for r in rows if r[f"{h}_label"] in cats]
        if not lab:
            continue
        y = np.array([cats.index(r[f"{h}_label"]) for r in lab])
        prob = np.array([[float(r[f"p_{h}_{c}"]) for c in cats] for r in lab])
        p = prob.argmax(1)
        w = np.array([float(r["weight"]) for r in lab])
        m = {"n": len(lab), "kappa": kappa(y, p, len(cats))}
        md += [f"## {h} ({len(lab)} sentences)", ""]
        if h == "about_ai":
            m["model"], m["model_weighted"] = binary(y, p, np.ones_like(w)), binary(y, p, w)
            t1 = [i for i, r in enumerate(lab) if r["task"] == "1" and r["item"] in key]
            if t1:
                kw = np.array([1 if key[lab[i]["item"]]["filter_tier"] in ("core", "weak") else 0 for i in t1])
                m["keyword_filter_task1_weighted"] = binary(y[t1], kw, w[t1])
                m["model_task1_weighted"] = binary(y[t1], p[t1], w[t1])
            md += ["| | accuracy | precision | recall | F1 |", "|---|---:|---:|---:|---:|"]
            for name in ("model", "model_weighted", "model_task1_weighted", "keyword_filter_task1_weighted"):
                if name in m:
                    v = m[name]
                    md.append(f"| {name.replace('_', ' ')} | {v['accuracy']:.3f} | {v['precision']:.3f} | "
                              f"{v['recall']:.3f} | {v['f1']:.3f} |")
        else:
            m["accuracy"], m["macro_f1"] = float(np.mean(p == y)), macro_f1(y, p, len(cats))
            wl = np.array([int(weak[h][int(r["row"])]) for r in lab])
            has = wl >= 0
            if has.any():
                m["weak_rules"] = {"covered": int(has.sum()), "accuracy": float(np.mean(wl[has] == y[has])),
                                   "macro_f1": macro_f1(y[has], wl[has], len(cats))}
            conf = np.zeros((len(cats), len(cats)), dtype=int)
            for a, b in zip(y, p):
                conf[a, b] += 1
            m["confusion"] = conf.tolist()
            md += [f"Model: accuracy {m['accuracy']:.3f}, macro-F1 {m['macro_f1']:.3f}, kappa {m['kappa']:.3f}."]
            if "weak_rules" in m:
                wr = m["weak_rules"]
                md += [f"Weak rules (where they vote, {wr['covered']}): accuracy {wr['accuracy']:.3f}, "
                       f"macro-F1 {wr['macro_f1']:.3f}."]
            md += ["", "| gold \\ predicted | " + " | ".join(cats) + " |", "|---|" + "---:|" * len(cats)]
            md += [f"| {cats[i]} | " + " | ".join(str(x) for x in conf[i]) + " |" for i in range(len(cats))]
        md.append("")
        metrics[h] = m
    RESULTS.mkdir(exist_ok=True)
    pre = "smoke_" if smoke else ""
    (RESULTS / f"{pre}eval_metrics.json").write_text(json.dumps(metrics, indent=1))
    (RESULTS / f"{pre}eval_report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
