# S&P 493: AI talk on earnings calls

The other 493 S&P 500 companies (the index without the Mag 7), calendar 2021 Q1 to 2026 Q2: 10,846 company-quarters,
10,536 of them with a call, 10,509 with a complete transcript (99.7%). The AI measure is the same frozen keyword
filter as the Mag 7 study (`../filter_earnings_calls.py`, pinned by hash in `ENVIRONMENT.txt`).

## How the pieces fit, in the order they run

| Step | Folder or file | What it does |
|---|---|---|
| 1. Universe | `universe.csv`, `universe.sha256` | The 493 firms, sector, fiscal year end, and the two laptop halves of the first pull |
| 2. First pull (Motley Fool) | `sp493_pull.py`, `SEARCH_AND_PULL_METHOD.md`, `ENVIRONMENT.txt` | How transcripts were searched and saved; pinned environment and filter hash |
| | `earnings_calls/`, `earnings_calls_ai_only/` | Fool verbatim pages (Tier A) and the filter's output on them |
| | `earnings_calls_fool_llm/` | Fool 2025+ pages rewritten by an LLM (Tier B): kept for reference, never counted |
| | `acquisition/` | Results logs of the two halves of that pull |
| 3. Full coverage | `full_coverage/` | Every other source: company IR text (`raw/official_text/`), machine transcripts of company recordings, open transcript sites (`raw/secondary_verbatim/`, local only), per-firm results logs (`results/`), and the recovery, integrity and ledger scripts |
| 4. Ledger and coverage | `coverage/` | `full_transcript_coverage.csv` (one row per company-quarter, built by `full_coverage/build_final_ledger.py`), coverage summaries, the recovery log, open-slot lists and outreach drafts |
| 5. AI measure | `analysis_full/` | `run_measure.py` (filter over every call), `summarize.py`, `call_measures.csv`, the official vs third-party agreement test (`source_agreement.py`), and the brief's numbers |
| 6. Figures | `figures/` | Nov 12 figure set with `TALKING_POINTS.md` (built by `analysis_full/make_figures.py`) |
| | `figures_nov13/` | The meeting deck: `make_figures.py`, `make_wave_table.py` (Fig 1b, companies in each wave), `SPEAKER_NOTES.md`, and `send_to_jason/` |
| | `figures_nov21/` | Diffusion numbers for the paper: waves, lags with bootstrap intervals, the Mag 7 table, `REPORT.md` |
| | `figures_dec12_compare/` | Each Nov 18 meeting chart next to the same chart drawn with the model's counts (run 1) |
| | `figures_dec13/` | The v2 model's charts: is the AI talk about results or about the future? Its `README.md` says how far to trust each one |
| | `appendix_buckets/` | Adoption-bucket appendix for the paper (csv, md, tex), with the NIM sensitivity column |
| | `obsidian_meeting/` | Obsidian vault for the meeting (figures, sectors, topics) |
| 7. Validation | `validation/` | Coding task 1 (900 sentences, AI or not): `build_sample.py`, `CODING_GUIDE.md`, `score.py`, `make_coder_copies.py`, `RA_TRAINING_CHECKLIST.md`. Coding task 2 (400 AI sentences: tone, specificity, actuality): `build_ai_talk_sample.py`, `AI_TALK_CODING_GUIDE.md`, `score_ai_talk.py` (drafted, never sent). The sample Prof. Schloetzer coded (900 sentences, 888 of them in the corpus): `build_sample_v2.py`, `build_v2_key.py`. The tone sample (175 AI sentences coded by Advik and Tanush for tone and actuality): `build_tone_sample.py`, `TONE_CODING_GUIDE.md`. Time coding (not coded yet): `TIME_CODING_GUIDE.md` |
| 8. Models | `classifier/` | Robustness check: pretrained sentence embeddings plus a small classifier, trained on the coded sample |
| | `model/` | Our own classifier: tokenizer, ~20M-parameter encoder, weak labels, training, scoring and bias correction; Colab notebook with crash-safe checkpoints on Drive. Trained twice: run 1 (Dec 11, `model/results/`) and the v2 model with a future / present / past head (Dec 13, `model/results_v2/`). See `model/README.md` |
| Notes | `docs/` | Audit log, data-section draft, task handoffs, the ISEF plan, and meeting notes (`docs/meetings/`) |

## Rebuilding the numbers

```bash
python sp493/full_coverage/build_final_ledger.py      # ledger from the results logs and files on disk
python sp493/analysis_full/run_measure.py             # AI measure over every complete call (~9 min)
python sp493/analysis_full/summarize.py               # summaries and the Mag 7 comparison
python sp493/figures_nov13/make_figures.py            # meeting figures
python sp493/figures_nov13/make_wave_table.py         # Fig 1b, companies in each wave
python -m unittest discover -s tests                  # from the repository root
```

Steps that read transcript text need the local-only files below.

## What is not in git

Third-party transcript text (MarketBeat, ROIC, stockanalysis.com) and anything built from it stay on the team's
laptops: `full_coverage/raw/secondary_verbatim/`, `full_coverage/quarantine/`, `full_coverage/raw_encoding_repaired/`,
`analysis_full/sentences.csv.gz`, `analysis_full/agreement_raw/`, and the coder sheets in `validation/`. The
repository's `.gitignore` keeps them out. Counts, ledgers, scripts and figures are committed.

## Known issue

"NIM" is in the filter's dictionary as NVIDIA's NIM product, but at banks it means net interest margin. It inflates
Financials, mostly before ChatGPT. The figures flag the 16 affected banks (`figures_nov13/data/nim_group_moves.csv`)
and the appendix carries a sensitivity column. The fix itself is still to do.
