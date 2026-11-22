# Tanush: where the project stands (2026-11-04)

Short handoff so you can pick things up without reading every log. Everything below is on the
`sp493-full-coverage` branch, not on `main` yet.

## Update 2026-11-07 (Tanush's laptop)

Built from TASK.md, Part B. Everything below is counts and code only; no third-party transcript
text is committed. Steps marked "partial" need the private transcripts repo copied in (TASK.md,
"Getting the transcript text") and then one rerun.

**B4 + B5: the AI measure on the whole corpus (partial).** `sp493/analysis_full/run_measure.py`
runs `filter_earnings_calls.py` unchanged (hash-checked) on every complete ledger row.
- Layouts the filter already parses (Fool, FactSet, `[mm:ss]` machine text) go through its own
  parser. The other official layouts and MarketBeat/ROIC/stockanalysis go through a documented
  generic reader.
- All 2,380 previously filtered Fool calls reproduce exactly.
- On 26 calls that exist as both an official file and a Fool page, the median unit counts agree
  within 2% and the median AI-sentence difference is zero.
- Run so far: 4,898 calls (Fool, official, machine). The 5,590 secondary calls are listed in
  `missing_files.csv`.
- `summarize.py` writes the quarterly and pre/post tables and the word-based share. Mag 7 is
  included with Amazon.
- Notes are in `WORD_VS_SENTENCE.md`. Don't read the S&P 2025–26 trend until the secondary half
  is in, because 2025–26 is currently mostly official text from a different set of firms.

**B6: validation sample (code ready).**
- `sp493/validation/build_sample.py` builds about 900 units stratified by period × source ×
  filter tier, with a firm cap.
- `sample.csv`, which holds text, is local only; `sample_key.csv` and `strata_population.csv` are
  committed.
- `CODING_GUIDE.md` is written.
- A dry run made 776 units with no secondary tier. Rerun after the copy.

**B7.** `sp493/validation/score.py`: kappa, weighted precision, recall and specificity by stratum
with bootstrap CIs, plus Rogan-Gladen corrected shares. Test: `tests/test_validation_score.py`.

**B8, B9, B11, A1, A11 drafts.** All in `sp493/coverage/`, except the A11 draft:
- `ir_request_drafts.md` (B8: 18 firms, 58 quarters, not sent)
- `summary_for_prof.md` and `figures/source_mix_by_quarter.png` (B9)
- `readcheck_sample.md` (B11)
- `prof_update_draft.md` (A1: numbers re-checked, not sent)
- `sp493/docs/DATA_SECTION_DRAFT.md` (A11)

**Not done (need a person or a decision):**
- access to `ai-washing-transcripts`
- A2, A3 and A5–A9
- B1 and B2 (wait on A3/A5/A6)
- B3 (MarketBeat still blocks)
- B10 (wait on A7)

## 1. The big picture

- **Mag 7 study (done, written up).** 7 firms x 19 quarters, the first write-up Prof. Schloetzer read.
  Code and data: `filter_earnings_calls.py`, `build_earnings_call_canonical.py`, `earnings_calls/`,
  `earnings_calls_canonical/`, `analysis_calls/`.
- **S&P 493 extension (in progress).** The other 493 firms in the S&P 500, calendar 2021 Q1 - 2026 Q2.
  That is 10,846 company-quarters; 10,572 are eligible (the rest are before a firm listed, or firms
  that hold no earnings call: Berkshire, NVR, Expeditors).
- **Prof. Schloetzer's ask (Oct 25-27).** A stratified human-coded validation sample (800-1,000 units,
  two coders, stratified by period, transcript source, firm and filter tier) so we can report
  precision/recall by stratum and correct the AI shares. He offered himself plus an undergrad as coders.
  Nothing has been hand-coded yet: `earnings_calls_canonical/manual_review_sample.csv` (150 rows) is
  blank, and the labels in `blind_annotation/` are LLM labels, not human ones.

## 2. S&P 493 coverage right now (updated 2026-11-05)

10,424 of 10,572 eligible slots (98.6%) have a complete transcript:

| Source | Slots |
|---|---|
| Motley Fool (verbatim pages only) | 3,661 |
| ROIC | 2,794 |
| MarketBeat (text from Quartr) | 2,514 |
| Official company IR transcripts | 1,176 |
| Other open secondary sites | 125 |
| stockanalysis.com (Quartr) | 124 |
| Machine transcripts of official call audio (faster-whisper) | 30+ (job still running) |

148 slots are still open: 66 no open transcript found, 34 official audio not yet transcribed (most need a
person to download the replay in a browser), 29 partial (e.g. opening or Q&A missing), 15 needing a human
decision, 4 quarantined (wrong-company or AI-processed pages). Largest gaps: ED (22 quarters), L (15),
VMRK (13), AEP (9), TROW (8), CRH and ZBRA (7).

MarketBeat started blocking automated requests (Cloudflare challenge) on Nov 5, partway through the sweep.
75 firms' MarketBeat pages were therefore never actually searched; the search log says so, and 33 open
slots list "retry MarketBeat" as their next step. We do not get around the block; we retry once it lifts.

Note: most secondary text (MarketBeat, ROIC, stockanalysis) traces back to Quartr. That matters for
the "source" stratum in the validation sample.

## 3. Files to look at first

All in `sp493/coverage/`:

| File | What it is |
|---|---|
| `full_transcript_coverage.csv` | **The ledger.** One row per company-quarter: status, quality tier, canonical file, source URL, search evidence, notes |
| `transcripts_missing_by_quarter.md` | Every open slot, quarter by quarter, with what was searched and why it's open |
| `manual_obtainment_queue.csv` | Open slots ranked by priority, with the exact action needed (database, IR request, browser download, review) |
| `full_transcript_validation.md` | Counts, every integrity problem and how it was decided, validator output |
| `recovery_log.csv` | Every source checked and every status change since the Nov 4 reconciliation |
| `transcript_source_search_log.csv` | Search record for each open slot |

## 4. Where the transcripts live

- **In the repo:** official IR texts (`sp493/full_coverage/raw/official_text/`), Fool pages
  (`sp493/earnings_calls/`, `sp493/full_coverage/fool_2021/`), machine transcripts
  (`sp493/full_coverage/raw/official_machine_transcript/`).
- **Only on Advik's laptop (git-excluded on purpose):** MarketBeat / ROIC / stockanalysis texts in
  `sp493/full_coverage/raw/secondary_verbatim/`, plus `quarantine/` and the raw page cache in `cache/`.
  Third-party transcripts aren't republished in the repo. The ledger still lists every path; ask Advik
  for a copy if you need the text.

## 5. Rules we keep

- Never edit transcript text or overwrite a raw file. Bad files go to `quarantine/` with a reason.
- Source order: official IR text > official captions / machine transcript of official audio >
  open secondary verbatim. Fool "Tier B" pages (LLM-written, 2025+) never count as complete.
- No paywalls, logins or registration forms. MarketBeat, ROIC and stockanalysis.com were approved by
  Advik on Nov 4 (one page at a time, polite rate). Sites whose terms forbid bots stay off-limits.
- Machine transcripts are labelled `official_machine_transcript` and reported separately, never as verbatim.

## 6. How to rebuild and check

From the repo root (Python venv in `.venv`):

```
python sp493/full_coverage/reconcile_results.py
python sp493/full_coverage/encoding_repair.py
python sp493/full_coverage/build_final_ledger.py
python sp493/full_coverage/verify_claims.py
python sp493/full_coverage/integrity_check.py
python sp493/full_coverage/mojibake_scan.py
python -m unittest discover -s tests
```

Collection jobs (both resume where they stopped; the sweep is finished except the MarketBeat retry):

```
python sp493/full_coverage/transcribe_audio.py                          # official recordings (~10 min each on CPU)
python sp493/full_coverage/sweep_secondary.py --source marketbeat       # only once MarketBeat stops blocking
python sp493/full_coverage/audit_secondary.py --host marketbeat.com     # same; compares saved files to the source
```

## 7. Things we found and fixed (worth knowing for the write-up)

- 35 stockanalysis.com transcripts (DHR, MKC, BMY) and 19 ROIC transcripts (SYK) had dropped paragraphs
  from an earlier extraction; re-extracted. Every ROIC (2,842) and stockanalysis file has now been compared
  paragraph-by-paragraph with its source page; MarketBeat is still to do (blocked, see above).
- Two ROIC pages (CBOE 2023 Q2, VST 2025 Q4) had a language model's transcription instructions inside the
  text, i.e. ROIC ran them through an LLM: quarantined, not counted. Four files that started mid-call or at
  the Q&A (AMGN x2, IRM, SNA) were downgraded to partial. Both checks now run automatically.
- Two ROIC pages carried another company's call (CMI 2021 Q4 was Meritor; WST 2023 Q3 was Westrock
  Coffee); quarantined and blocklisted.
- Empty or truncated files that had been logged as complete (AMGN x3, CPRT, MCHP) were re-fetched or
  marked partial; three Fool 2021 pages had been skipped by a filename clash and were rebuilt.
- Garbled characters (`â€™`) are in the published MarketBeat pages themselves; raw files are left as
  published and a repaired copy is kept separately (`sp493/coverage/encoding_repair_log.csv`).

## 8. What's next

1. Finish transcription; retry MarketBeat and audit its files once it stops blocking.
2. Decide the 15 requires_review slots (e.g. WMB Q4s: does the company hold a Q4 call at all?).
3. Build the stratified validation sample for Prof. Schloetzer's coders (800-1,000 units; strata:
   pre/post ChatGPT, source, firm, filter tier; coders blind to which keyword fired) and a short
   coding guide.
4. Word-based AI share (AI words / total words) as the robustness check he suggested; it also lets
   Amazon back into the pooled series.
5. Work the manual queue for what's left.

The repo root was tidied on Nov 4: the old SEC-filing (8-K vs 10-K) pipeline and other superseded
files are in `archive/` (see `archive/README.md`).
