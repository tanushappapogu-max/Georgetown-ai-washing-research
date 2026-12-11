"""Rebuild the hidden key of the coding sheet the coders actually got (validation_sample_v2_coding.csv, "v2").

v2 is the 900-sentence sheet emailed on 2026-11-21. It came without a key (S0001-style ids, no unit ids, strata or
weights), and its sentences are not the ones in sample.csv. But its sentences are our corpus's sentences, so the key can be
rebuilt: find each one in sentences.csv.gz, read off its strata, and weight each stratum cell by its size.

How each sentence is found (column matched_by):
  text      the same sentence, and the neighbors that agree best with the sheet's (so a sentence that occurs in several
            calls goes to the right one). text_repeated = boilerplate that fits several calls equally well; the one
            the draw would have picked is used (lowest hash, see below).
  context   the sentence's text changed since v2 was drawn (the page-footer fix in run_measure.py), but its neighbors
            are in the corpus and the sentence between them is nearly the same.
  (none)    not in the S&P 493 corpus. These are Mag 7 calls: outside our population, so they get no weight and are left out.

How v2 was drawn (recovered 2026-12-10): build_sample.py's seed and hash rule, but 300 sentences from each of three eras:
pre (before ChatGPT), early (ChatGPT through 2024Q3) and agent (2024Q4 on). In every era: 19 core, 29 weak, 14 borderline
and 34 none from each of official, fool and secondary; 2 of each from machine; 1 of each from the Mag 7. The counts this
script prints match that exactly, which is the check that the strata are right.
Strata: era (column period) x source tier x filter tier. weight = the cell's population / its v2 sentences.
Reads   the coded (or blank) v2 sheet, LOCAL ONLY; sp493/analysis_full/sentences.csv.gz, LOCAL ONLY
Writes  sp493/validation/sample_v2_key.csv   no transcript text (same columns as sample_key.csv, plus matched_by)
Usage:  python sp493/validation/build_v2_key.py sp493/validation/labels/jason_v2_original.csv
"""
import collections
import csv
import difflib
import gzip
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_sample import MIN_WORDS, SENT, filter_tier, order_key  # noqa: E402

OUT = HERE / "sample_v2_key.csv"
FIELDS = ["unit_id", "source_unit_id", "ticker", "calendar_year", "calendar_quarter", "period", "source_tier",
          "filter_tier", "matched_by", "cell_population", "cell_sample", "weight"]
MIN_CONTEXT_WORDS, MIN_SIMILARITY = 4, 0.9
SEED, AGENT_ERA = 20261107, (2024, 4)


def norm(text):
    """Letters and digits only, lower case: spacing, curly quotes and dashes do not matter."""
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def read_sheet(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))


def calls(path):
    """[rows] of each call, in order (run_measure.py writes each call's units together)."""
    key, buf = None, []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = r["unit_id"].rsplit("_", 1)[0]
            if k != key and buf:
                yield buf
                buf = []
            key = k
            buf.append(r)
    if buf:
        yield buf


def era(u):
    if u["post_chatgpt"] != "1":
        return "pre"
    return "agent" if (int(u["calendar_year"]), int(u["calendar_quarter"])) >= AGENT_ERA else "early"


def cell_of(u):
    return era(u), u["source_tier"], filter_tier(u)


def find(sheet, corpus_calls):
    """Returns ({sample_id: (unit, how)}, {cell: population})."""
    by_text, by_context = collections.defaultdict(list), collections.defaultdict(list)
    for r in sheet:
        by_text[norm(r["sentence"])].append(r)
        for side, step in (("preceding_sentence", 1), ("following_sentence", -1)):
            t = norm(r[side])
            if len(t.split()) >= MIN_CONTEXT_WORDS:
                by_context[t].append((r, step))
    exact, near, pop = collections.defaultdict(list), collections.defaultdict(list), collections.Counter()
    for units in corpus_calls:
        texts = [norm(u["text"]) for u in units]
        at = lambda i: texts[i] if 0 <= i < len(texts) else ""  # noqa: E731
        for i, u in enumerate(units):
            c = cell_of(u)
            if c[2] != "none" or int(u["words"]) >= MIN_WORDS:
                pop[c] += 1
            for r in by_text.get(texts[i], []):
                agree = (at(i - 1) == norm(r["preceding_sentence"])) + (at(i + 1) == norm(r["following_sentence"]))
                exact[r["sample_id"]].append((agree, u))
            for r, step in by_context.get(texts[i], []):
                j = i + step
                if 0 <= j < len(units):
                    sim = difflib.SequenceMatcher(None, norm(r["sentence"]), texts[j]).ratio()
                    if sim >= MIN_SIMILARITY:
                        near[r["sample_id"]].append((sim, units[j]))
    found = {}
    for r in sheet:
        sid = r["sample_id"]
        if exact[sid]:
            best = max(a for a, _ in exact[sid])
            top = sorted((u for a, u in exact[sid] if a == best), key=lambda u: order_key(SEED, u["unit_id"]))
            found[sid] = (top[0], "text" if len(top) == 1 else "text_repeated")
        elif near[sid]:
            found[sid] = (max(near[sid], key=lambda x: x[0])[1], "context")
    return found, pop


def key_rows(sheet, found, pop):
    sampled = collections.Counter(cell_of(u) for u, _ in found.values())
    out = []
    for r in sheet:
        sid = r["sample_id"]
        if sid not in found:
            out.append({"unit_id": sid, "matched_by": ""})
            continue
        u, how = found[sid]
        c = cell_of(u)
        out.append({"unit_id": sid, "source_unit_id": u["unit_id"], "ticker": u["ticker"],
                    "calendar_year": u["calendar_year"], "calendar_quarter": u["calendar_quarter"], "period": c[0],
                    "source_tier": c[1], "filter_tier": c[2], "matched_by": how, "cell_population": pop[c],
                    "cell_sample": sampled[c], "weight": round(pop[c] / sampled[c], 3)})
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    csv.field_size_limit(10 ** 8)
    sheet = read_sheet(sys.argv[1])
    found, pop = find(sheet, calls(SENT))
    rows = key_rows(sheet, found, pop)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, restval="")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(sheet)} sentences:", dict(collections.Counter(r["matched_by"] or "not in the S&P 493" for r in rows)))
    cells = collections.Counter((r["period"], r["filter_tier"], r["source_tier"]) for r in rows if r["matched_by"])
    for (p, t, s), n in sorted(cells.items()):
        print(f"  {p:5s} {t:10s} {s:9s} {n:3d} of {pop[(p, s, t)]:>9,}")
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
