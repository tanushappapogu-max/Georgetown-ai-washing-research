"""Validation sample v2: the 900-unit stratified draw, redrawn on the current corpus with the Mag 7 added.

Why a v2: sample_key.csv was drawn on 2026-11-09 from 10,470 S&P 493 calls. The 2026-11-10/11 changes to
run_measure.py (page-furniture removal, 21 recovered transcripts) renumbered the units of many calls, so 71 of the
900 source_unit_ids in that key no longer point at the sampled sentence. Nothing had been coded, so the sample is
redrawn with the same design rather than patched.

Reads   sp493/analysis_full/sentences.csv.gz        every S&P 493 unit with its verdict (run_measure.py; LOCAL ONLY)
        sp493/analysis_full/call_measures.csv       call dates for the key
        earnings_calls_canonical_extended/earnings_call_call_units.csv   the 133 Mag 7 calls and their raw files;
                                                    each is run through filter_earnings_calls.process_file, unchanged
Writes  sp493/validation/validation_sample_v2_coding.csv   what coders see (LOCAL ONLY, git-ignored: transcript text)
        sp493/validation/validation_sample_v2_key.csv      hidden strata, matched terms, weights (committed, no text)
        sp493/figures_nov21/data/validation_v2_cells.csv   population and achieved sample per cell (committed)

Design (same as build_sample.py, whose allocation and ordering functions are imported):
  - 900 units; cells = period (pre/post) x source tier (official / machine / fool / secondary) x filter tier
    (core / weak / borderline / none) = 32 cells; tier targets 180 core / 270 weak / 135 borderline / 315 none,
    spread evenly over a tier's cells and capped at what a cell can supply;
  - at most 3 units per firm per cell; units under 6 words are left out of the "none" tier;
  - deterministic: a unit's order is SHA-256(seed:unit_id), seed 20261107.
Period: S&P 493 by call date (post = on or after 2022-11-30, run_measure.post_chatgpt); Mag 7 by calendar quarter
(post = 2022 Q4 onward). Mag 7 source tier: official IR transcripts -> official, Motley Fool -> fool, YouTube
captions and Whisper transcripts of official audio -> machine.
Coders see an opaque id, the sentence and one unit either side. No firm, date, source, tier or matched terms.

Usage:  python sp493/validation/build_sample_v2.py [--sentences PATH] [--total 900] [--seed 20261107]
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
MAG7_SOURCE = {"official_ir_transcript_pdf": "official", "official_ir_transcript_docx": "official",
               "official_ir_transcript_html": "official", "official_ir_pdf_factset_callstreet": "official",
               "unknown": "official",                     # one archived copy of Alphabet's own transcript PDF
               "third_party_transcript_motley_fool": "fool", "youtube_auto_captions": "machine",
               "machine_transcript_whisper_of_official_ir_audio": "machine"}
csv.field_size_limit(10 ** 8)


def sp493_units(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for u in csv.DictReader(f):
            u["period"] = "post" if u["post_chatgpt"] == "1" else "pre"
            u["group"] = "sp493"
            yield u


def mag7_units():
    """Every unit of the 133 Mag 7 calls, classified by the frozen filter exactly as summarize.mag7() runs it."""
    import filter_earnings_calls as fec
    import run_measure as rm
    rm.check_filter_hash()
    for r in csv.DictReader(open(ROOT / "earnings_calls_canonical_extended" / "earnings_call_call_units.csv",
                                 encoding="utf-8")):
        p = ROOT / r["source_file"]
        if not p.exists():
            p = ROOT / "earnings_calls_pre2022_extra" / r["company"] / Path(r["source_file"]).name
        _, _, rows = fec.process_file(p, r["company"])
        tick = r["ticker"].split("/")[0].strip()
        post = (int(r["calendar_year"]), int(r["calendar_quarter"])) >= (2022, 4)
        for i, x in enumerate(rows):
            yield {"unit_id": f"{tick}_{r['calendar_year']}Q{r['calendar_quarter']}_{i}", "ticker": tick,
                   "calendar_year": r["calendar_year"], "calendar_quarter": r["calendar_quarter"],
                   "period": "post" if post else "pre", "source_tier": MAG7_SOURCE[r["source_type"]],
                   "kind": x["kind"], "uncertain": str(int("uncertain" in x["flags"])), "terms": ";".join(x["terms"]),
                   "words": len(rm.WORD.findall(x["text"])), "text": x["text"], "group": "mag7",
                   "call_date": r["call_date"]}


def draw(units_factory, total, seed):
    """build_sample.main's selection, on any stream of units. Returns picked [(cell, unit dict)] in coder order,
    plus population, short-unit and call counts."""
    pop, short = collections.Counter(), collections.Counter()
    firms_in = collections.defaultdict(collections.Counter)
    heaps = collections.defaultdict(list)
    calls = collections.defaultdict(set)
    for u in units_factory():
        tier = bs.filter_tier(u)
        cell = (u["period"], u["source_tier"], tier)
        calls[u["group"]].add(u["unit_id"].rsplit("_", 1)[0])
        if tier == "none" and int(u["words"]) < bs.MIN_WORDS:
            short[cell] += 1
            continue
        pop[cell] += 1
        firms_in[cell][u["ticker"]] += 1
        k = int(bs.order_key(seed, u["unit_id"])[:15], 16)
        item = (k, u["unit_id"], {x: u.get(x, "") for x in ("unit_id", "ticker", "calendar_year", "calendar_quarter",
                                                              "terms", "group", "call_date")})
        h = heaps[cell]
        if len(h) < 4000:
            heapq.heappush(h, (-k, u["unit_id"], item))
        elif -h[0][0] > k:
            heapq.heapreplace(h, (-k, u["unit_id"], item))
    capacity = {c: sum(min(n, bs.CELL_FIRM_CAP) for n in fc.values()) for c, fc in firms_in.items()}
    alloc = bs.allocate(total, capacity)
    picked = []
    for cell, n in alloc.items():
        firms, got = collections.Counter(), 0
        for _, _, item in sorted(heaps[cell], key=lambda h: (-h[0], h[1])):
            if got >= n:
                break
            if firms[item[2]["ticker"]] >= bs.CELL_FIRM_CAP:
                continue
            firms[item[2]["ticker"]] += 1
            got += 1
            picked.append((cell, item[2]))
    random.Random(seed).shuffle(picked)
    return picked, pop, short, calls


def build(args):
    sent = Path(args.sentences)
    if not sent.exists():
        sys.exit(f"{sent} not found. Run sp493/analysis_full/run_measure.py first (it writes this local-only file).")

    def units():
        yield from sp493_units(sent)
        yield from mag7_units()

    picked, pop, short, calls = draw(units, args.total, args.seed)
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
            w.writerow([code[it["unit_id"]], text.get(prev, ""), text[it["unit_id"]], text.get(nxt, ""), "", "", "", ""])
    with open(HERE / "validation_sample_v2_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "unit_id", "source_unit_id", "group", "ticker", "call", "call_date", "calendar_year",
                    "calendar_quarter", "period", "source_tier", "filter_tier", "matched_terms", "cell_population",
                    "cell_sample", "weight", "seed"])
        for cell, it in picked:
            call = it["unit_id"].rsplit("_", 1)[0]
            sid = code[it["unit_id"]]
            w.writerow([sid, sid, it["unit_id"], it["group"], it["ticker"], call, it["call_date"] or dates.get(call, ""),
                        it["calendar_year"], it["calendar_quarter"], cell[0], cell[1], cell[2], it["terms"], pop[cell],
                        counts[cell], round(pop[cell] / counts[cell], 3), args.seed])
    CELLS_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(CELLS_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period", "source_tier", "filter_tier", "population_units", "sampled",
                    "short_units_excluded_from_none"])
        for p in bs.PERIODS:
            for s in bs.SOURCES:
                for t in bs.TIERS:
                    w.writerow([p, s, t, pop[(p, s, t)], counts[(p, s, t)], short[(p, s, t)]])
    firms = {it["ticker"] for _, it in picked}
    m7 = sum(1 for _, it in picked if it["group"] == "mag7")
    print(f"sampled {len(picked)} units from {sum(pop.values()):,} (seed {args.seed}); "
          f"{len(calls['sp493']):,} S&P 493 calls + {len(calls['mag7'])} Mag 7 calls in the frame")
    print(f"firms in sample: {len(firms)}; Mag 7 units: {m7}; by period: "
          f"{dict(collections.Counter(c[0] for c, _ in picked))}")
    for t in bs.TIERS:
        print(f"  {t:10s} {sum(n for c, n in counts.items() if c[2] == t):4d}",
              {f"{p}/{s}": counts[(p, s, t)] for p in bs.PERIODS for s in bs.SOURCES})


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
    ap.add_argument("--total", type=int, default=900)
    ap.add_argument("--seed", type=int, default=20261107)
    ap.add_argument("--collect", nargs=2, metavar=("CODER1", "CODER2"))
    args = ap.parse_args()
    collect(args.collect) if args.collect else build(args)


if __name__ == "__main__":
    main()
