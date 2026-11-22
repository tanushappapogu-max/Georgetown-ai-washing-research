# Archive

Files moved out of the active tree to declutter it. Nothing here is deleted, and git history is
intact (`git log --follow archive/<path>`). Other docs may still refer to these files by bare
filename; look for them here.

## sec_pipeline/

The earlier SEC-filing study (8-K vs 10-K AI language, layoffs framing, company-period panel),
superseded by the earnings-call study. Moved 2026-11-04.

- Pipeline code: `main.py`, `config.py`, `edgar.py`, `edgar_coverage_audit.py`, `serper_search.py`,
  `normalize.py`, `storage.py`, `gdrive.py`, `challenger.py`, `extract_sentences.py`,
  `extract_ai_sentiment.py`, `sentiment_distance.py`, `spotcheck_excluded_sentences.py`,
  `ai_vs_other_risk_factors.py`
- Statistics: `significance_tests.py`, `significance_tests_collapsed.py`, `permutation_test.py`,
  `firm_characteristics_test.py`
- Passage/panel stage: `build_passage_dataset.py`, `aggregate_company_period.py`,
  `finbert_multilabel.py`, `merge_financial_panel.py`, `run_panel_experiments.py`
- `schemas/`
- Docs: `RESEARCH_PIPELINE.md` (pipeline design), `RESULTS_PACKET.md` (its results),
  `INTRO_REFERENCE.md` (background notes for that paper)

`config.py` resolves data paths from the working directory, so run everything from the repo
root with both the root (for `label_schema.py`) and this folder on the import path:

```
PYTHONPATH="archive/sec_pipeline:." python archive/sec_pipeline/main.py          # macOS/Linux
$env:PYTHONPATH="archive/sec_pipeline;."; python archive/sec_pipeline/main.py    # Windows PowerShell
```

Its unit tests stay in `tests/test_pipeline.py` (they add this folder to the path) and still run
with `python -m unittest discover -s tests`. Its outputs remain in `export/`.

## scripts/

One-off analysis and audit scripts from the same SEC-filing study. No other code imports them.
Several produced numbers cited in `sec_pipeline/RESULTS_PACKET.md` and outputs in `export/`
(e.g. `risk_factor_composition_panel.csv`, `sensitivity_unflagged_filings.csv`), so they are kept
for reproducibility.

- `analyze_ai_sentiment_results.py`
- `edgar_backfill_10k.py`
- `firm_characteristics_robustness.py`
- `oracle_ai_risk_sentences.py`
- `risk_factor_composition.py`
- `sensitivity_unflagged_filings.py`
- `spotcheck_8k_ai_gap.py`
- `validate_finbert_against_labels.py`

They import modules now in `sec_pipeline/`; run them the same way:

```
PYTHONPATH="archive/sec_pipeline:." python archive/scripts/risk_factor_composition.py
```

## sp493_full_coverage/

Working files of the S&P 493 full-coverage collection (phases 0-3) that the final
reconciliation replaced. Moved 2026-11-04.

- `build_panel.py`, `panel_work.csv`: the phase 0/1 working ledger, stale relative to the raw
  files. The authoritative ledger is `sp493/coverage/full_transcript_coverage.csv`, built by
  `sp493/full_coverage/build_final_ledger.py`.
- `firm_brief.py`: built per-firm briefs for the search agents from `panel_work.csv`.
- `search_workflow.js`: the multi-agent search workflow that produced `sp493/full_coverage/results/`.

These are kept as a record and are not meant to be rerun from here (their paths assume
`sp493/full_coverage/`).

## docs/

- `STATUS.md`: status as of 2026-08-10
- `9.17.26 current standing.md`: status as of 2026-09-17
- `EARNINGS_CALL_AI_FILTER_PROMPT.md`: one-time handoff prompt for building the sentence-level AI
  filter (`filter_earnings_calls.py`); the filter is built and its method is in
  `earnings_calls_ai_only/FILTER_METHOD.md`

The current plain-language overview is `docs/PROJECT_EXPLAINED_SIMPLE.md`.
