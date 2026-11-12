# Data (draft for the paper; numbers from the ledger at commit time)

*First draft for Tanush and Advik to rewrite. Counts come from
`sp493/coverage/full_transcript_coverage.csv` and `sp493/coverage/summary_for_prof.md`;
re-check them before submission.*

## Sample

The sample is the S&P 500 excluding the seven largest technology firms (Alphabet, Amazon, Apple,
Meta, Microsoft, Nvidia, Tesla), which are analysed separately. That leaves 493 companies, taken
from the index constituent list on 2026-10-28; dual-class firms are counted once. We observe each
firm in the 22 calendar quarters from 2021 Q1 to 2026 Q2, which gives 10,846 company-quarters.

A company-quarter is eligible if the firm was public and held a quarterly earnings call. That
excludes:

- 185 quarters before a firm's IPO or listing;
- 22 quarters before a spin-off began trading;
- 103 quarters in which no call took place: every quarter of the firms that hold no calls
  (Berkshire Hathaway, NVR, Expeditors and Consolidated Edison), T. Rowe Price before its first
  call in 2023, and single quarters skipped around mergers or spin-offs (for example Norfolk
  Southern in Q2 2025).

That leaves 10,536 eligible company-quarters.

Fiscal quarters are mapped to calendar quarters by the calendar quarter that holds most of the
fiscal quarter's months, using each firm's fiscal year end. Calls on or after 2022-11-30 are
counted as post-ChatGPT.

## Sources

For each eligible quarter we take the main quarterly earnings call only. Investor days,
conference appearances and follow-up calls are excluded. Sources are used in this order:

1. **The company's own transcript** (investor-relations PDF, HTML or DOCX): 1,193 quarters.
2. **A machine transcript of the company's own call recording**, made locally with an open-source
   speech-to-text model (faster-whisper `small.en`): 45 quarters. These are reported separately
   and never counted as verbatim.
3. **A verbatim transcript from an open transcript site:**
   - the Motley Fool: 3,661
   - ROIC: 2,841
   - MarketBeat: 2,516
   - stockanalysis.com and others: 253

Most non-Fool secondary text traces back to a single provider, Quartr. We use no paywalled, login
or registration-gated source, and no site that blocks automated access.

Pages written or rewritten by a language model are never counted as transcripts. That covers Motley
Fool's 2025 "LLM layout" pages (1,802) and secondary pages that show traces of AI processing.

Two firms published written prepared remarks instead of holding a live call: Loews from 2022 Q4,
and Kenvue in 2025 Q3. We count those remarks as the quarter's call text and flag the 16 rows, so
they can be dropped in a robustness check. Likewise, when a firm presented the quarter's results
with analyst Q&A at an investor event held instead of an earnings call (Gen Digital, Q2 FY2024),
that event's transcript is the quarter's call text, flagged the same way.

The source mix shifts over time. The Motley Fool supplies about 80% of 2021 transcripts and almost
none after 2024 (Table X, Figure X). Every result is therefore also reported within source tiers.

## Coverage

10,509 of 10,536 eligible quarters (99.7%) have a complete transcript. Each of the 27 open quarters
has a documented search:

| Reason open | Quarters |
|---|---|
| No public transcript found in any source searched | 18 |
| Only a partial transcript exists | 7 |
| Only candidate quarantined | 1 |
| Awaiting a human decision | 1 |

Gaps are concentrated in a few firms: CRH (7), AES (3) and Williams (3).

## Quality checks

- **Every file:**
  - empty or short bodies
  - text from the wrong company
  - duplicate bodies across slots
  - damaged characters, repaired in a separate copy (the original is kept)
  - a check that every file the ledger claims exists on disk
- **Secondary text against its source:** every ROIC and stockanalysis.com transcript was compared
  paragraph by paragraph with its published page. 54 files with dropped paragraphs were
  re-extracted. The MarketBeat audit is pending.
- **Files set aside:** wrong-company pages (for example, a Cummins slot that held a Meritor call)
  and pages with language-model artifacts were quarantined with a written reason, never deleted.
- **Parsing check:** on 26 calls available both as an official transcript and as a Motley Fool
  page, our sentence counts agree within 2% at the median, and the median difference in
  AI-sentence counts is zero.
- **Not yet done:** comparing third-party text with official transcripts of the same calls, to
  measure how verbatim it is.

## Measurement

Each transcript is split into prepared remarks and Q&A, and into sentences. Each sentence is
classified by a fixed, rule-based dictionary (`filter_earnings_calls.py`, unchanged and checked by
file hash) as:

- AI: a core term, or weak terms only;
- borderline automation or infrastructure;
- not AI.

The main measure is the share of a call's sentences classified as AI. Two robustness measures:

- the core-term-only share;
- a word-based share (words inside core-term matches ÷ all words), which does not depend on
  sentence splitting.

Accuracy against human coders is estimated from a stratified sample of about 900 sentences (see
the validation section).
