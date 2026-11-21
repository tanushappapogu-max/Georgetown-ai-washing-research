"""Validation sample v2: a 900-unit stratified draw on the current corpus, with the Mag 7 added.

Why a v2: sample_key.csv was drawn on 2026-11-09 from 10,470 S&P 493 calls. The 2026-11-10/11 changes to
run_measure.py (page-furniture removal, 21 recovered transcripts) renumbered the units of many calls, so 71 of the
900 source_unit_ids in that key no longer point at the sampled sentence. Nothing had been coded, so the sample is
redrawn rather than patched.

Reads   sp493/analysis_full/sentences.csv.gz        every S&P 493 unit with its verdict (run_measure.py; LOCAL ONLY)
        sp493/analysis_full/call_measures.csv       call dates for the key
        earnings_calls_canonical_extended/earnings_call_call_units.csv   the Mag 7 calls and their raw files;
                                                    each is run through filter_earnings_calls.process_file, unchanged
Writes  sp493/validation/validation_sample_v2_coding.csv   what coders see (LOCAL ONLY, git-ignored: transcript text)
        sp493/validation/validation_sample_v2_key.csv      hidden strata, matched terms, weights (committed, no text)
        sp493/figures_nov21/data/validation_v2_cells.csv   frame, exclusions and achieved sample per cell (committed)

Design (decided 2026-11-21 after reviewing the first v2 draw against the Nov 18 meeting)
  - 900 units; tier targets 180 core / 270 weak / 135 borderline / 315 none (build_sample.filter_tier).
  - Three periods, a third of every tier each, so the sample is one third before ChatGPT and one third from the
    second-wave quarters: pre (S&P 493: call before 2022-11-30; Mag 7: before 2022 Q4), post_early (to 2024 Q3)
    and post_late (2024 Q4 - 2026 Q2). The key also carries period2 = pre / post.
  - Mag 7: its own stratum (source_tier "mag7"), 1 unit per period x tier = 12 units, about its share of calls.
    Only the 106 sentence-comparable calls are in the frame (Amazon's Whisper units and caption segments are not
    sentences), as in the paper's Mag 7 rows.
  - S&P 493 machine transcripts (45 calls, a dozen firms): 2 units per period x tier, so they stay represented
    without one firm filling the sheet. The rest of each period x tier budget is spread evenly over official /
    fool / secondary, capped at what a cell can supply; any shortfall moves to the other cells of the tier.
  - At most 1 unit per firm per cell and 5 per firm in the whole sample (cells with the fewest firms choose
    first; the 5-cap is relaxed only if a cell could not otherwise be filled). The whole-sample cap makes the
    within-cell draw slightly non-uniform, so the weights are approximate for the few firms that hit it.
    Units under 6 words are left out of the "none" tier.
  - Left out of the frame, and counted per cell in validation_v2_cells.csv: units with a broken character
    (U+FFFD); vendor or legal boilerplate (transcript-vendor disclaimers, safe-harbor language) in any tier; and,
    in the "none" tier, call logistics (greetings, thanks, operator lines). A sentence whose text is already in
    the sample is skipped.
  - Deterministic: a unit's order is SHA-256(seed:unit_id), seed 20261107.
  - Display only: a leading "hh:mm:ss" time code from the transcript page is removed from the text coders see.
Cell = period x source_tier x filter_tier (score.py reads exactly these three key columns); weight =
cell_population / cell_sample, where the population is the frame after the exclusions above.
Coders see an opaque id, the sentence and one unit either side. No firm, date, source, tier or matched terms.

Usage:  python sp493/validation/build_sample_v2.py [--sentences PATH] [--seed 20261107]
        python sp493/validation/build_sample_v2.py --collect CODER1.csv CODER2.csv
            turns two returned coding sheets into sample_labels_v2_C1.csv / _C2.csv (git-ignored), the layout
            score.py reads:  python sp493/validation/score.py sp493/validation/sample_labels_v2_C1.csv \
                             sp493/validation/sample_labels_v2_C2.csv --key sp493/validation/validation_sample_v2_key.csv
"""
import argparse
import collections
import csv
import gzip
import heapq
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "sp493" / "analysis_full"))
import build_sample as bs  # noqa: E402

SENT = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"
CELLS_OUT = ROOT / "sp493" / "figures_nov21" / "data" / "validation_v2_cells.csv"
CODING_COLS = ["sample_id", "preceding_sentence", "sentence", "following_sentence", "about_AI", "tone", "coder", "notes"]
PERIODS3 = ["pre", "post_early", "post_late"]
SP_SOURCES = ["official", "fool", "secondary"]
ALL_SOURCES = ["official", "machine", "fool", "secondary", "mag7"]
TIER_BUDGET = {"core": 180, "weak": 270, "borderline": 135, "none": 315}
MAG7_PER_CELL, MACHINE_PER_CELL = 1, 2
FIRM_TOTAL_CAP = 5
LATE_FROM = (2024, 4)
REASONS = ["short", "call_logistics", "boilerplate", "broken_character"]
# disclaimer wording only: bare vendor names would also drop S&P Global's and FactSet's own earnings calls
BOILER = re.compile(r"reverse engineered|all rights reserved|©|copyright\s*(?:\(c\)|\d{4})|CallStreet|"
                    r"consent of (?:Refinitiv|LSEG|S&P)|No content \(including|"
                    r"forward-looking statement|safe harbor|actual results (?:may|could|might) differ", re.I)
FILLER = re.compile(r"\b(?:thank you|thanks|good (?:morning|afternoon|evening)|next question|please go ahead|"
                    r"line is (?:now )?open|operator instructions|question-and-answer session|conference call|"
                    r"turn the call|welcome to|you're welcome|appreciate (?:it|that|the))\b", re.I)
TIMECODE = re.compile(r"^\s*\d{1,2}:\d\d(?::\d\d)?\s+")
csv.field_size_limit(10 ** 8)


def period3(post, year, quarter):
    if not post:
        return "pre"
    return "post_late" if (int(year), int(quarter)) >= LATE_FROM else "post_early"


def excluded(u, tier):
    """Why a unit is left out of the frame, or None."""
    t = u["text"]
    if "�" in t:
        return "broken_character"
    if BOILER.search(t):
        return "boilerplate"
    if tier == "none":
        if int(u["words"]) < bs.MIN_WORDS:
            return "short"
        if int(u["words"]) <= 25 and FILLER.search(t):
            return "call_logistics"
    return None


def sp493_units(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for u in csv.DictReader(f):
            u["period"] = period3(u["post_chatgpt"] == "1", u["calendar_year"], u["calendar_quarter"])
            u["group"] = "sp493"
            yield u


def mag7_units():
    """Every unit of the sentence-comparable Mag 7 calls, classified by the frozen filter as summarize.mag7() does."""
    import filter_earnings_calls as fec
    import run_measure as rm
    rm.check_filter_hash()
    for r in csv.DictReader(open(ROOT / "earnings_calls_canonical_extended" / "earnings_call_call_units.csv",
                                 encoding="utf-8")):
        if r["units_comparable_to_sentences"] != "1":
            continue
        p = ROOT / r["source_file"]
        if not p.exists():
            p = ROOT / "earnings_calls_pre2022_extra" / r["company"] / Path(r["source_file"]).name
        _, _, rows = fec.process_file(p, r["company"])
        tick = r["ticker"].split("/")[0].strip()
        post = (int(r["calendar_year"]), int(r["calendar_quarter"])) >= (2022, 4)
        for i, x in enumerate(rows):
            yield {"unit_id": f"{tick}_{r['calendar_year']}Q{r['calendar_quarter']}_{i}", "ticker": tick,
                   "calendar_year": r["calendar_year"], "calendar_quarter": r["calendar_quarter"],
                   "period": period3(post, r["calendar_year"], r["calendar_quarter"]), "source_tier": "mag7",
                   "kind": x["kind"], "uncertain": str(int("uncertain" in x["flags"])), "terms": ";".join(x["terms"]),
                   "words": len(rm.WORD.findall(x["text"])), "text": x["text"], "group": "mag7",
                   "call_date": r["call_date"]}


def fill(want, scope, budget, capacity):
    """Spread `budget` evenly over the cells in `scope`, never above capacity. Returns what could not be placed."""
    while budget > 0:
        open_cells = [c for c in scope if want[c] < capacity.get(c, 0)]
        if not open_cells:
            break
        share = max(1, budget // len(open_cells))
        for c in open_cells:
            add = min(share, capacity.get(c, 0) - want[c], budget)
            want[c] += add
            budget -= add
            if budget == 0:
                break
    return budget


def allocate(capacity):
    """Units to take from each cell (period, source, tier). See the module docstring."""
    alloc = {}
    for tier, budget in TIER_BUDGET.items():
        want = {}
        for p in PERIODS3:
            want[(p, "mag7", tier)] = min(MAG7_PER_CELL, capacity.get((p, "mag7", tier), 0))
            want[(p, "machine", tier)] = min(MACHINE_PER_CELL, capacity.get((p, "machine", tier), 0))
        main = [(p, s, tier) for p in PERIODS3 for s in SP_SOURCES]
        want.update({c: 0 for c in main})
        left = budget - sum(want.values())
        spare = 0
        for i, p in enumerate(PERIODS3):
            spare += fill(want, [c for c in main if c[0] == p], left // 3 + (i < left % 3), capacity)
        fill(want, main, spare, capacity)
        alloc.update(want)
    return alloc


def draw(units_factory, seed):
    """Returns picked [(cell, unit dict)] in coder order, plus population, exclusion and call counts."""
    pop, dropped = collections.Counter(), collections.Counter()
    firms_in = collections.defaultdict(set)
    heaps = collections.defaultdict(list)
    calls = collections.defaultdict(set)
    for u in units_factory():
        tier = bs.filter_tier(u)
        cell = (u["period"], u["source_tier"], tier)
        calls[u["group"]].add(u["unit_id"].rsplit("_", 1)[0])
        why = excluded(u, tier)
        if why:
            dropped[(cell, why)] += 1
            continue
        pop[cell] += 1
        firms_in[cell].add(u["ticker"])
        k = int(bs.order_key(seed, u["unit_id"])[:15], 16)
        item = (k, u["unit_id"], {x: u.get(x, "") for x in ("unit_id", "ticker", "calendar_year", "calendar_quarter",
                                                              "terms", "group", "call_date")},
                " ".join(u["text"].lower().split()))
        h = heaps[cell]
        if len(h) < 4000:
            heapq.heappush(h, (-k, u["unit_id"], item))
        elif -h[0][0] > k:
            heapq.heapreplace(h, (-k, u["unit_id"], item))
    # capacity under the one-per-firm rule: distinct firms among a cell's candidates
    capacity = {c: len({h[2][2]["ticker"] for h in heaps[c]}) for c in heaps}
    alloc = allocate(capacity)
    total = sum(TIER_BUDGET.values())
    assert sum(alloc.values()) == total, (sum(alloc.values()), total)
    picked, seen_text, per_firm = [], set(), collections.Counter()
    for cell in sorted(alloc, key=lambda c: (capacity.get(c, 0), c)):       # cells with the fewest firms choose first
        firms, got = set(), 0
        for cap in (FIRM_TOTAL_CAP, None):                # second pass only if the cap leaves the cell short
            for _, _, item in sorted(heaps[cell], key=lambda h: (-h[0], h[1])):
                if got >= alloc[cell]:
                    break
                tick = item[2]["ticker"]
                if tick in firms or item[3] in seen_text or (cap and per_firm[tick] >= cap):
                    continue
                firms.add(tick)
                seen_text.add(item[3])
                per_firm[tick] += 1
                got += 1
                picked.append((cell, item[2]))
        assert got == alloc[cell], (cell, got, alloc[cell])
    random.Random(seed).shuffle(picked)
    return picked, pop, dropped, calls


def build(args):
    sent = Path(args.sentences)
    if not sent.exists():
        sys.exit(f"{sent} not found. Run sp493/analysis_full/run_measure.py first (it writes this local-only file).")

    def units():
        yield from sp493_units(sent)
        yield from mag7_units()

    picked, pop, dropped, calls = draw(units, args.seed)
    need = {}
    for _, it in picked:
        base, i = it["unit_id"].rsplit("_", 1)
        need[it["unit_id"]] = (f"{base}_{int(i) - 1}", f"{base}_{int(i) + 1}")
    want = set(need) | {x for pair in need.values() for x in pair}
    text = {u["unit_id"]: u["text"] for u in units() if u["unit_id"] in want}
    dates = {f"{r['ticker']}_{r['calendar_year']}Q{r['calendar_quarter']}": r["call_date"]
             for r in csv.DictReader(open(ROOT / "sp493" / "analysis_full" / "call_measures.csv", encoding="utf-8"))}
    counts = collections.Counter(c for c, _ in picked)
    code = {it["unit_id"]: f"S{i:04d}" for i, (_, it) in enumerate(picked, 1)}
    # utf-8-sig so Excel shows curly quotes and dashes correctly when a coder opens the file directly
    with open(HERE / "validation_sample_v2_coding.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(CODING_COLS)
        for _, it in picked:
            prev, nxt = need[it["unit_id"]]
            w.writerow([code[it["unit_id"]]] + [TIMECODE.sub("", text.get(x, "")) for x in (prev, it["unit_id"], nxt)]
                       + ["", "", "", ""])
    with open(HERE / "validation_sample_v2_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "unit_id", "source_unit_id", "group", "ticker", "call", "call_date", "calendar_year",
                    "calendar_quarter", "period", "period2", "source_tier", "filter_tier", "matched_terms",
                    "cell_population", "cell_sample", "weight", "seed"])
        for cell, it in picked:
            call = it["unit_id"].rsplit("_", 1)[0]
            sid = code[it["unit_id"]]
            w.writerow([sid, sid, it["unit_id"], it["group"], it["ticker"], call, it["call_date"] or dates.get(call, ""),
                        it["calendar_year"], it["calendar_quarter"], cell[0], cell[0].split("_")[0], cell[1], cell[2],
                        it["terms"], pop[cell], counts[cell], round(pop[cell] / counts[cell], 3), args.seed])
    CELLS_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(CELLS_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period", "source_tier", "filter_tier", "population_units", "sampled"]
                   + [f"excluded_{r}" for r in REASONS])
        for p in PERIODS3:
            for src in ALL_SOURCES:
                for t in bs.TIERS:
                    c = (p, src, t)
                    if pop[c] or any(dropped[(c, r)] for r in REASONS):
                        w.writerow([p, src, t, pop[c], counts[c]] + [dropped[(c, r)] for r in REASONS])
    firms = collections.Counter(it["ticker"] for _, it in picked)
    print(f"sampled {len(picked)} units from {sum(pop.values()):,} (seed {args.seed}); "
          f"{len(calls['sp493']):,} S&P 493 calls + {len(calls['mag7'])} Mag 7 calls in the frame")
    print(f"firms in sample: {len(firms)}; most units from one firm: {firms.most_common(5)}")
    print("by period:", dict(collections.Counter(c[0] for c, _ in picked)),
          "| by source:", dict(collections.Counter(c[1] for c, _ in picked)))
    for t in bs.TIERS:
        print(f"  {t:10s} {sum(n for c, n in counts.items() if c[2] == t):4d}",
              {p: sum(n for c, n in counts.items() if c[2] == t and c[0] == p) for p in PERIODS3})
    print("excluded from the frame:", {r: sum(n for (c, rr), n in dropped.items() if rr == r) for r in REASONS})
    print("boilerplate units the filter flags as AI (core or weak):",
          sum(n for (c, r), n in dropped.items() if r == "boilerplate" and c[2] in ("core", "weak")))


def collect(paths):
    """Two returned coding sheets -> the coder1_/coder2_ layout score.py and the classifier read."""
    for n, p in enumerate(paths, 1):
        out = HERE / f"sample_labels_v2_C{n}.csv"
        with open(p, encoding="utf-8-sig", newline="") as f, open(out, "w", newline="", encoding="utf-8") as g:
            w = csv.writer(g)
            w.writerow(["unit_id", "previous_unit", "text", "next_unit", f"coder{n}_about_ai", f"coder{n}_tone",
                        f"coder{n}_notes"])
            for r in csv.DictReader(f):
                w.writerow([r["sample_id"], r["preceding_sentence"], r["sentence"], r["following_sentence"],
                            r["about_AI"], r["tone"], r["notes"]])
        print("wrote", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sentences", default=str(SENT))
    ap.add_argument("--seed", type=int, default=20261107)
    ap.add_argument("--collect", nargs=2, metavar=("CODER1", "CODER2"))
    args = ap.parse_args()
    collect(args.collect) if args.collect else build(args)


if __name__ == "__main__":
    main()
