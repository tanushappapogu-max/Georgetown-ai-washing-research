"""Score the blind tone sheets: how well do Tanush and Advik agree with Prof. Schloetzer, and with each other?

Compares, on the same 50 sentences (build_blind_tone.py): each coder vs his tone, each coder vs his strict_tone,
Tanush vs Advik, and the v2 model (out-of-fold, so it never trained on the sentence) vs his tone and vs each coder.
Kappa is Cohen's (0 = chance, 1 = perfect) with a 95% range from resampling the sentences. Sentences a coder marks
not_ai are left out of that coder's comparisons and counted.

Reads   sp493/validation/labels/blind_tone/blind_tone_key.csv and the two coded sheets (default:
        labels/blind_tone/coded/blind_tone_sheet_<coder>_coded.csv; download each Google Sheet as CSV to that name),
        labels/jason_v3/validation_sample_v3_coding.csv, sp493/model/out/v2/human_labels/oof_predictions.csv
Writes  sp493/validation/labels/blind_tone/results.md and a tracked copy, sp493/validation/blind_tone_results.md
        (counts and agreement only: no text, no per-sentence codes, so it can't unblind a coder)

Usage: python3 sp493/validation/score_blind_tone.py [--tanush PATH] [--advik PATH]
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from sklearn.metrics import cohen_kappa_score

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIR = HERE / "labels" / "blind_tone"
JASON = HERE / "labels" / "jason_v3" / "validation_sample_v3_coding.csv"
OOF = ROOT / "sp493" / "model" / "out" / "v2" / "human_labels" / "oof_predictions.csv"
TONES = ["positive", "neutral", "negative"]


def read(path, enc="utf-8-sig"):
    with open(path, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))


def kappa(a, b, reps=2000, seed=20261217):
    a, b = np.array(a), np.array(b)
    k = cohen_kappa_score(a, b, labels=TONES)
    rng = np.random.default_rng(seed)
    ks = []
    for _ in range(reps):
        i = rng.integers(0, len(a), len(a))
        if len(set(a[i]) | set(b[i])) > 1:
            ks.append(cohen_kappa_score(a[i], b[i], labels=TONES))
    lo, hi = np.percentile(ks, [2.5, 97.5])
    pos = cohen_kappa_score(a == "positive", b == "positive")
    return k, lo, hi, (a == b).mean(), pos


def compare(name_a, A, name_b, B, lines):
    common = [i for i in A if i in B and A[i] in TONES and B[i] in TONES]
    a, b = [A[i] for i in common], [B[i] for i in common]
    k, lo, hi, agree, pos = kappa(a, b)
    lines.append(f"| {name_a} vs {name_b} | {len(common)} | {k:.2f} ({lo:.2f} to {hi:.2f}) | {pos:.2f} | "
                 f"{100 * agree:.0f}% |")
    conf = [[sum(1 for x, y in zip(a, b) if x == r and y == c) for c in TONES] for r in TONES]
    return f"{name_a} (rows) vs {name_b} (columns): " + "; ".join(
        f"{r} " + "/".join(str(v) for v in row) for r, row in zip(TONES, conf))


def paired(name, C, M, H, lines, reps=2000, seed=20261217):
    """Coder and model vs his tone on the same sentences, with a 95% range for the difference."""
    common = [i for i in C if C[i] in TONES and M.get(i) in TONES and H.get(i) in TONES]
    c, m, h = (np.array([X[i] for i in common]) for X in (C, M, H))
    kc, km = cohen_kappa_score(c, h, labels=TONES), cohen_kappa_score(m, h, labels=TONES)
    rng = np.random.default_rng(seed)
    d = []
    for _ in range(reps):
        i = rng.integers(0, len(common), len(common))
        if len(set(h[i])) > 1:
            d.append(cohen_kappa_score(c[i], h[i], labels=TONES) - cohen_kappa_score(m[i], h[i], labels=TONES))
    lo, hi = np.percentile(d, [2.5, 97.5])
    both = sum(1 for x, y, z in zip(c, m, h) if x == y == "positive" and z == "neutral")
    lines.append(f"| {name} | {len(common)} | {kc:.2f} | {km:.2f} | {kc - km:+.2f} ({lo:+.2f} to {hi:+.2f}) | "
                 f"{sum((c == 'positive') & (h == 'neutral'))} / {sum((m == 'positive') & (h == 'neutral'))} "
                 f"({both} the same) |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for c in ("tanush", "advik"):
        ap.add_argument(f"--{c}", default=str(DIR / "coded" / f"blind_tone_sheet_{c}_coded.csv"))
    a = ap.parse_args()
    key = {r["item_id"]: r["sample_id"] for r in read(DIR / "blind_tone_key.csv")}
    jas = {r["sample_id"]: r for r in read(JASON)}
    his = {i: jas[s]["tone"].strip().lower() for i, s in key.items()}
    strict = {i: jas[s]["strict_tone"].strip().lower() for i, s in key.items()}
    coders, not_ai, blank = {}, {}, {}
    for c in ("tanush", "advik"):
        p = Path(getattr(a, c))
        if not p.exists():
            print(f"no sheet for {c} yet ({p}); skipping")
            continue
        got = {r["item_id"].strip(): r["tone"].strip().lower().replace("not ai", "not_ai") for r in read(p)}
        bad = {i: t for i, t in got.items() if t not in TONES + ["not_ai", ""]}
        if bad:
            raise SystemExit(f"{p}: tone must be positive / neutral / negative / not_ai, got {bad}")
        coders[c] = {i: t for i, t in got.items() if i in key}
        not_ai[c] = sum(t == "not_ai" for t in coders[c].values())
        blank[c] = sum(t == "" for t in coders[c].values())
    model = {}
    if OOF.exists():
        s2i = {s: i for i, s in key.items()}
        for r in read(OOF):
            if r["item"] in s2i and r["tone_label"]:
                p = [float(r[f"p_tone_{t}"]) for t in TONES]
                model[s2i[r["item"]]] = TONES[int(np.argmax(p))]
    lines = ["# Blind tone check: do we agree with Prof. Schloetzer?", "",
             f"{len(key)} of his AI sentences, coded by "
             + (" and ".join(c.capitalize() for c in coders) or "nobody yet")
             + " without seeing his codes (build_blind_tone.py). Kappa: Cohen's, 0 = chance, 1 = perfect, "
             "95% range from resampling sentences. Positive-or-not kappa treats neutral and negative as one.", "",
             "| comparison | sentences | kappa (95% range) | positive-or-not kappa | same code |",
             "|---|---:|---|---:|---:|"]
    notes = []
    for c, codes in coders.items():
        notes.append(compare(c.capitalize(), codes, "his tone", his, lines))
        compare(c.capitalize(), codes, "his strict tone", strict, lines)
    if len(coders) == 2:
        notes.append(compare("Tanush", coders["tanush"], "Advik", coders["advik"], lines))
    if model:
        notes.append(compare("Model (v2, out-of-fold)", model, "his tone", his, lines))
        for c, codes in coders.items():
            compare("Model (v2, out-of-fold)", model, c.capitalize(), codes, lines)
    if model and coders:
        lines += ["", "Same sentences only (each coder's tone sentences that the model also has), so the coder and "
                  "the model are compared on equal footing:", "",
                  "| coder | sentences | coder vs his tone | model vs his tone | difference (95% range) | "
                  "upbeat where he said neutral: coder / model |", "|---|---:|---:|---:|---|---|"]
        for c, codes in coders.items():
            paired(c.capitalize(), codes, model, his, lines)
    lines += ["", "Confusion counts (positive / neutral / negative):", ""] + [f"- {n}" for n in notes]
    lines += ["", "Left out: " + "; ".join(f"{c} marked {not_ai[c]} not_ai and left {blank[c]} blank"
                                          for c in coders) if coders else "No coded sheets yet."]
    lines += ["", "How to read it: if we agree with him at about the model's level, tone's definition is the "
              "problem, not the model; write one rule with him. If we agree with him well above the model, the model "
              "is the problem; more hand codes and a retrain without the word-rule stage for tone."]
    (DIR / "results.md").write_text("\n".join(lines) + "\n")
    (HERE / "blind_tone_results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
