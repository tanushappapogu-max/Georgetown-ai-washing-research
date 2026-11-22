# Full S&P 493 transcript coverage: exact prompt and run decisions

Purpose: lets Tanush (or anyone) rerun or continue this task with the same instructions.
Branch: `sp493-full-coverage` (off `sp493-half2-rebuild`, which is PR #2). Nothing here goes to `main` directly.

## Decisions made by Advik, 2026-11-03 (answers to the setup questions)

| Question | Answer |
|---|---|
| Execution | Full multi-agent workflow: automated probes first, then parallel agents browse each remaining firm's IR site and secondary sources |
| Fool Tier B (LLM-layout, 1,802 pages) | **Not complete.** Slots count as gaps (`llm_summary_only`, `requires_review`); search for official/verbatim replacements. The Tier B file stays as a fallback in the ledger |
| Official audio/video with no transcript | **Transcribe everything locally** (faster-whisper, label `official_machine_transcript`). CPU only on this laptop, 12 threads, so this is days of compute; run it last, in the background |
| Access | Sites that want a login: use the account Advik supplied in the session (**the email and password are deliberately not stored in this repo**); if it fails, create an account only if the site's terms allow it, otherwise move on and log "gated". Never bypass a paywall or technical control |
| Git | Move in phases; commit only after a phase finishes; push the branch each time |

## Conventions fixed by the earlier work (do not change)

- Never edit `filter_earnings_calls.py`, `sp493/sp493_pull.py`, `sp493/universe.csv`.
- Never overwrite, rename, move or delete an existing raw transcript.
- Be polite: one request at a time per host, at least 2.5 s apart (Fool 2.5 s, other hosts 4.5 s).
- Windows: restore `filter_earnings_calls.py` with LF endings if the selftest hash fails
  (`git -c core.autocrlf=false checkout -- filter_earnings_calls.py`).

## Phases

0. Panel and prompt: expected company-quarter panel (493 firms x 22 quarters 2021Q1-2026Q2 = 10,846 slots), eligibility, this file.
1. Existing-data audit: map Tier A/Tier B files onto the panel; build the ledger skeleton.
2. Automated probes: Fool sitemaps for 2021 Q1-Q3, IR event feeds, SEC 8-K exhibits.
3. Multi-agent IR/secondary search for the remaining firms (workflow script in `sp493/full_coverage/`).
4. Machine transcription of openly available official audio.
5. Final duplicate/completeness audit; write the four outputs.

## The task prompt, verbatim

You are completing the S&P 493 earnings-call transcript corpus in this repository.

Goal: obtain every available complete earnings-call transcript for every company in `sp493/universe.csv`, for every fiscal quarter from calendar 2021 Q1 through 2026 Q2, or from the company's IPO/public-listing date if later than 2021 Q1. Do not stop at the existing Motley Fool coverage. Use public company IR sources first, then legitimate publicly accessible secondary sources.

This is a data-collection and audit task. Do not analyze AI usage, summarize calls, alter transcript wording, or silently fill gaps.

Read these files first:

- `sp493/SEARCH_AND_PULL_METHOD.md`
- `sp493/universe.csv`
- `sp493/coverage/half1_availability.csv`
- `sp493/coverage/half2_availability.csv`
- `sp493/coverage/half1_completeness_audit.md`
- `sp493/coverage/half2_completeness_audit.md`
- `EARNINGS_CALL_SCOPE.md`

Scope and inclusion rules:

1. Universe: every company in `sp493/universe.csv`. Treat dual-class shares as one company according to that file.
2. Period: each company-quarter from 2021 Q1 through 2026 Q2 inclusive.
3. For companies that went public after 2021 Q1, begin with their first reported fiscal quarter after the IPO/public listing. Do not mark pre-IPO quarters as missing.
4. Obtain the main quarterly earnings-results conference call only. Exclude investor days, conference appearances, follow-up calls, annual-meeting calls, product events, and generic webcasts.
5. A transcript must contain the substantive prepared remarks and/or Q&A from the actual call. Do not use press-release-only pages, earnings summaries, AI-written recaps, excerpts, snippets, or analyst notes as a substitute.
6. Preserve original transcript text exactly. Never rewrite, clean up, summarize, merge sources, or fabricate missing text.
7. Never bypass a paywall, login, robots restriction, technical access control, or terms of service. Do not use leaked copies or dubious reposting sites.

Source priority:

1. Official company investor-relations transcript: HTML, PDF, DOCX, event page, or official downloadable transcript.
2. Official company webcast/audio/video with downloadable captions or transcript.
3. Official company webcast/audio/video requiring local transcription only if the audio/video is openly available, the source URL is recorded, and the output is explicitly labeled as a machine transcript.
4. Legitimate public secondary transcript source, such as Motley Fool, Seeking Alpha if freely accessible, StockLight, Quartr, or another public source that provides the full call text.
5. If a source gives only a summary, partial excerpt, or AI-generated recap, it does not count as coverage.

Important treatment of existing data:

- Do not overwrite, rename, move, edit, or delete existing raw transcripts.
- Reuse existing files when they satisfy the inclusion rules; audit their metadata rather than duplicating them.
- Keep verbatim human-produced transcripts separate from machine-generated transcripts and LLM-written secondary-source pages.
- If a primary transcript and a secondary transcript both exist for the same call, retain the primary version as canonical and record the secondary URL in the audit only.
- Preserve the existing Tier A/Tier B distinction for Motley Fool pages. New LLM-written summaries must never be classified as complete verbatim transcripts.

Create the following outputs:

1. Raw transcript files

Store each newly found transcript in a source-appropriate folder under `sp493/`, without overwriting existing files. Use a consistent filename:

`<ticker>_<fiscal-period-or-calendar-period>_<source-type>.md`

Each file must begin with YAML-style or Markdown metadata containing:

- Company legal/common name
- Ticker
- CIK, if available
- Fiscal period reported
- Calendar quarter assigned
- Exact call date
- IPO/public-listing date if relevant
- Source tier: `official_text`, `official_captions`, `official_machine_transcript`, `secondary_verbatim`, or `secondary_unusable`
- Source publisher
- Direct source URL
- Retrieval date
- Whether the text is verbatim, caption-derived, or machine-transcribed
- Any material limitation, such as "Q&A unavailable in source"

Then include a horizontal rule and the unmodified transcript body.

2. Master coverage ledger

Create or update:

`sp493/coverage/full_transcript_coverage.csv`

One row per eligible company-quarter. Required columns:

- ticker
- security
- cik
- assigned_half
- calendar_year
- calendar_quarter
- fiscal_period_label
- call_date
- eligibility_status (`eligible`, `pre_ipo`, `not_yet_public`, `not_applicable`)
- coverage_status (`existing_complete`, `new_complete`, `partial_only`, `unavailable_online`, `needs_manual_obtainment`, `duplicate`, `requires_review`)
- transcript_quality (`official_verbatim`, `secondary_verbatim`, `official_caption`, `machine_transcript`, `llm_summary_only`, `partial`, `none`)
- canonical_file
- source_publisher
- source_url
- secondary_source_url
- search_evidence
- notes

3. Quarter-by-quarter missing-transcript report

Create:

`sp493/coverage/transcripts_missing_by_quarter.md`

This file must be readable by a human and contain:

- A short methodology and source hierarchy.
- An explicit statement that "missing" means no complete, publicly accessible transcript was found after the documented search.
- One section for every calendar quarter from 2021 Q1 through 2026 Q2.
- Within each quarter, list every eligible company with no complete transcript, grouped into:
  - `Needs manual obtainment`: no complete transcript found online anywhere searched.
  - `Partial / unusable source only`: only excerpts, summaries, or incomplete material found.
  - `Requires review`: conflicting dates, duplicate calls, uncertain period mapping, or unclear transcript completeness.
- For every listed company, include ticker, company name, fiscal period, known call date if available, all sources searched, URLs checked, and the exact reason it remains unresolved.
- List companies that were pre-IPO or otherwise ineligible separately; never call them missing.
- Include quarter totals: eligible companies, complete transcripts, partial-only, unresolved/manual, and pre-IPO/ineligible.
- End with a complete prioritized manual-acquisition queue, ordered first by companies with the most missing quarters and then by recency.

4. Search log and validation report

Create:

- `sp493/coverage/transcript_source_search_log.csv`
- `sp493/coverage/full_transcript_validation.md`

The search log must document every unresolved company-quarter with search queries, domains checked, URLs, date searched, and result.

The validation report must state:

- Expected eligible company-quarters.
- Complete transcript count by quality/source tier.
- Missing/unresolved count.
- Counts by calendar quarter.
- Counts by company.
- A list of companies with zero complete transcripts.
- A list of companies with incomplete coverage.
- A list of all machine-transcribed calls.
- A list of all LLM-written or summary-only pages excluded from the complete corpus.
- Any known limitations or source-access restrictions.

Research procedure:

1. Build the full expected company-quarter panel before downloading anything.
2. Determine IPO/public-listing dates from reliable public records, preferably SEC filings, company IR pages, Nasdaq/NYSE profiles, or other authoritative sources. Record evidence.
3. Audit existing files against the expected panel and identify true gaps.
4. Search official IR archives first. Check earnings pages, event archives, downloadable PDFs, SEC exhibits, webcast pages, and transcript/caption downloads.
5. For unresolved gaps, search secondary sources systematically using company name, ticker, fiscal quarter, and call date.
6. Log every source checked for unresolved gaps.
7. Download only complete, publicly accessible source material.
8. Validate period matching using the call date, earnings release date, and fiscal year-end. Do not assume labels map cleanly for non-calendar fiscal years.
9. Run a final duplicate and completeness audit before writing the reports.

Do not claim the corpus is complete unless every eligible company-quarter is either represented by a complete transcript or explicitly listed in `Needs manual obtainment` with documented search evidence.

At the end, provide a concise final summary containing:

- Number of eligible company-quarters.
- Number complete, broken out by official, secondary, captions, and machine transcripts.
- Number still requiring manual obtainment.
- The paths to the four required outputs.
- The five companies with the largest remaining gaps.
