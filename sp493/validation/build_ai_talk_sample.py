"""Coding task 2 ("AI talk"): how companies talk about AI, for the classifier's tone, specificity and actuality
heads. Companion to build_sample.py (task 1: is this sentence about AI?). Guide: AI_TALK_CODING_GUIDE.md.

Reads   sp493/analysis_full/sentences.csv.gz, sp493/universe.csv, sp493/validation/sample_key.csv (task 1, excluded)
Writes  sp493/validation/
          ai_talk_sheet_A.csv, ai_talk_sheet_B.csv   what each coder sees. LOCAL ONLY (git-excluded): transcript text
          ai_talk_key.csv                            hidden strata, coder assignment and weights per item (committed)
          ai_talk_strata.csv                         population and sample of every cell (committed)

Population: sentences with a core AI term (filter tier "core"), MIN_WORDS-MAX_WORDS words, not from machine
transcripts, not in the task-1 sample, and whose text occurs only once among core sentences (repeated text is
boilerplate such as safe-harbor paragraphs).
Cells: period (pre-ChatGPT / 2023 = calls after the launch through calendar 2023 / 2024-26) x group (GICS
Information Technology = tech, everyone else = non-tech) x section (prepared remarks / Q&A) = 12 cells. The total is
spread evenly over the cells, so the small pre-ChatGPT and non-tech cells get enough items to compare, with at most
CELL_FIRM_CAP items from one firm in a cell. Weights (population / sample) scale results back to all core sentences.
Selection is deterministic: each unit's order is a SHA-256 of seed + unit id, as in build_sample.py.

Double coding: in each cell, SHARED_PER_8 of every 8 items go to both coders and the rest alternate between A and B.
With 400 items over 12 cells that is 160 shared, and each coder gets 280. Each sheet is shuffled on its own and items carry opaque
ids (T001, ...), so a coder cannot tell which items are shared, which firm or quarter they come from, or which
keyword fired.
Usage: python sp493/validation/build_ai_talk_sample.py [--total 400] [--seed 20261114]
"""
import argparse
import collections
import csv
import gzip
import hashlib
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SENT = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"
UNIVERSE = ROOT / "sp493" / "universe.csv"
OUT = ROOT / "sp493" / "validation"
PERIODS = ["pre", "2023", "2024-26"]
GROUPS = ["tech", "non-tech"]
SECTIONS = ["prepared", "qa"]
MIN_WORDS, MAX_WORDS = 6, 80
CELL_FIRM_CAP = 2
SHARED_PER_8 = 3
SHEET_COLUMNS = ["item_id", "previous_unit", "text", "next_unit", "about_ai", "tone", "specificity", "actuality",
                 "notes"]
csv.field_size_limit(10 ** 7)


def period_of(post_chatgpt, calendar_year):
    if str(post_chatgpt) != "1":
        return "pre"
    return "2023" if int(calendar_year) <= 2023 else "2024-26"


def order_key(seed, uid):
    return hashlib.sha256(f"{seed}:{uid}".encode()).hexdigest()


def allocate_even(total, capacity):
    """Spread total evenly over the cells, never above what a cell can supply; leftovers go to cells with room."""
    cells = [c for c in sorted(capacity) if capacity[c] > 0]
    want = {c: 0 for c in cells}
    left = total
    while left > 0:
        room = [c for c in cells if want[c] < capacity[c]]
        if not room:
            break
        share = max(1, left // len(room))
        for c in room:
            add = min(share, capacity[c] - want[c], left)
            want[c] += add
            left -= add
            if left == 0:
                break
    return want


def assign_coders(n):
    """Coder assignment for the n items of one cell, in order: 'both' for SHARED_PER_8 of every 8, then A/B in turn."""
    out, turn = [], 0
    for i in range(n):
        if i % 8 < SHARED_PER_8:
            out.append("both")
        else:
            out.append("A" if turn % 2 == 0 else "B")
            turn += 1
    return out


def load_population(task1_ids, sector_of):
    cols = ["unit_id", "ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "source_tier", "section",
            "kind", "uncertain", "words", "terms", "text"]
    parts = []
    for ch in pd.read_csv(SENT, usecols=cols, dtype=str, keep_default_na=False, chunksize=500_000):
        parts.append(ch[(ch.kind == "ai") & (ch.uncertain == "0")])
    core = pd.concat(parts, ignore_index=True)
    norm = core.text.str.lower().str.split().str.join(" ")
    words = core.words.astype(int)
    reasons = collections.Counter()
    drop = pd.Series(False, index=core.index)
    for name, mask in [("repeated text (boilerplate)", norm.duplicated(keep=False)),
                       (f"under {MIN_WORDS} or over {MAX_WORDS} words", ~words.between(MIN_WORDS, MAX_WORDS)),
                       ("machine transcript", core.source_tier.eq("machine")),
                       ("already in the task-1 sample", core.unit_id.isin(task1_ids)),
                       ("section not prepared/qa", ~core.section.isin(SECTIONS))]:
        reasons[name] = int((mask & ~drop).sum())
        drop |= mask
    pop = core[~drop].copy()
    pop["period"] = [period_of(p, y) for p, y in zip(pop.post_chatgpt, pop.calendar_year)]
    pop["group"] = ["tech" if sector_of.get(t) == "Information Technology" else "non-tech" for t in pop.ticker]
    return core, pop, reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--total", type=int, default=400)
    ap.add_argument("--seed", type=int, default=20261114)
    args = ap.parse_args()
    sector_of = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(UNIVERSE, encoding="utf-8"))}
    task1 = {r["source_unit_id"] for r in csv.DictReader(open(OUT / "sample_key.csv", encoding="utf-8"))}
    core, pop, reasons = load_population(task1, sector_of)
    pop["key"] = [order_key(args.seed, u) for u in pop.unit_id]
    cells = {(p, g, s): d.sort_values("key") for (p, g, s), d in pop.groupby(["period", "group", "section"])}
    capacity = {c: int(d.ticker.value_counts().clip(upper=CELL_FIRM_CAP).sum()) for c, d in cells.items()}
    alloc = allocate_even(args.total, capacity)
    picked = []                      # (cell, row, assignment)
    for c in sorted(alloc):
        firms, rows = collections.Counter(), []
        for _, r in cells[c].iterrows():
            if len(rows) >= alloc[c]:
                break
            if firms[r.ticker] >= CELL_FIRM_CAP:
                continue
            firms[r.ticker] += 1
            rows.append(r)
        picked += [(c, r, a) for r, a in zip(rows, assign_coders(len(rows)))]

    need = set()
    for _, r, _ in picked:
        base, i = r.unit_id.rsplit("_", 1)
        need |= {f"{base}_{int(i) - 1}", f"{base}_{int(i) + 1}"}
    text = {}
    with gzip.open(SENT, "rt", encoding="utf-8") as f:
        for u in csv.DictReader(f):
            if u["unit_id"] in need:
                text[u["unit_id"]] = u["text"]

    rng = random.Random(args.seed)
    order = list(range(len(picked)))
    rng.shuffle(order)
    item_id = {k: f"T{n:03d}" for n, k in enumerate(order, 1)}
    counts = collections.Counter(c for c, _, _ in picked)
    pop_n = {c: len(d) for c, d in cells.items()}

    def row_for(k):
        _, r, _ = picked[k]
        base, i = r.unit_id.rsplit("_", 1)
        return [item_id[k], text.get(f"{base}_{int(i) - 1}", ""), r.text, text.get(f"{base}_{int(i) + 1}", ""),
                "", "", "", "", ""]

    for coder, salt in (("A", 1), ("B", 2)):
        ks = [k for k, (_, _, a) in enumerate(picked) if a in ("both", coder)]
        random.Random(args.seed + salt).shuffle(ks)
        with open(OUT / f"ai_talk_sheet_{coder}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(SHEET_COLUMNS)
            w.writerows(row_for(k) for k in ks)
    with open(OUT / "ai_talk_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "source_unit_id", "ticker", "calendar_year", "calendar_quarter", "period", "group",
                    "section", "source_tier", "matched_terms", "assigned", "cell_population", "cell_sample", "weight"])
        for k in sorted(range(len(picked)), key=lambda k: item_id[k]):
            c, r, a = picked[k]
            w.writerow([item_id[k], r.unit_id, r.ticker, r.calendar_year, r.calendar_quarter, c[0], c[1], c[2],
                        r.source_tier, r.terms, a, pop_n[c], counts[c], round(pop_n[c] / counts[c], 3)])
    with open(OUT / "ai_talk_strata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period", "group", "section", "population", "firms", "sampled"])
        for p in PERIODS:
            for g in GROUPS:
                for s in SECTIONS:
                    d = cells.get((p, g, s))
                    w.writerow([p, g, s, 0 if d is None else len(d), 0 if d is None else d.ticker.nunique(),
                                counts[(p, g, s)]])

    assigned = collections.Counter(a for _, _, a in picked)
    print(f"core AI sentences: {len(core):,}; eligible after exclusions: {len(pop):,}")
    for name, n in reasons.items():
        print(f"  excluded, {name}: {n:,}")
    print(f"sampled {len(picked)} items from {len({r.ticker for _, r, _ in picked})} firms (seed {args.seed}); "
          f"shared {assigned['both']}, A only {assigned['A']}, B only {assigned['B']}; "
          f"sheet A {assigned['both'] + assigned['A']} rows, sheet B {assigned['both'] + assigned['B']} rows")
    for p in PERIODS:
        print(f"  {p:8s}", {f"{g}/{s}": counts[(p, g, s)] for g in GROUPS for s in SECTIONS})
    missing = [k for k, (_, r, _) in enumerate(picked) if not r.text.strip()]
    if missing:
        print(f"WARNING: {len(missing)} items have empty text")


if __name__ == "__main__":
    main()
