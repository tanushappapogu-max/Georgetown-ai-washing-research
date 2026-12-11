"""B7: score the human validation sample.

Reads   one or more label files (copies of sample.csv with coder columns filled; values are merged by unit_id)
        and sp493/validation/sample_key.csv (hidden strata, filter tier, sampling weights).
        Or the v2 sheet (columns sample_id, about_AI): the first one given is coder 1, a second is coder 2. Use
        --key sample_v2_key.csv. With one coder there is no agreement to report: the estimates rest on that coder alone.
Writes  sp493/validation/validation_results.csv and prints a summary.

Gold label per unit: `adjudicated_about_ai` when filled, otherwise the coders' label when they agree.
Unresolved disagreements and `unclear` gold labels are left out and counted.

Estimates (population-weighted by stratum cell; cell = period x source tier x filter tier):
  precision        P(really AI | filter flags it)    for any flag, core-term flags, weak-only flags
  recall           P(filter flags it | really AI)
  specificity      P(filter does not flag | not AI)
  observed share   share of units the filter flags
  true share       stratified estimate of the share of units really about AI
  corrected share  Rogan-Gladen: (observed + specificity - 1) / (recall + specificity - 1), clipped to [0, 1]
95% CIs: bootstrap, resampling labeled units within each cell (REPS draws, fixed seed).
Groups: overall, by period, by source tier, and by period x source tier.
Usage: python sp493/validation/score.py LABELS.csv [LABELS2.csv ...] [--key sample_key.csv]
"""
import argparse
import collections
import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
POS = {"core", "weak"}
REPS, SEED = 1000, 20261107
YES, NO, UNCLEAR = "1", "0", "unclear"


def norm(v):
    v = (v or "").strip().lower()
    if v in ("1", "yes", "y", "true", "ai"):
        return YES
    if v in ("0", "no", "n", "false"):
        return NO
    if v in ("unclear", "?", "u"):
        return UNCLEAR
    return None


def load_labels(paths):
    merged, v2_sheets = collections.defaultdict(dict), 0
    for p in paths:
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))
        if rows and "sample_id" in rows[0]:                          # the v2 sheet: one coder per file
            v2_sheets += 1
            rows = [{"unit_id": r["sample_id"], f"coder{v2_sheets}_about_ai": r["about_AI"]} for r in rows]
        for r in rows:
            for col in ("coder1_about_ai", "coder2_about_ai", "adjudicated_about_ai"):
                v = norm(r.get(col))
                if v is not None:
                    merged[r["unit_id"]][col] = v
    return merged


def cohen_kappa(pairs, cats):
    n = len(pairs)
    if n == 0:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in cats) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def gold_labels(labels):
    gold, unresolved, unclear = {}, 0, 0
    for uid, d in labels.items():
        g = d.get("adjudicated_about_ai")
        if g is None:
            a, b = d.get("coder1_about_ai"), d.get("coder2_about_ai")
            if a is not None and b is not None and a != b:
                unresolved += 1
                continue
            g = a if a is not None else b
        if g == UNCLEAR:
            unclear += 1
            continue
        if g is not None:
            gold[uid] = 1 if g == YES else 0
    return gold, unresolved, unclear


def estimate(cells):
    """cells: {cell: (population, [gold 0/1 ...])} -> dict of estimates (None where undefined)."""
    tot = sum(N for N, ys in cells.values() if ys)
    if tot == 0:
        return {}
    p = {c: (N, sum(ys) / len(ys)) for c, (N, ys) in cells.items() if ys}
    true_ai = sum(N * pc for N, pc in p.values())
    flagged = sum(N for c, (N, _) in p.items() if c[2] in POS)
    tp = sum(N * pc for c, (N, pc) in p.items() if c[2] in POS)
    neg_true = sum(N * (1 - pc) for N, pc in p.values())
    tn = sum(N * (1 - pc) for c, (N, pc) in p.items() if c[2] not in POS)
    out = {"observed_share": flagged / tot, "true_share": true_ai / tot,
           "precision_any": tp / flagged if flagged else None,
           "recall_any": tp / true_ai if true_ai else None,
           "specificity": tn / neg_true if neg_true else None}
    for tier in ("core", "weak"):
        nt = sum(N for c, (N, _) in p.items() if c[2] == tier)
        out[f"precision_{tier}"] = sum(N * pc for c, (N, pc) in p.items() if c[2] == tier) / nt if nt else None
    sens, spec = out["recall_any"], out["specificity"]
    if sens is not None and spec is not None and sens + spec - 1 > 0:
        out["corrected_share"] = min(1.0, max(0.0, (out["observed_share"] + spec - 1) / (sens + spec - 1)))
    else:
        out["corrected_share"] = None
    return out


def boot(cells, rng):
    return {c: (N, [rng.choice(ys) for _ in ys]) for c, (N, ys) in cells.items() if ys}


def score(key_rows, gold):
    cells_all = collections.defaultdict(lambda: [0, []])
    for r in key_rows:
        if not r["cell_population"]:                                 # v2's Mag 7 sentences: outside the population
            continue
        c = (r["period"], r["source_tier"], r["filter_tier"])
        cells_all[c][0] = int(r["cell_population"])
        if r["unit_id"] in gold:
            cells_all[c][1].append(gold[r["unit_id"]])
    groups = {"overall": lambda c: True}
    for p in sorted({c[0] for c in cells_all}):
        groups[f"period={p}"] = lambda c, p=p: c[0] == p
    for s in sorted({c[1] for c in cells_all}):
        groups[f"source={s}"] = lambda c, s=s: c[1] == s
        for p in sorted({c[0] for c in cells_all}):
            groups[f"period={p}, source={s}"] = lambda c, p=p, s=s: c[0] == p and c[1] == s
    rng = random.Random(SEED)
    rows = []
    for name, keep in groups.items():
        cells = {c: (N, ys) for c, (N, ys) in cells_all.items() if keep(c)}
        point = estimate(cells)
        if not point:
            continue
        draws = [estimate(boot(cells, rng)) for _ in range(REPS)]
        for m, v in point.items():
            vals = sorted(d[m] for d in draws if d.get(m) is not None)
            lo = vals[int(0.025 * len(vals))] if vals else None
            hi = vals[int(0.975 * len(vals)) - 1] if vals else None
            rows.append({"group": name, "measure": m, "estimate": v, "ci_lo": lo, "ci_hi": hi,
                         "labeled_units": sum(len(ys) for _, ys in cells.values())})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="+")
    ap.add_argument("--key", default=str(HERE / "sample_key.csv"))
    ap.add_argument("--out", default=str(HERE / "validation_results.csv"))
    args = ap.parse_args()
    labels = load_labels(args.labels)
    key_rows = list(csv.DictReader(open(args.key, encoding="utf-8")))
    both = [(d["coder1_about_ai"], d["coder2_about_ai"]) for d in labels.values()
            if "coder1_about_ai" in d and "coder2_about_ai" in d]
    binary = [(a, b) for a, b in both if UNCLEAR not in (a, b)]
    gold, unresolved, unclear = gold_labels(labels)
    rows = [{"group": "agreement", "measure": "kappa_3cat", "estimate": cohen_kappa(both, [YES, NO, UNCLEAR]),
             "ci_lo": "", "ci_hi": "", "labeled_units": len(both)},
            {"group": "agreement", "measure": "kappa_binary", "estimate": cohen_kappa(binary, [YES, NO]),
             "ci_lo": "", "ci_hi": "", "labeled_units": len(binary)},
            {"group": "agreement", "measure": "percent_agreement",
             "estimate": sum(a == b for a, b in both) / len(both) if both else float("nan"),
             "ci_lo": "", "ci_hi": "", "labeled_units": len(both)}]
    rows += score(key_rows, gold)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["group", "measure", "estimate", "ci_lo", "ci_hi", "labeled_units"])
        w.writeheader()
        w.writerows(rows)
    if not gold:
        raise SystemExit("no usable labels in those files")
    print(f"double-coded {len(both)}; gold {len(gold)}; unresolved disagreements {unresolved}; unclear {unclear}")
    for r in rows:
        if r["group"] in ("agreement", "overall") and isinstance(r["estimate"], float):
            ci = f" [{r['ci_lo']:.3f}, {r['ci_hi']:.3f}]" if isinstance(r["ci_lo"], float) else ""
            print(f"  {r['group']:9s} {r['measure']:17s} {r['estimate']:.3f}{ci}")


if __name__ == "__main__":
    main()
