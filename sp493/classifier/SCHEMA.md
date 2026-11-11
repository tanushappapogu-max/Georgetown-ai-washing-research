# Data contract: classifier robustness check

Every file below except the sample key holds labels, sentence text or unit-level output. Those files stay
local and git-ignored. Columns not listed here are ignored. Values are UTF-8 CSV; label values are
case-insensitive.

## 1. Coder files (input, private)

These are copies of `sp493/validation/sample.csv` (built by `build_sample.py`), each with one coder's column
filled. Both coders may also fill the same file.

| column | required | values |
|---|---|---|
| `unit_id` | yes | opaque id `V0001`... from the sample; **the only join key** |
| `ticker` | no | as in the sample |
| `previous_unit`, `text`, `next_unit` | yes, unless `sample.csv` is present locally | the sentence and one unit either side, unedited |
| `coder1_about_ai` / `coder2_about_ai` | at least one per file | `1`, `0`, `unclear`, or blank (not coded) |
| `coder1_tone`, `coder2_tone`, `*_notes` | no | read by nobody here; notes never leave `private/` |
| `adjudicated_about_ai` | **must be blank** | adjudications belong in the adjudication file only |

If the same coder column has different values in two files, or the text for a unit differs between files,
`prepare_labels.py` stops.

## 2. Adjudication file (input; "safe": no sentence text)

| column | required | values |
|---|---|---|
| `unit_id` | yes | as in the sample; each unit at most once |
| `adjudicated_about_ai` | yes (column) | `1`, `0`, `unclear`, or blank |
| `exclude` | no | `1` = leave this unit out of training (counted as excluded) |
| `exclusion_reason` | no | free text; read nowhere, never written to results |
| `adjudicator` | no | ignored |

A file with a `text`, `previous_unit`, `next_unit`, `context` or `sentence` column is refused. The
adjudication file is still label-bearing, so keep it in `sp493/classifier/private/inputs/` or another
ignored location.

**Gold label rule.** The gold label is `adjudicated_about_ai` when it is 1 or 0.
- When it is blank, the unit blocks training ("missing" if neither coder disagreed, "unresolved" if the two
  coders disagree).
- `--accept-coder-agreement` is the one exception: a unit with no adjudication where **both** coders gave
  the same 1 or 0 takes that label.
- One coder's answer alone is never used.
- `unclear` blocks training unless the unit has `exclude = 1` or the run uses `--exclude-unclear`.

## 3. Hidden sample key (input, committed): `sp493/validation/sample_key.csv`

Already produced by `build_sample.py`. Columns used:
- `unit_id`, `source_unit_id`, `ticker`, `calendar_year`, `calendar_quarter`
- `period` (`pre`/`post`)
- `source_tier` (`official`/`machine`/`fool`/`secondary`)
- `filter_tier` (`core`/`weak`/`borderline`/`none`)
- `matched_terms`
- `weight` (= cell population / cell sample; used for population-weighted metrics)

GICS sector comes from `sp493/universe.csv` (read-only).

## 4. Model-input label file (generated, private): `private/labels.csv` + `private/labels_manifest.json`

Columns: `unit_id, source_unit_id, ticker, sector, calendar_year, calendar_quarter, period, source_tier,
filter_tier, matched_terms, weight, gold_about_ai (0/1), gold_source, previous_unit, text, next_unit`.

The manifest records:
- `status` (`complete`/`incomplete`);
- counts: `sample_units`, `labels_available`, `excluded`, `unresolved`, `missing`, `unclear_not_excluded`,
  `eligible`, `eligible_positive`, `eligible_negative`, `double_coded`, `coder_disagreements`;
- the rules applied;
- SHA-256 of each input and of `labels.csv`.

`train_evaluate.py` refuses to train when:
- the status is not `complete`;
- any blocking count is non-zero;
- the hash differs (the file was edited);
- a gold value is not 0/1.

## 5. Classified full-corpus sentences (input, private): `sp493/analysis_full/sentences.csv.gz`

Written by `run_measure.py`, one row per unit, in call order. Columns used:
- `unit_id` (`<TICKER>_<YYYY>Q<q>_<idx>`), `ticker`, `calendar_year`, `calendar_quarter`
- `post_chatgpt` (0/1), `source_tier`, `idx`
- `kind` (`ai`/`auto`/`infra`/`out`, the keyword verdict), `uncertain` (1 = weak terms only)
- `words`, `text`

## 6. Neighbouring-sentence context

The context is exactly one unit before and one after the target, **within the same call**. The order is
`idx` for the corpus and the `previous_unit`/`next_unit` columns for the sample. A turn boundary does not
stop the context, matching how coders saw the sample.

The context is encoded as `[PREV] <previous> [TARGET] <sentence> [NEXT] <next>`:
- a missing neighbour leaves its slot empty;
- each neighbour is cut to 64 words: the last 64 of the previous unit and the first 64 of the next;
- the target is never cut.

## 7. Outputs

| location | what | committed? |
|---|---|---|
| `private/` | labels, manifest, embedding cache, model, out-of-fold and corpus predictions, call-level shares, fold-to-firm map | **no** (git-ignored) |
| `results/*.csv`, `results/*.png`, `results/*.json`, `results/model_card.md` | aggregate metrics, CIs, counts, figures, status | yes, after review |
| `classifier_vs_keyword_summary.csv` | side-by-side summary | yes |

Committed tables are written through `clf_common.write_public_csv`. It refuses any text, unit-id or label
column, and any long string value.
