"""Prof. Schloetzer's strict tone: how much of the upbeat AI talk is about real results, and how much about aims?

On Dec 13, 2026 he returned his 900 coded sentences (validation_sample_v3_coding.csv) with one new column, strict_tone.
His tone column is unchanged. strict_tone is the same, except that a positive sentence about an aim, an aspiration, a
goal or anything that will happen in the future becomes neutral; positive in the strict sense is a success or current
favorable progress. 39 of his 92 positive sentences flip; nothing else changes. As agreed (Advik's email, Dec 12), tone
stays as he first coded it, and the difference between the two is its own measure: upbeat AI talk about things
happening now versus goals and plans. Nobody coded anything new for this.

1. Human only (no model). His S&P 493 sentences (888; the 12 Mag 7 ones are a separate stratum and left out), each
   weighted by its sampling cell (validation_sample_v2_key.csv: weight = cell population / cell sample), so the shares
   describe all S&P 493 AI talk, not the sample. Before vs after ChatGPT (and after, split early / late), tech vs
   non-tech (GICS Information Technology, as in tone_time.py). For each group:
     positive          share of AI sentences positive as he first coded them
     strict_positive   share positive in the strict sense (a success or current progress)
     aspirational      share positive about an aim or the future (positive minus strict_positive)
     aspirational_of_positive   aspirational / positive: of the upbeat AI talk, the share that is about aims
   95% intervals from resampling his coded sentences within each sampling cell (2,000 draws).
2. The v2 model against his flips, once v2 is trained: for his positive AI sentences, does the model's P(future) (time
   head, trained from rules only) or P(planned or hypothetical) (actuality head, trained on the tone sample, never on
   his sentences) separate the aspirational ones from the rest? AUC, from the held-out (cross-fitted) predictions
   finetune.py writes for every coded sentence (oof_predictions.csv: no sentence is scored by a model that trained on
   it, and stage 1 leaves all coded sentences out). This is the first human test of the time head.

Usage:  python3 sp493/model/strict_tone.py sp493/validation/labels/jason_v3/validation_sample_v3_coding.csv
                [--oof <v2 oof_predictions.csv>]
Reads   the coded sheet (transcript text: local only, gitignored; only its codes are used), validation_sample_v2_key.csv,
        sp493/universe.csv; with --oof, the v2 held-out predictions (out/v2/human_labels/oof_predictions.csv)
Writes  results_v2/strict_tone.csv and strict_tone.md: counts and shares only, no text.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VAL = ROOT / "sp493" / "validation"
OUT_DIR = HERE / "results_v2"
DRAWS, SEED = 2000, 20261213


def load(sheet):
    codes = {r["sample_id"]: r for r in csv.DictReader(open(sheet, encoding="utf-8-sig"))}
    key = list(csv.DictReader(open(VAL / "validation_sample_v2_key.csv", encoding="utf-8")))
    tech = {r["ticker"] for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))
            if r["gics_sector"] == "Information Technology"}
    if "strict_tone" not in next(iter(codes.values())):
        sys.exit(f"{sheet} has no strict_tone column")
    rows = []
    for k in key:
        if k["group"] != "sp493":
            continue
        c = codes.get(k["sample_id"])
        if c is None:
            sys.exit(f"{k['sample_id']} is in the sample key but not in {sheet}")
        tone, strict = c["tone"].strip().lower(), c["strict_tone"].strip().lower()
        ai = c["about_AI"].strip() == "1"
        if ai and (tone not in ("positive", "neutral", "negative") or strict not in ("positive", "neutral", "negative")):
            sys.exit(f"{k['sample_id']}: about AI but tone {tone!r} / strict_tone {strict!r}")
        if ai and tone != strict and not (tone == "positive" and strict == "neutral"):
            sys.exit(f"{k['sample_id']}: tone {tone} -> strict {strict}; only positive -> neutral is expected")
        rows.append({"sample_id": k["sample_id"], "ai": ai, "pos": ai and tone == "positive",
                     "strict": ai and strict == "positive", "period": k["period"], "post": k["period2"] == "post",
                     "tech": k["ticker"] in tech, "weight": float(k["weight"]),
                     "cell": "|".join(k[c] for c in ("group", "period", "source_tier", "filter_tier"))})
    return rows


def shares(ai, pos, strict, w):
    a = (w * ai).sum()
    p, s = (w * pos).sum(), (w * strict).sum()
    return {"positive": p / a, "strict_positive": s / a, "aspirational": (p - s) / a,
            "aspirational_of_positive": (p - s) / p if p else np.nan}


def human(rows):
    arr = {k: np.array([r[k] for r in rows]) for k in ("ai", "pos", "strict", "post", "tech", "weight", "period")}
    cells = np.array([r["cell"] for r in rows])
    groups = [("all", "all", np.ones(len(rows), bool))]
    for per, m in (("before ChatGPT", ~arr["post"]), ("after ChatGPT", arr["post"]),
                   ("after, early (to 2024Q3)", arr["period"] == "post_early"),
                   ("after, late (2024Q4 on)", arr["period"] == "post_late")):
        groups.append((per, "all", m))
        groups += [(per, "tech", m & arr["tech"]), (per, "non-tech", m & ~arr["tech"])]
    rng = np.random.default_rng(SEED)
    index = [np.flatnonzero(cells == c) for c in np.unique(cells)]
    boots = []
    for _ in range(DRAWS):                                  # one resample of every cell, shared by all groups
        boots.append(np.concatenate([rng.choice(ix, len(ix)) for ix in index]))
    out = []
    for period, firms, m in groups:
        sel = np.flatnonzero(m)
        est = shares(arr["ai"][sel], arr["pos"][sel], arr["strict"][sel], arr["weight"][sel])
        draws = {k: [] for k in est}
        mask = np.zeros(len(rows), bool)
        mask[sel] = True
        for b in boots:
            bb = b[mask[b]]
            if (arr["ai"][bb]).sum() == 0:
                continue
            for k, v in shares(arr["ai"][bb], arr["pos"][bb], arr["strict"][bb], arr["weight"][bb]).items():
                draws[k].append(v)
        n_ai, n_pos = int(arr["ai"][sel].sum()), int(arr["pos"][sel].sum())
        for k, v in est.items():
            lo, hi = np.nanpercentile(draws[k], [2.5, 97.5]) if draws[k] else (np.nan, np.nan)
            out.append({"view": "human", "period": period, "firms": firms, "measure": k, "value": round(float(v), 5),
                        "ci_lo": round(float(lo), 5), "ci_hi": round(float(hi), 5), "n_ai": n_ai, "n_positive": n_pos,
                        "n_aspirational": int((arr["pos"][sel] & ~arr["strict"][sel]).sum())})
    return out


def auc(score, label):
    """P(score of a random positive case > score of a random negative case), ties count half."""
    score, label = np.asarray(score, float), np.asarray(label, bool)
    pos, neg = score[label], score[~label]
    if not len(pos) or not len(neg):
        return np.nan
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum())
                 / (len(pos) * len(neg)))


def model(rows, oof_path):
    """Held-out (cross-fitted) v2 predictions for his sentences: oof_predictions.csv, matched by item = sample_id."""
    oof = {r["item"]: r for r in csv.DictReader(open(oof_path, encoding="utf-8")) if r["task"] == "1"}
    need = ["p_time_future", "p_actuality_planned", "p_actuality_hypothetical"]
    if not oof or any(k not in next(iter(oof.values())) for k in need):
        sys.exit(f"{oof_path}: not the v2 model's oof_predictions.csv (needs {need})")
    pos = [r for r in rows if r["pos"] and r["sample_id"] in oof]
    if len(pos) < sum(r["pos"] for r in rows):
        print(f"note: {sum(r['pos'] for r in rows) - len(pos)} positive sentences have no prediction and are left out")
    g = lambda k: np.array([float(oof[r["sample_id"]][k]) for r in pos])  # noqa: E731
    flip = np.array([not r["strict"] for r in pos])
    tests = {"P(future), time head": g("p_time_future"),
             "P(planned or hypothetical), actuality head": g("p_actuality_planned") + g("p_actuality_hypothetical")}
    out = []
    rng = np.random.default_rng(SEED)
    draws = [rng.integers(0, len(pos), len(pos)) for _ in range(DRAWS)]   # resample his positive sentences
    for name, s in tests.items():
        lo, hi = np.nanpercentile([auc(s[d], flip[d]) for d in draws], [2.5, 97.5])
        out.append({"view": "model vs strict flips", "period": "all", "firms": "all", "measure": f"AUC: {name}",
                    "value": round(auc(s, flip), 4), "ci_lo": round(float(lo), 4), "ci_hi": round(float(hi), 4),
                    "n_ai": "", "n_positive": len(pos), "n_aspirational": int(flip.sum())})
        for cut in (0.5,):
            hit = s >= cut
            out.append({"view": "model vs strict flips", "period": "all", "firms": "all",
                        "measure": f"agreement at {cut}: {name}", "value": round(float((hit == flip).mean()), 4),
                        "ci_lo": "", "ci_hi": "", "n_ai": "", "n_positive": len(pos), "n_aspirational": int(flip.sum())})
    return out


def report(out):
    OUT_DIR.mkdir(exist_ok=True)
    cols = ["view", "period", "firms", "measure", "value", "ci_lo", "ci_hi", "n_ai", "n_positive", "n_aspirational"]
    with open(OUT_DIR / "strict_tone.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    pct = lambda r: f"{100 * r['value']:.0f}% ({100 * r['ci_lo']:.0f} to {100 * r['ci_hi']:.0f})"
    md = ["# Strict tone: upbeat AI talk about results vs. aims (Prof. Schloetzer's codes)", "",
          "Human codes only, weighted to all S&P 493 AI talk; 95% intervals in brackets. *aspirational* = positive about "
          "an aim, goal or the future (his strict rule turns these neutral). Small samples: read the intervals.", "",
          "| Period | Firms | AI sentences coded | Positive | Strict positive | Aspirational | Aspirational, of the positive |",
          "|---|---|---|---|---|---|---|"]
    human_rows = [r for r in out if r["view"] == "human"]
    for period in dict.fromkeys(r["period"] for r in human_rows):
        for firms in ("all", "tech", "non-tech"):
            g = {r["measure"]: r for r in human_rows if r["period"] == period and r["firms"] == firms}
            if not g:
                continue
            md.append(f"| {period} | {firms} | {g['positive']['n_ai']} | {pct(g['positive'])} | "
                      f"{pct(g['strict_positive'])} | {pct(g['aspirational'])} | {pct(g['aspirational_of_positive'])} |")
    mod = [r for r in out if r["view"] != "human"]
    if mod:
        md += ["", "## The v2 model against his flips (his positive AI sentences)", "",
               "AUC 0.5 = no better than a coin, 1 = perfect. The time head never saw a human time code, and the "
               "actuality head never saw his sentences, so this is an out-of-sample test.", ""]
        md += [f"- {r['measure']}: {r['value']}" + (f" (95% {r['ci_lo']} to {r['ci_hi']})" if r["ci_lo"] != "" else "")
               + f"; n = {r['n_positive']}, {r['n_aspirational']} aspirational" for r in mod]
    (OUT_DIR / "strict_tone.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", help="validation_sample_v3_coding.csv (Prof. Schloetzer's coded sheet with strict_tone)")
    ap.add_argument("--oof", help="the v2 model's oof_predictions.csv, for part 2")
    a = ap.parse_args()
    rows = load(a.sheet)
    out = human(rows)
    if a.oof:
        out += model(rows, a.oof)
    report(out)


if __name__ == "__main__":
    main()
