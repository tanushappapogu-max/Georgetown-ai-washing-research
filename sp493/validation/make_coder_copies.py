"""Check the blinded coding sample and make one private copy per coder.

Reads   sp493/validation/sample.csv      (from build_sample.py; LOCAL ONLY, holds transcript text)
        sp493/validation/sample_key.csv  (committed; used only to confirm the ids line up, never copied)
Writes  sp493/validation/sample_labels_C1.csv and sample_labels_C2.csv (git-ignored by `sample_labels_*.csv`)

Checks before copying (stops on any failure):
  - row count is close to 900 (default 850-950) and equals the number of rows in sample_key.csv;
  - the columns are exactly the coder-facing ones: no period, quarter, date, source tier, filter tier, matched
    terms, weights or source unit id;
  - every unit_id is opaque (V0001 style) and the set matches sample_key.csv;
  - every row has sentence text; reports how many rows have a previous and a next sentence for context.
Copies keep every column, because score.py and the classifier's prepare_labels.py merge coder files by unit_id
and expect sample.csv's layout. Coder 1 fills only the coder1_ columns, coder 2 only the coder2_ columns.
Usage: python sp493/validation/make_coder_copies.py [--force] [--min-rows 850] [--max-rows 950]
"""
import argparse
import csv
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = ["unit_id", "ticker", "previous_unit", "text", "next_unit",
            "coder1_about_ai", "coder1_tone", "coder1_notes", "coder2_about_ai", "coder2_tone", "coder2_notes"]
HIDDEN = {"source_unit_id", "calendar_year", "calendar_quarter", "period", "post_chatgpt", "call_date", "date",
          "source_tier", "filter_tier", "matched_terms", "terms", "kind", "uncertain", "cell_population",
          "cell_sample", "weight"}
OPAQUE = re.compile(r"^V\d{4}$")
csv.field_size_limit(10 ** 7)


def check(sample, key, lo, hi):
    """Return (problems, stats) for a sample file against its key."""
    problems = []
    with open(sample, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        rows = list(reader)
    leaked = sorted(HIDDEN & set(cols))
    if leaked:
        problems.append(f"hidden strata columns visible to coders: {leaked}")
    if cols != EXPECTED:
        problems.append(f"columns differ from the coder layout: {cols}")
    if not lo <= len(rows) <= hi:
        problems.append(f"{len(rows)} rows, expected {lo}-{hi}")
    ids = [r.get("unit_id", "") for r in rows]
    bad = [i for i in ids if not OPAQUE.match(i)]
    if bad:
        problems.append(f"{len(bad)} unit_ids are not opaque V#### ids (first: {bad[0]!r})")
    if len(set(ids)) != len(ids):
        problems.append("duplicate unit_ids")
    key_ids = {r["unit_id"] for r in csv.DictReader(open(key, encoding="utf-8"))}
    if set(ids) != key_ids:
        problems.append(f"unit_ids do not match sample_key.csv ({len(set(ids) - key_ids)} not in key, "
                        f"{len(key_ids - set(ids))} missing)")
    empty = sum(1 for r in rows if not (r.get("text") or "").strip())
    if empty:
        problems.append(f"{empty} rows have no sentence text")
    filled = sum(1 for r in rows for c in EXPECTED[5:] if (r.get(c) or "").strip())
    if filled:
        problems.append(f"{filled} coder cells are already filled; copies must start blank")
    stats = {"rows": len(rows),
             "with_previous": sum(1 for r in rows if (r.get("previous_unit") or "").strip()),
             "with_next": sum(1 for r in rows if (r.get("next_unit") or "").strip())}
    return problems, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default=str(HERE / "sample.csv"))
    ap.add_argument("--key", default=str(HERE / "sample_key.csv"))
    ap.add_argument("--out-dir", default=str(HERE))
    ap.add_argument("--min-rows", type=int, default=850)
    ap.add_argument("--max-rows", type=int, default=950)
    ap.add_argument("--force", action="store_true", help="overwrite existing coder copies")
    args = ap.parse_args()
    sample = Path(args.sample)
    if not sample.exists():
        sys.exit(f"{sample} not found. See sp493/validation/SAMPLE_PREREQUISITE.md: restore or regenerate "
                 f"sp493/analysis_full/sentences.csv.gz, then run build_sample.py.")
    problems, stats = check(sample, args.key, args.min_rows, args.max_rows)
    print(f"{stats['rows']} rows; previous sentence on {stats['with_previous']}, next sentence on "
          f"{stats['with_next']} (blank only at the start or end of a call)")
    if problems:
        sys.exit("not copying:\n  " + "\n  ".join(problems))
    out = Path(args.out_dir)
    targets = [out / "sample_labels_C1.csv", out / "sample_labels_C2.csv"]
    existing = [t for t in targets if t.exists()]
    if existing and not args.force:
        sys.exit(f"already exist (use --force to overwrite): {[t.name for t in existing]}")
    for t in targets:
        shutil.copyfile(sample, t)
        print(f"wrote {t}")
    print("Both files are git-ignored (sample_labels_*.csv). Send each coder only their own file, "
          "plus CODING_GUIDE.md and RA_TRAINING_CHECKLIST.md. Never send sample_key.csv.")


if __name__ == "__main__":
    main()
