# ISEF Research Plan and AI-Use Statement

Items in [BRACKETS] are things only you can fill in or confirm. Do not submit with brackets left in.

---

## PART 1. RESEARCH PLAN

### Title
Tracking the Spread of AI Language in Corporate Communication: A Deterministic NLP Classifier and Coverage-Audited Corpus of S&P 500 Earnings Calls, 2021-2026

### A. Rationale
Since 2022, generative AI has become a standard topic in how public companies talk to investors. Existing work on corporate AI discussion usually relies on a small number of well-known firms, on 10-K text, or on news headlines. Quarterly earnings calls are a better setting. They are unscripted in the Q&A, every large public firm produces them on a fixed schedule, and they are directed at investors. No openly documented, reproducible corpus covers the broad index, including the many firms that are not technology companies. This project builds that corpus and a transparent measurement method, then describes how AI language spread across the index. It is descriptive. It does not claim that AI talk causes, predicts, or reflects real AI adoption, performance, or misleading claims.

### B. Research questions and hypotheses
Questions
1. How did the share of earnings-call text devoted to AI change from 2021 Q1 to 2026 Q2 across S&P 500 firms?
2. Did the change differ between the seven largest technology firms and the other 493 firms, and across sectors?
3. How complete can a public, legally accessible transcript corpus be made, and where do the gaps fall?
4. How reliable is a rule-based AI-language classifier compared with human coders?

Hypotheses (state them before the final analysis)
- H1: The strict AI share of call text rises after late 2022 in the 493-firm group, not only in the seven largest firms.
- H2: The rise is larger in technology and communication sectors than in other sectors, but is present in non-tech sectors.
- H3: Missing transcripts are concentrated in particular firms, years, and sources, so coverage must be reported per company-quarter, not only as a total.
- H4: A deterministic rule-based classifier reaches substantial agreement with human coders ([INSERT TARGET, e.g. Cohen's kappa of at least 0.70]).

Null expectation: AI share is flat across the period.

### C. Data and corpus construction
Universe: 493 S&P 500 constituents (the index minus seven mega-cap technology firms, which are analysed as a separate comparison group), listed in sp493/universe.csv. Window: calendar 2021 Q1 to 2026 Q2 (22 quarters), or from the IPO or listing quarter for later-listed firms. That is 10,846 company-quarter slots. After checking listing dates and whether each firm holds calls, 10,572 slots are eligible; 207 fall before a firm's listing and 67 are slots where no earnings call is held (Berkshire Hathaway, NVR and Expeditors hold none; Vivmark Residential held none in 2026 Q2). Source: sp493/coverage/full_transcript_validation.md.

Source order for each slot, always the main quarterly earnings call only:
1. The company's own investor-relations site (transcript text or PDF).
2. Official captions, or official audio transcribed locally with an open-source speech-to-text model and labelled "machine transcript".
3. Openly accessible public secondary transcript sites whose terms do not forbid automated access. A site that explicitly forbids it is skipped. No paywall, login wall, or access control is bypassed.

Every transcript is stored unmodified, with a metadata header (company, ticker, period, call date, source, URL, retrieval date, quality tier) and a separator line before the body.

Each slot gets a coverage status and a source tier (official text, official captions, official machine transcript, secondary verbatim, partial, unavailable, pre-IPO, requires review). Press releases, summaries, and AI-written recaps do not count as coverage.

Integrity checks run on every file: empty or short bodies, wrong-company text, duplicate bodies, damaged characters, and verification that every claimed file exists on disk.

### D. Procedure for measurement
1. Segment each transcript into sentences.
2. Exclude AI-lookalike terms that are not about artificial intelligence, using a fixed, published rule list.
3. Classify each sentence with a deterministic regular-expression classifier built from a core-term list, a weak-term list, and borderline buckets. The script is filter_earnings_calls.py. Its SHA-256 hash is checked in a self-test so the classifier cannot change silently.
4. Compute, per company-quarter, the share of sentences that are strictly about AI, then aggregate by quarter, sector, and firm group.
5. Human validation: [NUMBER] sentences sampled at random, stratified by classifier output, coded independently by [NUMBER] coders who did not see the classifier label. Report precision, recall, and Cohen's kappa with confidence intervals. [FILL IN ACTUAL RESULTS. The repository's coder sheets are currently blank, so no agreement number may be claimed until this is done.]
6. Sensitivity checks: strict versus broad term lists, balanced panel (firms present in all quarters) versus all firms, official-only versus all sources, with and without machine transcripts.

### E. Data analysis
- Descriptive trends with bootstrap confidence intervals clustered by firm.
- Group differences (seven mega-caps versus the 493, and across sectors) with effect sizes.
- A trend comparison around Q4 2022, reported as description only.
- Coverage reporting: counts by tier and quarter, and a ranked list of the largest remaining gaps. Status at the 2026-11-04 reconciliation: 8,809 of 10,572 eligible slots have a complete transcript (1,176 official text, 7,633 secondary verbatim); 1,763 remain unresolved, each with its search record (sp493/coverage/full_transcript_coverage.csv, transcripts_missing_by_quarter.md). [UPDATE after the remaining collection and transcription.]
- No causal language. Every result is conditional on which transcripts could be obtained.

Preliminary results from the project's working analysis (not final): in the seven-firm comparison group, AI share rose from about 6.0% to about 20.8% (+14.7 points, 95% CI 11.4 to 17.8). On a 93-firm balanced panel, strict AI share rose from about 0.78% to about 2.13%. [UPDATE with final numbers after the full corpus and validation are complete.]

### F. Risk and safety
No human subjects, vertebrate animals, hazardous agents, or human tissue. All data are public company communications. No personal data are collected beyond executives' names that appear in public transcripts, and these are not analysed individually.
- Web access: requests are rate limited (at least 4 seconds between requests to one host), use a descriptive user agent with a contact address for the SEC, honour robots.txt, and skip sites whose terms forbid scripted access. No paywall or login restriction is bypassed.
- Copyright: transcripts are third-party text, used for analysis and not republished. Current practice: transcripts from secondary sites other than the Motley Fool (MarketBeat/Quartr, ROIC and similar) and any quarantined files are kept on the local machine only and are excluded from the repository. Official IR documents, the open Motley Fool pages already collected, and the derived numbers are in the repository. No paywalled or login-restricted transcript is stored anywhere. [CONFIRM this is the policy you want to state.]
- Credentials: any account used to read a site that requires sign-in is kept out of the repository.

### G. Timeline
[FILL IN with dates that fall AFTER your project start date on Form 1B/1C. Suggested blocks: corpus search and download; integrity audit and gap report; audio transcription; human validation; final analysis; write-up.]

### H. Bibliography (verify each before submitting)
Add 5 to 8 sources. Candidates to check and cite correctly:
- Loughran and McDonald on financial text dictionaries (Journal of Finance, 2011).
- Prior work on earnings-call language (for example Matsumoto, Pronk, and Roelofsen 2011; Hassan, Hollander, van Lent, and Tahoun 2019).
- SEC EDGAR documentation and the S&P 500 index methodology.
- Cohen (1960) on kappa agreement, and a reference on bootstrap confidence intervals.
- Documentation for the speech-to-text model used (for example OpenAI Whisper, Radford et al. 2022).

---

## PART 2. AI-USE STATEMENT

Fill the brackets and make sure every sentence is true. If anything here is not what happened, change it. Do not submit a statement that is more flattering than the facts.

**Summary.** This project used a generative AI coding assistant (Anthropic's Claude, through Claude Code) as a tool for programming, document handling, and drafting. The research question, design, definitions, analysis choices, and conclusions are the students' own. The measurement itself is not done by an AI model.

**1. The classifier is not an LLM.** AI-language classification uses a fixed, deterministic, rule-based script (regular expressions and word lists). It produces the same output for the same input and is pinned by a file hash. No large language model labels transcripts or produces any reported statistic.

**2. Where generative AI was used.**
- Writing and debugging Python scripts for downloading, file organisation, quality checks, and report generation, which the students reviewed, ran, and tested.
- Running automated search agents to locate publicly available transcripts and save them with metadata. Each agent worked on one company and recorded the searches and sources it used.
- Drafting and editing project documents, the research plan, and form text, which the students revised.

**3. Where generative AI was NOT used.**
- It did not write, edit, summarise, or alter any transcript text. Transcripts are stored exactly as published. Summaries and AI-written recaps were excluded from the corpus.
- It did not decide the research question, hypotheses, or conclusions.
- It was not used to create or fabricate data, and no result was generated by a model.

**4. Controls over AI output.**
- Every file-writing script and agent result was checked by independent integrity scripts: empty files, wrong-company text, duplicate bodies, damaged characters, and confirmation that each claimed file exists.
- Failures were found and fixed during the project. For example, mixed-up files from one run were quarantined and re-collected, and unsupported claims by an agent were rechecked against the disk. The 2026-11-04 reconciliation reversed 6 "complete" claims (empty, truncated, contaminated or wrong-company files) and rebuilt one missing search log. Every change kept the agent's original claim on record (sp493/full_coverage/results/, field "reconciliation").
- Human coders, not AI, provide the accuracy benchmark for the classifier: [FILL IN number of coders, sample size, and the agreement result once complete].
- A written task prompt with the rules for the AI tools (official sources first, never alter text, never bypass access controls) is kept in the project folder.

**5. Speech-to-text.** For calls that have only official audio, an open-source speech-to-text model run on the students' own computer is used. Output is labelled "machine transcript" and reported separately, so it never counts as an official transcript. [Delete this paragraph if audio is not transcribed before submission.]

**6. Responsibility.** The students ([YOUR NAME] and [TEAMMATE NAME]) understand the methods, can explain every step, and take responsibility for all content and results.

**7. Tools used.** Claude (Anthropic) via Claude Code, [VERSION/DATES]; open-source Python libraries (nltk, requests, beautifulsoup); [Whisper, if used].
