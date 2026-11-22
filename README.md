# AI talk on earnings calls: the Mag 7 and the S&P 493

How US companies talk about AI on their quarterly earnings calls, before and after ChatGPT (30 Nov 2022).
Two studies share one frozen, rule-based AI filter (`filter_earnings_calls.py`):

- **Mag 7** (Alphabet, Amazon, Apple, Meta, Microsoft, Nvidia, Tesla), calendar 2021 Q4 to 2026 Q2. The frozen scope,
  units and what may not be claimed are in [EARNINGS_CALL_SCOPE.md](EARNINGS_CALL_SCOPE.md). Read that first.
- **S&P 493** (the rest of the S&P 500), calendar 2021 Q1 to 2026 Q2: 10,509 complete transcripts. Start at
  [sp493/README.md](sp493/README.md).

All results are descriptive. ChatGPT is a timing marker, not a treatment.

## Layout

| Path | What it is |
|---|---|
| `filter_earnings_calls.py` | The AI sentence filter both studies use. Frozen: its SHA-256 is pinned in `sp493/ENVIRONMENT.txt`, and the S&P 493 scripts refuse to run if it changes |
| `sp493/` | The S&P 493 study: universe, transcript collection, coverage ledger, AI measure, figures, validation and models. See `sp493/README.md` |
| **Mag 7 study** | |
| `EARNINGS_CALL_SCOPE.md`, `earnings_call_scope.py` | Frozen scope (Gate 1) and the code that checks it |
| `earnings_calls/` | Raw Mag 7 transcripts per firm, acquisition log, manifest |
| `earnings_calls_ai_only/` | The filter's sentence-level output on those transcripts |
| `build_earnings_call_canonical.py`, `earnings_calls_canonical/`, `earnings_calls_canonical_extended/` | Canonical dataset (sentences, passages, call units), Gate 4 validation, and the version extended with `earnings_calls_pre2022_extra/` |
| `analysis_calls/`, `figures_calls/`, `figures_calls_extended/` | Analyses (time series, FinBERT tone, topic network, old vocabulary) and their figures |
| `obsidian_vault/` | Obsidian vault of the Mag 7 results |
| **Labeling tools** | |
| `ANNOTATION_CODEBOOK.md`, `annotation_prompt.md`, `label_schema.py`, `llm_annotate.py`, `blind_annotation/` | Label definitions and the annotation tooling from the earlier SEC-filing phase, reused for call labeling |
| `export/` | Earlier SEC-filing outputs; `export/ai_washing_10-K.csv` is the 10-K comparison in `analysis_calls/02_finbert_tone.py` |
| **Everything else** | |
| `docs/` | `METHODS_FACTS.md` (verified methods facts), `PROJECT_EXPLAINED_SIMPLE.md` (plain-language overview), `README_TANUSH.md` and `TASK.md` (Nov 2026 handoff and task list) |
| `tests/` | Unit tests: `python -m unittest discover -s tests` |
| `archive/` | Superseded material (the SEC 8-K vs 10-K pipeline, one-off scripts, old prompts). See `archive/README.md` |

## Not in git

`.gitignore` keeps these local:

- **Third-party transcript text** and anything built from it, such as the sentence file and the coder sheets. The list is in `sp493/README.md`.
- **Caches:** `cache/`.
- **Training labels:** `derived/`, the SEC-passage labels used in `analysis_calls/03_finetune_predict.py`.
- **The Python environment:** `.venv/`.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
```
