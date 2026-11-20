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

## Reproducibility and validation

*Added 2026-11-19. Every number below comes from a committed file named in the text.*

### Corpus and source hierarchy

The measured corpus is every complete main earnings call in the coverage ledger
(`sp493/coverage/full_transcript_coverage.csv`): 10,509 company-quarters, of which 10,491 parse into
sentences. The other 18 are Bio-Techne's calls from 2021 Q4 onward, which parse to zero sentences;
they are kept in the ledger and flagged in the appendix. For each quarter, one transcript is used, chosen
in the order given under Sources:

1. the company's own transcript;
2. a local machine transcript of the company's own recording;
3. a verbatim open-site transcript.

Every call carries its source tier (official, machine, Motley Fool, other secondary). Because the
source mix shifts over time, results are reported within source tier as well as pooled.

### Frozen keyword measure: core versus weak terms

Sentences are classified by `filter_earnings_calls.py`, unchanged from the Mag 7 study.
`run_measure.py` refuses to run if the file's SHA-256 differs from the value in
`sp493/ENVIRONMENT.txt` (`3a9b355c…8508dd0`).

- **Core terms** are unambiguous AI vocabulary, for example:
  - "AI", "artificial intelligence", "machine learning", "generative", "LLM";
  - named AI products and labs;
  - phrases such as "training compute" or "foundation model".
- **Weak terms** are words that are often, but not always, about AI, for example:
  - bare "model", "agent", "algorithm", "inference", "tokens";
  - accelerator names.

  A sentence with weak terms only is counted as AI but flagged as uncertain.
- **Borderline** sentences mention automation or infrastructure without AI vocabulary. They are not
  counted as AI.

The headline measure is the share of a call's sentences classified as AI. The diffusion figures and
adoption buckets use the stricter **core-AI** count. That way the result does not rest on the
ambiguous weak terms, of which bare "model" is the largest.

### Onset and bucket rule

A call treats AI as a regular talking point when it has at least 3 core-AI sentences. A firm's onset
is the first quarter that meets the threshold *and* is followed by calls of which at least half also
meet it (the onset quarter itself counted). Firms are bucketed by onset (calendar quarter of the call):

| Bucket | Onset | Firms |
|---|---|---:|
| Pre-ChatGPT | 2021 Q1 to 2022 Q3 | 72 |
| Wave 1 | 2022 Q4 to 2023 Q2 | 62 |
| Middle joiners | 2023 Q3 to 2024 Q3 | 53 |
| Wave 2 | 2024 Q4 to 2026 Q2 | 134 |
| Not yet regular | no onset by 2026 Q2 | 166 |

The rule is coded once, in `sp493/figures_nov13/make_figures.py` (`TH = 3`, `onset_quarter`). The
appendix script re-derives all 487 onsets from `call_measures.csv` and stops on any mismatch. The
firm-by-quarter heat map (Figure 1) plots the same core-AI shares sorted by onset. It is a
descriptive diffusion pattern. It does not identify a causal effect of ChatGPT or show what any firm
implemented. Onsets near the end of the window rest on few later calls, so Wave 2 and the
not-yet-regular group are the least settled.

**Known false positive.** The frozen core-term list includes NVIDIA's "NIM", which in bank calls
usually means net interest margin. 16 banks owe their bucket to it; without NIM-only sentences, all
16 move to a later bucket (`sp493/figures_nov13/data/nim_group_moves.csv`). The appendix keeps the
Figure 1 buckets and adds the NIM-free bucket as a sensitivity column. Human coding of the
validation sample will show how much other weak or ambiguous vocabulary contributes.

The appendix table (`sp493/appendix_buckets/`) lists every firm with its bucket, onset and
post-ChatGPT core-AI share.

### Validation sample: design and blinding

Accuracy is estimated against human coders on a stratified sample of 900 sentences
(`sp493/validation/build_sample.py`; committed draw in `sample_key.csv` and
`strata_population.csv`).

- **Cells.** Period (before or after 2022-11-30) × source tier × keyword-filter tier (core, weak only,
  borderline, not flagged).
- **Budgets by filter tier.** Core 20%, weak 30%, borderline 15%, not flagged 35%. Each tier's budget
  is spread evenly over its period × source cells, up to what a cell can supply with at most 3
  sentences from any one firm.
- **Short sentences.** Unflagged sentences under 6 words cannot carry AI content, so they are left
  out of the frame and counted.
- **Order.** Selection is deterministic: units are ordered by SHA-256 of seed and unit id, with seed
  20261107.
- **Realized draw.** 900 sentences from 326 firms: 445 before ChatGPT and 455 after. The machine
  transcript cells are small (95 sentences), because few calls fall in that tier.
- **Weights.** Each unit carries a weight equal to its cell's population divided by the cell's sample
  size.
- **What coders see.** The ticker, the sentence, and one sentence of context on each side, under an
  opaque, shuffled id (`V0001`…). They do not see the date, the source, the filter tier, the matched
  terms or the reason for selection. The key that maps ids back is held by the research team.

### Agreement and adjudication plan

Two coders label every sentence independently as about AI (`1`), not (`0`) or `unclear`, following
`sp493/validation/CODING_GUIDE.md`.

1. **Agreement.** `score.py` reports Cohen's kappa (three-category, and binary excluding `unclear`) and
   percent agreement.
2. **Adjudication.** Disagreements go to an adjudication sheet that lists only unit ids. The gold
   label is the agreed label or, where coders disagree, the adjudicated one.
3. **Exclusions.** Unresolved and `unclear` units are excluded and their number reported.
4. **Accuracy of the keyword measure.** Estimated with the sampling weights: precision (any flag,
   core, weak only), recall, specificity, the estimated true share of AI sentences, and a Rogan–Gladen
   corrected share.
5. **Uncertainty.** 95% intervals come from 1,000 bootstrap draws, resampling labeled units within
   cells.
6. **Breakdowns.** Results are reported overall, by period, by source tier, and by period × source.

Coder files, text and adjudication labels stay local and git-ignored. Only aggregate results are
committed.

### Classifier: robustness check only

A separate classifier (`sp493/classifier/`) asks whether the before-and-after-ChatGPT pattern
survives a meaning-based measure. Its design:

- a frozen sentence encoder with logistic regression;
- grouped cross-validation by firm;
- a head-to-head comparison with the keyword filter.

Its status:

- **It is blocked.** Every reportable step refuses to run until adjudicated human labels exist.
- **It cannot replace the keyword measure.**
- **It has a quality gate.** It may score the full corpus only if out-of-fold kappa is at least 0.6
  and Youden's J is at least 0.5. If the gate fails, the classifier is reported as failing and nothing
  is scored.

### What this section does not claim

- The coding sample labels whether a sentence is about AI. Tone is an optional field. It is not
  reported unless the team adopts and validates a tone protocol.
- Specificity and actuality (future, planned, implemented) are extension modules. A separate second
  coding task for them (400 core-AI sentences; `sp493/validation/AI_TALK_CODING_GUIDE.md`,
  `build_ai_talk_sample.py`) is designed but not yet coded. It comes after the about-AI validation,
  and no claims about tone, specificity or actuality are made until its labels exist and are validated.
- Nothing here characterizes any firm's AI talk as exaggerated or insincere.

### Reproduction commands

```
python sp493/analysis_full/run_measure.py              # calls -> call_measures.csv (+ local sentences.csv.gz)
python sp493/figures_nov13/make_figures.py             # Figure 1 heat map and data/01_firm_onsets.csv
python sp493/appendix_buckets/make_bucket_appendix.py  # appendix table; re-checks every onset
python sp493/validation/build_sample.py --total 900 --seed 20261107   # needs local sentences.csv.gz
python sp493/validation/make_coder_copies.py           # checks blinding, writes two ignored coder files
python sp493/validation/score.py sp493/validation/sample_labels_C1.csv sp493/validation/sample_labels_C2.csv [ADJUDICATION.csv]
python -m unittest discover tests
```
