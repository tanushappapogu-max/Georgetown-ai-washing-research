# Prerequisite: the coding sample cannot be built in this checkout yet

*Checked 2026-11-19. Owner: Tanush.*

## What is missing

`sp493/validation/sample.csv` (what coders see) is built from the sentence-level file
**`sp493/analysis_full/sentences.csv.gz`**. Neither file is in this checkout. Both are git-ignored on
purpose, because they hold transcript text. No sample text or labels were created as a stand-in.

`sp493/validation/sample_key.csv` and `strata_population.csv` *are* committed. They record the
900-unit draw (seed 20261107): 900 rows, 326 firms, about half pre- and half post-ChatGPT. A correct
rebuild must reproduce `sample_key.csv` exactly.

## Option A (preferred): restore the original file

Copy `sentences.csv.gz` from the machine that produced the committed `call_measures.csv` into
`sp493/analysis_full/`. Then go to "After the file is in place" below.

## Option B: regenerate it

`run_measure.py` writes `sentences.csv.gz`, and it also **rewrites the committed
`call_measures.csv` and `missing_files.csv`**. Of the 10,509 complete transcripts in the ledger, 18
are not on this machine. A rebuild run here would therefore leave those calls out and change the
committed outputs and, possibly, the sample:

- CMI 2021 Q4
- VMRK 2023 Q1 to 2026 Q1 (13 quarters)
- VST 2025 Q4
- WST 2023 Q3
- ZBRA 2025 Q2 and 2025 Q4

All 18 are under `sp493/full_coverage/raw/secondary_verbatim/<ticker>/`. Restore them first; they
are already collected, so this is not new transcript collection. Then run:

```
python sp493/analysis_full/run_measure.py
git diff --stat sp493/analysis_full/call_measures.csv sp493/analysis_full/missing_files.csv   # must be empty
```

If that diff is not empty, stop. Do not commit the changed files. Find out why before building the
sample.

## After the file is in place

```
python sp493/validation/build_sample.py --total 900 --seed 20261107
git diff --stat sp493/validation/sample_key.csv sp493/validation/strata_population.csv   # must be empty
python sp493/validation/make_coder_copies.py
```

`build_sample.py` must print `sampled 900 units`. The two `git diff` checks confirm the draw is
identical to the committed one. `make_coder_copies.py` then confirms these things before writing
anything:

- about 900 rows, matching `sample_key.csv`;
- only coder-facing columns (`unit_id, ticker, previous_unit, text, next_unit` plus blank coder
  columns), with no period, quarter, source, filter tier, matched terms or weights;
- opaque `V####` ids;
- how many rows have a previous and a next sentence (blank only at the edge of a call).

It writes `sample_labels_C1.csv` and `sample_labels_C2.csv` in `sp493/validation/`. Both match the
existing git-ignore rule `sample_labels_*.csv`. Confirm with
`git check-ignore -v sp493/validation/sample_labels_C1.csv`.
