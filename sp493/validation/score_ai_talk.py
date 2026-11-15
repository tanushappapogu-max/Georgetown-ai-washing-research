"""Score coding task 2 ("AI talk"; build_ai_talk_sample.py, AI_TALK_CODING_GUIDE.md).

Reads   coder A's sheet, coder B's sheet, optionally an adjudication file (item_id + adjudicated_<label> columns),
        and sp493/validation/ai_talk_key.csv (hidden strata, coder assignment, sampling weights).
Writes  sp493/validation/ai_talk_results.csv and prints a summary.

Labels: about_ai (1 / 0), tone (positive / neutral / negative), specificity (quantified / concrete / vague),
actuality (realized / planned / hypothetical). Common variants are accepted (e.g. "pos", "Positive", "done").
A row with tone, specificity or actuality filled but about_ai blank counts as about_ai = 1.
Gold label per item and label: the adjudicated value when given; otherwise, on a shared item, the coders' value when
they agree (disagreements are unresolved and left out); on a single-coded item, that coder's value. Tone,
specificity and actuality count only on items whose gold about_ai is 1.

Agreement on shared items: percent agreement and Cohen's kappa per label (content labels only where both coders
said about_ai = 1).
Estimates (population-weighted by cell; cell = period x group x section): the share of AI sentences in each
category of each label, plus "pattern" = positive AND vague AND not realized (the combination the classifier's
washing score is built from). Groups: overall, by period, by group, by period x group. 95% CIs: bootstrap,
resampling gold items within each cell (REPS draws, fixed seed).
Usage: python sp493/validation/score_ai_talk.py SHEET_A SHEET_B [--adjudicated FILE] [--key ai_talk_key.csv]
"""
import argparse
import collections
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score import cohen_kappa  # noqa: E402

REPS, SEED = 1000, 20261114
CATS = {
    "about_ai": {"1": ["1", "yes", "y", "true", "ai"], "0": ["0", "no", "n", "false", "not ai", "not about ai"]},
    "tone": {"positive": ["positive", "pos", "+"], "neutral": ["neutral", "neu", "neut", "0"],
             "negative": ["negative", "neg", "-"]},
    "specificity": {"quantified": ["quantified", "quant", "q", "number", "numbers", "numeric"],
                    "concrete": ["concrete", "c", "specific"], "vague": ["vague", "v", "general"]},
    "actuality": {"realized": ["realized", "realised", "r", "done", "happened", "real"],
                  "planned": ["planned", "plan", "p", "future"],
                  "hypothetical": ["hypothetical", "hypo", "h", "maybe", "possible"]},
}
CONTENT = ["tone", "specificity", "actuality"]
LOOKUP = {lab: {v: canon for canon, vs in cats.items() for v in vs} for lab, cats in CATS.items()}


def normalize(label, value):
    """Canonical category for a coder's entry, or None when blank or unrecognized."""
    return LOOKUP[label].get(" ".join((value or "").strip().lower().split()))


def read_sheet(path, prefix=""):
    """{item_id: {label: canonical value}} from a returned sheet (columns as in the blank sheet)."""
    out, unknown = {}, collections.Counter()
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        iid = (r.get("item_id") or "").strip()
        if not iid:
            continue
        vals = {}
        for lab in CATS:
            raw = r.get(prefix + lab, "")
            v = normalize(lab, raw)
            if v is not None:
                vals[lab] = v
            elif (raw or "").strip():
                unknown[(lab, raw.strip())] += 1
        if "about_ai" not in vals and any(lab in vals for lab in CONTENT):
            vals["about_ai"] = "1"           # coded the content but skipped about_ai: they read it as AI
        out[iid] = vals
    return out, unknown


def gold_labels(a, b, adjudicated, assigned):
    """Gold value per item per label, plus counts of unresolved disagreements per label."""
    gold, unresolved = {}, collections.Counter()
    for iid, who in assigned.items():
        adj, g = adjudicated.get(iid, {}), {}
        for lab in CATS:
            if lab in adj:
                g[lab] = adj[lab]
                continue
            va, vb = a.get(iid, {}).get(lab), b.get(iid, {}).get(lab)
            if who == "both":
                if va is not None and vb is not None:
                    if va == vb:
                        g[lab] = va
                    else:
                        unresolved[lab] += 1
                elif va is not None or vb is not None:
                    g[lab] = va if va is not None else vb
            else:
                v = va if who == "A" else vb
                if v is not None:
                    g[lab] = v
        if g.get("about_ai") != "1":
            g = {k: v for k, v in g.items() if k == "about_ai"}
        gold[iid] = g
    return gold, unresolved


def agreement(a, b, assigned):
    rows = []
    shared = [i for i, w in assigned.items() if w == "both"]
    for lab in CATS:
        pairs = []
        for i in shared:
            va, vb = a.get(i, {}).get(lab), b.get(i, {}).get(lab)
            if va is None or vb is None:
                continue
            if lab != "about_ai" and not (a[i].get("about_ai") == "1" and b[i].get("about_ai") == "1"):
                continue
            pairs.append((va, vb))
        rows.append({"group": "agreement", "label": lab, "category": "kappa",
                     "estimate": cohen_kappa(pairs, list(CATS[lab])), "ci_lo": "", "ci_hi": "", "items": len(pairs)})
        rows.append({"group": "agreement", "label": lab, "category": "percent_agreement",
                     "estimate": sum(x == y for x, y in pairs) / len(pairs) if pairs else float("nan"),
                     "ci_lo": "", "ci_hi": "", "items": len(pairs)})
    return rows


def pattern(g):
    """1 if positive AND vague AND not realized; None unless all three labels are known."""
    if not all(lab in g for lab in CONTENT):
        return None
    return int(g["tone"] == "positive" and g["specificity"] == "vague" and g["actuality"] != "realized")


def weighted_shares(cells):
    """cells: {cell: (population, [values])} -> {category: population-weighted share}."""
    tot = sum(N for N, vs in cells.values() if vs)
    if not tot:
        return {}
    out = collections.Counter()
    for N, vs in cells.values():
        if vs:
            for cat, k in collections.Counter(vs).items():
                out[cat] += N * k / len(vs)
    return {cat: v / tot for cat, v in out.items()}


def estimates(key_rows, gold):
    cell_pop, by_cell = {}, collections.defaultdict(lambda: collections.defaultdict(list))
    for r in key_rows:
        c = (r["period"], r["group"], r["section"])
        cell_pop[c] = int(r["cell_population"])
        g = gold.get(r["item_id"], {})
        if g.get("about_ai") != "1":
            continue
        for lab in CONTENT:
            if lab in g:
                by_cell[lab][c].append(g[lab])
        p = pattern(g)
        if p is not None:
            by_cell["pattern"][c].append("yes" if p else "no")
    periods = sorted({c[0] for c in cell_pop}, key=["pre", "2023", "2024-26"].index)
    groups_ = sorted({c[1] for c in cell_pop})
    groups = {"overall": lambda c: True}
    for p in periods:
        groups[f"period={p}"] = lambda c, p=p: c[0] == p
    for g in groups_:
        groups[f"group={g}"] = lambda c, g=g: c[1] == g
        for p in periods:
            groups[f"period={p}, group={g}"] = lambda c, p=p, g=g: c[0] == p and c[1] == g
    rng = random.Random(SEED)
    rows = []
    for lab in CONTENT + ["pattern"]:
        cats = list(CATS[lab]) if lab in CATS else ["yes"]
        for name, keep in groups.items():
            cells = {c: (cell_pop[c], vs) for c, vs in by_cell[lab].items() if keep(c)}
            point = weighted_shares(cells)
            if not point:
                continue
            draws = [weighted_shares({c: (N, [rng.choice(vs) for _ in vs]) for c, (N, vs) in cells.items()})
                     for _ in range(REPS)]
            for cat in cats:
                vals = sorted(d.get(cat, 0.0) for d in draws)
                rows.append({"group": name, "label": lab, "category": cat, "estimate": point.get(cat, 0.0),
                             "ci_lo": vals[int(0.025 * len(vals))], "ci_hi": vals[int(0.975 * len(vals)) - 1],
                             "items": sum(len(vs) for _, vs in cells.values())})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet_a")
    ap.add_argument("sheet_b")
    ap.add_argument("--adjudicated", default=None)
    ap.add_argument("--key", default=str(HERE / "ai_talk_key.csv"))
    ap.add_argument("--out", default=str(HERE / "ai_talk_results.csv"))
    args = ap.parse_args()
    a, unk_a = read_sheet(args.sheet_a)
    b, unk_b = read_sheet(args.sheet_b)
    adj = read_sheet(args.adjudicated, prefix="adjudicated_")[0] if args.adjudicated else {}
    key_rows = list(csv.DictReader(open(args.key, encoding="utf-8")))
    assigned = {r["item_id"]: r["assigned"] for r in key_rows}
    extra = (set(a) - {i for i, w in assigned.items() if w in ("both", "A")}) | \
        (set(b) - {i for i, w in assigned.items() if w in ("both", "B")})
    if extra:
        print(f"WARNING: {len(extra)} item ids are not assigned to that coder in the key (sheets swapped?): "
              f"{sorted(extra)[:5]}")
    for who, unk in (("A", unk_a), ("B", unk_b)):
        if unk:
            print(f"WARNING: coder {who} entries not recognized (left out): {dict(unk.most_common(8))}")
    gold, unresolved = gold_labels(a, b, adj, assigned)
    rows = agreement(a, b, assigned) + estimates(key_rows, gold)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["group", "label", "category", "estimate", "ci_lo", "ci_hi", "items"])
        w.writeheader()
        w.writerows(rows)
    n_ai = sum(1 for g in gold.values() if g.get("about_ai") == "1")
    print(f"items {len(assigned)}; gold about_ai=1 {n_ai}; unresolved disagreements {dict(unresolved)}")
    for r in rows:
        if r["group"] in ("agreement", "overall") and isinstance(r["estimate"], float):
            ci = f" [{r['ci_lo']:.3f}, {r['ci_hi']:.3f}]" if isinstance(r["ci_lo"], float) else ""
            print(f"  {r['group']:9s} {r['label']:11s} {r['category']:17s} {r['estimate']:.3f}{ci}  (n={r['items']})")


if __name__ == "__main__":
    main()
