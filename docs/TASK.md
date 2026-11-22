# Tanush: task list for tonight (2026-11-05)

Read `docs/README_TANUSH.md` first (10 minutes) for the background. This file is only the to-do list.

Work on the `sp493-full-coverage` branch. Part A is for you to do by hand. Part B is for Claude Code: paste the
prompt into Claude Code from the repo root. The order below is the order that helps most; you don't have to finish everything.
Tick boxes as you go and push this file with your ticks so Advik sees where you stopped.

## 0. Where things stand (numbers for tonight)

- **Coverage:** 10,477 of 10,569 eligible company-quarters (99.1%) have a complete transcript; 92 are open.
- **Sources:**

  | Source | Transcripts |
  |---|---|
  | Motley Fool | 3,661 |
  | ROIC | 2,825 |
  | MarketBeat | 2,515 |
  | Official company text | 1,192 |
  | stockanalysis.com | 125 |
  | Other open sites | 125 |
  | Machine transcripts of official call audio | 34 (still running) |

- **Open slots:**

  | Status | Slots |
  |---|---|
  | No open transcript | 51 |
  | Official audio not yet transcribed | 26 |
  | Partial | 7 |
  | Quarantined | 4 |
  | Needs a human decision | 4 |

  By firm: ED 22, VMRK 13, TROW 8, CRH 7, ZBRA 7, AEP 6 (being transcribed), AES 3, WMB 3, and 1–2 each at about 20 others.
- **Every open slot, with the exact next step:** `sp493/coverage/manual_obtainment_queue.csv`.
- **The AI-washing measurement (`filter_earnings_calls.py`) has so far only been run on the 2,380 Fool transcripts,
  not on the full 10,477.** That is the biggest research step left (B4).

### Getting the transcript text (do this first, about 10 minutes)

The MarketBeat / ROIC / stockanalysis transcript text (about 5,600 files) is **not in this repo on purpose**. This
repo is public, and that text is third-party material we don't republish. It is in a separate **private** repo:
**`tanushappapogu-max/ai-washing-transcripts`** (snapshot of Advik's laptop, 2026-11-05, 6,853 files, about 384 MB).
Anything that reads transcript text (B1, B3, B4, B5, B6) needs it.

1. Accept the GitHub invitation to `ai-washing-transcripts` (check your email or https://github.com/notifications).
   If there's no invite, ask Advik. Backup: he has the same files as a zip (`gtown_transcripts_for_tanush.zip`) to
   share through a restricted Google Drive link.
2. In your clone of **this** repo, add these lines to `.git/info/exclude` **before copying anything**. That file is
   local only, so a fresh clone doesn't have them:
   ```
   sp493/full_coverage/raw/secondary_verbatim/
   sp493/full_coverage/quarantine/
   sp493/full_coverage/raw_encoding_repaired/
   sp493/full_coverage/manual_inbox/
   ```
3. Clone the private repo **next to** this one (not inside it) and copy its `sp493/` folder on top of this repo:
   ```
   cd ..
   git clone https://github.com/tanushappapogu-max/ai-washing-transcripts.git
   cp -r ai-washing-transcripts/sp493/. ai-washing-research/sp493/
   ```
   On Windows PowerShell, the copy step is instead:
   `Copy-Item -Recurse -Force ai-washing-transcripts\sp493\* ai-washing-research\sp493\`
4. Check it worked, from this repo's root:
   - `git status` shows **none** of those files;
   - `python sp493/full_coverage/verify_claims.py` prints `0 with a missing file`.

Rules for the private repo:
- Keep it private. Don't fork it, and don't copy its files into this repo.
- If you add transcripts there (for example database pulls), commit them in the private repo, never here.
- If Advik's laptop gets newer files later (for example MarketBeat once it unblocks), he pushes a new snapshot
  there and you `git pull` it and copy again.

Rules that never change (Claude Code already follows them; you follow them by hand too):
- No paywalls, logins we don't own, registration forms filled in by a bot, or getting around a site that blocks us
  (MarketBeat and Hershey's IR site block automated access right now: leave them blocked).
- No leaked, pirated or dubious copies. Never edit transcript text. Never delete a file: bad files go to quarantine.
- Don't commit transcript text from paid databases or third-party sites.
- Don't edit `filter_earnings_calls.py`, `sp493/sp493_pull.py` or `sp493/universe.csv`.

---

## Part A: things only a human can do

### A1. Send Prof. Schloetzer an update (first thing tonight, about 20 minutes)
- [x] Check with Advik whether the earlier email asking for a meeting ("next Friday at 4:15") went out. If it didn't,
      merge that request into this one.
- [ ] Edit the draft below (keep it honest: only claims that are true tonight), send it from your Georgetown email,
      and cc Advik.
- [ ] Attach or link: `sp493/coverage/full_transcript_validation.md` (coverage and audit report). Optionally attach
      a one-page coverage table: B9 makes it.

> **Subject:** AI-washing project: S&P 493 transcript collection essentially complete; next steps on validation
>
> Dear Professor Schloetzer,
>
> A quick update on the S&P 500 extension since our last note.
>
> **Corpus.** For the other 493 firms over 2021 Q1 to 2026 Q2 we now have a complete earnings call transcript for
> 10,477 of 10,569 eligible company-quarters (99.1%). Sources, in order of preference:
> - official company transcripts (1,192);
> - machine transcripts we produced from the companies' own call recordings (34, reported separately);
> - verbatim pages from open transcript sites: Motley Fool, ROIC, MarketBeat and stockanalysis.com.
>
> Most of the secondary text traces back to a single provider (Quartr), which we will record as a stratum.
>
> **Quality checks.**
> - We compared every ROIC and stockanalysis transcript paragraph by paragraph against its source page and
>   re-extracted the few that had dropped text.
> - We removed two pages that carried another company's call, and two pages whose text had visibly been rewritten
>   by an AI model.
> - Every decision is logged slot by slot.
>
> **One design choice we'd like your view on.** Loews (from 2022 Q4) and Kenvue (Q3 2025) held no live call and
> published written prepared remarks instead. We count those remarks as the quarter's call text and flag the 16 rows,
> so they can be dropped in a robustness check.
>
> **Gaps.** The 92 open quarters are concentrated in a few firms: Consolidated Edison (all 22 quarters; no open
> transcript exists anywhere), Vivmark Residential (13; only the company's own replays exist), T. Rowe Price,
> CRH and Zebra Technologies (7–8 each). We are trying the university's transcript databases and
> investor-relations requests.
>
> **Next.**
> - Run the AI-mention measure on the full corpus.
> - Add the word-based AI share you suggested as a robustness check.
> - Build the stratified 800–1,000-unit validation sample (period, source, firm, filter tier) with a short coding
>   guide for you and your undergraduate coder.
>
> We hope to have a draft sample and guide to you by [date].
>
> Would you have 30 minutes next week to go over the validation design? Friday at 4:15 would be ideal for us, but
> we are happy to work around your schedule.
>
> Best regards,
> Tanush [last name] and Advik Kashyap

Before sending:
- Re-check the numbers against `sp493/coverage/full_transcript_validation.md`; they move as transcription
  finishes.
- Fill in the [date] and your last name.

### A2. Find out what transcript databases Georgetown gives us (about 30 minutes)
- [ ] Check the Lauinger Library database A–Z list (and the business school library) for any of: S&P Capital IQ,
      FactSet (CallStreet), Refinitiv/LSEG Workspace (StreetEvents), Bloomberg terminal, AlphaSense, Seeking Alpha
      Premium (library seat), Nexis Uni (often carries Fair Disclosure Wire transcripts).
- [ ] If none is obvious, email a business librarian: "Do we have access to earnings call transcripts (Capital IQ /
      FactSet / StreetEvents / Bloomberg) for a student research project?"
- [ ] Write the answer at the bottom of this file (Notes) so Advik sees it.

### A3. If a database works, pull the missing transcripts (1–3 hours; the biggest win)
Priority order (from `manual_obtainment_queue.csv`, sorted by `priority_score`):
1. **ED / Consolidated Edison:** all 22 quarters, 2021 Q1 – 2026 Q2. This is the only firm with zero coverage.
2. **TROW** (8), **CRH** (7), **ZBRA** (7), **AES** (3), **WMB** 2021/2022/2025 Q4 (Analyst Day calls).
3. **KHC** 2021 Q4 and 2022 Q1: the **Q&A part** only (we have the prepared remarks).
4. Then everything else in the queue whose `action` says "company IR request" or "database".

For each transcript:
- [ ] Save it as PDF or text to `sp493/full_coverage/manual_inbox/<TICKER>/<TICKER>_<YYYY>_Q<q>_<source>.pdf`, for
      example `manual_inbox/ED/ED_2023_Q2_capitaliq.pdf`. Calendar quarter = the column in the queue file, not the
      fiscal quarter.
- [ ] Add a row to `sp493/full_coverage/manual_inbox/manual_log.csv` (create it the first time) with these columns:
      `ticker,calendar_year,calendar_quarter,call_date,source_name,how_obtained,file,obtained_by,obtained_on,notes`.
      Example: `ED,2023,2,2023-08-03,S&P Capital IQ,Georgetown library access,ED/ED_2023_Q2_capitaliq.pdf,Tanush,2026-11-05,full call incl. Q&A`.
- [ ] Check the database's terms: we may use the text for the study, but we **don't commit it to GitHub** (the
      inbox folder is git-excluded; see "Read this before Part B").

Then run **B1** to put them in the ledger.

### A4. Investor-relations requests for what the database lacks (about 30 minutes)
- [x] Have Claude Code draft the emails (**B8**), then send them yourself from your Georgetown address.
      Start with Con Edison IR, then T. Rowe Price, CRH, Zebra, AES.
- [ ] Log each email sent in the Notes section (company, date, address).

### A5. Hershey Q&A transcripts (10 minutes)
Hershey posts an official "Transcript of Q&A" for each quarter; their site blocks our scripts.
- [ ] In a browser, open https://hershey.gcs-web.com/events/event-details/hershey-company-first-quarter-earnings-conference-call-6
      and save the "Transcript of Q&A" PDF. Do the same for the Q2 2026 event, linked from the IR "Events" page.
- [ ] Save as `manual_inbox/HSY/HSY_2026_Q1_official_QA.pdf` and `HSY_2026_Q2_official_QA.pdf` and log them in
      `manual_log.csv` (source_name `Hershey IR (official)`). These are official, so they **can** be committed.

### A6. Download official call replays that need a browser (about 1 hour)
**VMRK (Vivmark Residential)** has 13 quarters where only the company's own replay exists, behind a web player.
- [ ] For each VMRK row in the queue with action "manual browser download", open `best_known_url`, start the replay,
      and save the audio **only if the page offers a download button or the file plays from a plain link**. If
      the page asks you to register, registering with your own real details is fine. Don't use download-grabber
      extensions or anything that breaks the player.
- [ ] Save to `manual_inbox/VMRK/VMRK_<YYYY>_Q<q>_replay.<mp3|mp4|m4a>`; log in `manual_log.csv`.
- [ ] Then run **B2** to transcribe them.

### A7. Decisions to make with Advik (15 minutes; write the answers in Notes)
- [ ] **AlphaStreet** (old-vers-news.alphastreet.com) appears to host the full Kraft Heinz Q&A. Approve it as a
      source? If yes, Claude Code checks its terms and robots.txt and vets it like the other sites (**B10**).
- [ ] **Four "requires_review" slots:**
  - DOC 2023 Q3: the only transcript is titled an "M&A announcement" call. Count it as the quarter's call?
  - GEN 2023 Q3: transcript attached to an IR event; needs a manual look.
  - PEG 2022 Q2 and RVTY 2024 Q3: garbled characters remain. Open each file, then decide whether it is still
    readable enough to count.
- [ ] Machine transcripts of company audio (34 so far) count as complete but are reported separately. OK for the
      paper?

### A8. Listen-check the machine transcripts (about 45 minutes)
We transcribed 34 official recordings with Whisper. A human spot check makes the methods section credible.
- [ ] Pick 5 at random from `sp493/full_coverage/raw/official_machine_transcript/`. The audio URL is in each
      file's header.
- [ ] For each, listen to 3 minutes (one stretch of prepared remarks and one of Q&A) while reading the text.
- [ ] Count clear word errors, wrong names and missing sentences, and write one line per file in Notes. Example:
      `AEP 2023 Q3, 0:10-3:10: 4 word errors, 1 name misspelt, nothing missing`.

### A9. Read-check a random sample of secondary transcripts (about 45 minutes)
- [x] Have Claude Code pick 15 random complete slots (**B11**). For each, open the canonical file and the source URL
      side by side and skim the opening, a middle chunk and the end.
- [ ] Note anything wrong: wrong company or quarter, missing Q&A, junk text, or AI-looking text. Two earlier
      problems were found exactly this way.

### A10. Housekeeping (10 minutes)
- [ ] Repo moved on GitHub:
      `git remote set-url origin https://github.com/tanushappapogu-max/ai-washing-research.git`
- [ ] With Advik: decide about the stray untracked files in his copy (`.venv_tmp_dummy`, `found.json`,
      `sp493/full_coverage/chunk4.json`, `chunk5.json`, `chunk6.json`). Don't delete without checking: move them to
      `archive/` if unsure.

### A11. Methods write-up (1–2 hours, can run alongside B jobs)
Draft the "Data" section of the paper in `sp493/docs/DATA_SECTION_DRAFT.md`, using the ledger files. Cover:
- [ ] The sample: 493 firms × 22 quarters, eligibility (pre-IPO, not yet public, firms that hold no call).
- [ ] The source hierarchy (official > official audio transcribed by machine > secondary verbatim), and the fact
      that most secondary text comes from Quartr.
- [ ] The prepared-remarks rule (Loews, Kenvue; 16 flagged rows).
- [ ] Quality checks: source-page audits, wrong-company and AI-processed pages removed, encoding repairs.
- [ ] Coverage table by year and by source (B9 makes it), and what is still missing and why.

---

## Part B: things Claude Code can do (paste each prompt)

Run each from the repo root in Claude Code. After **each** prompt that changes data, also paste:

> Rebuild and validate: run reconcile_results.py, encoding_repair.py, build_final_ledger.py, verify_claims.py,
> integrity_check.py, mojibake_scan.py (all in sp493/full_coverage/), `python -m unittest discover -s tests`, and
> check the ledger invariants: 10,846 unique rows, no complete row pointing at a missing, quarantined or rejected
> file, and the search log matching the open slots. Then commit with a clear message and push to
> sp493-full-coverage. Don't force-push.

### B1. Ingest manually obtained transcripts (after A3/A5/A6)
> Read docs/README_TANUSH.md and docs/TASK.md. Write sp493/full_coverage/ingest_manual.py. It reads
> sp493/full_coverage/manual_inbox/manual_log.csv and, for each row:
> - extracts the text of the PDF/text file, wording unmodified;
> - writes it to the right raw folder with the standard header (official_text for company documents,
>   secondary_verbatim for database transcripts), never overwriting a file;
> - checks the call date maps to the logged calendar quarter (sp493_pull.calendar_quarter), the company is named,
>   and the opening and Q&A are present;
> - updates results/<TICKER>.json with history and appends to recovery_log.csv.
>
> Source-tier rules:
> - database transcripts are secondary_verbatim;
> - Hershey Q&A PDFs plus the prepared remarks we already have make the HSY 2026 Q1/Q2 slots complete;
> - a Q&A-only file plus prepared remarks may be combined into one new file only by concatenating both texts
>   unchanged, under headers naming each source.
>
> Keep database text out of git. Then rebuild and validate.

### B2. Transcribe newly saved replays (after A6)
> Transcribe the official replays saved under sp493/full_coverage/manual_inbox/*/ (audio files) with the existing
> transcribe_audio.py settings (faster-whisper small.en, CPU int8, VAD). Apply the same machine-transcript standard:
> - at least 20 minutes long;
> - coverage of at least 0.90;
> - 90–220 words per minute;
> - company named;
> - Q&A present;
> - no repetition loops.
>
> Label them official_machine_transcript, then update the results and the ledger.

### B3. MarketBeat retry and audit (only if MarketBeat stops blocking)
> Check whether MarketBeat still blocks us with ONE polite request using fetch_tools.polite_get. If it returns 403
> or a challenge page, stop and tell me; do not try to get around it. If it returns 200:
> - run `sweep_secondary.py --source marketbeat` for the open slots;
> - then run `audit_secondary.py --host marketbeat.com` (sample one per firm first, then all files if any defects
>   show up).
>
> Fix defects the same way as the SYK ROIC case, then rebuild and validate.

### B4. Run the AI-washing measure on the full corpus (the main research step; needs the secondary folder)
> Read README.md, sp493/docs/ISEF_RESEARCH_PLAN_AND_AI_STATEMENT.md, docs/METHODS_FACTS.md and filter_earnings_calls.py
> (do not edit it). The filter has only been run on the 2,380 Fool transcripts (sp493/earnings_calls_ai_only/).
> Run the same classifier, unchanged, over every complete canonical transcript in
> sp493/coverage/full_transcript_coverage.csv, using the encoding-repaired copy where the ledger names one. Write
> per-call and per-sentence outputs to a new sp493/analysis_full/ folder with the same columns as the Mag 7 outputs.
> Record the source tier and the prepared-remarks flag for each call. Report:
> - the AI-mention share by quarter, pre vs post ChatGPT (2022-11-30);
> - the same by source tier, with and without the prepared-remarks rows.
>
> Commit code and aggregate outputs only (no third-party transcript text).

### B5. Word-based AI share (Prof. Schloetzer's robustness check)
> Using the B4 outputs, compute a word-based AI share per call (AI-related words ÷ total words, using the
> classifier's core-term list) alongside the existing sentence-based measure. Include Amazon back in the Mag 7
> pooled series as he suggested.
>
> Produce:
> - a table and a figure comparing the two measures by quarter (pre/post ChatGPT);
> - a short markdown note on where they disagree.
>
> Put everything in sp493/analysis_full/.

### B6. Build the stratified validation sample for the human coders
> Build an 800–1,000-unit stratified validation sample for Prof. Schloetzer and an undergraduate coder, from the
> B4 sentence-level output.
>
> Strata:
> - period (pre/post 2022-11-30);
> - transcript source tier (official / machine / Fool / Quartr-derived secondary);
> - firm (cap per firm);
> - filter tier (core hit / weak hit / borderline / no hit, including a random sample of no-hit sentences so we
>   can estimate recall).
>
> Coders must be blind to which keyword fired and to the filter tier. Write two files:
> - sp493/validation/sample.csv: unit id, transcript, sentence, one sentence of context either side, and blank
>   label columns for coder 1 and coder 2;
> - sp493/validation/sample_key.csv: the hidden strata and filter outputs.
>
> Also write sp493/validation/CODING_GUIDE.md, a 2-page guide with definitions, 10 worked examples and edge cases,
> based on ANNOTATION_CODEBOOK.md. Document the sampling weights so precision and recall can be reweighted to the
> population.

### B7. Agreement and scoring script (so results are ready when coding comes back)
> Write sp493/validation/score.py. It reads the two coders' labels and computes:
> - Cohen's kappa;
> - precision and recall by stratum, with confidence intervals and the sampling weights from B6;
> - a corrected AI share.
>
> Add a unit test with a small fake label file.

### B8. Draft the investor-relations request emails
> From sp493/coverage/manual_obtainment_queue.csv, draft one short, polite email per company whose action is
> "company IR request". Say who we are (Georgetown student research, faculty advisor Prof. Jason Schloetzer), list
> the exact quarters and call dates, ask for a transcript or replay, and say what it is for. Look up each company's
> IR contact email from its official IR site. Save them to sp493/coverage/ir_request_drafts.md. Don't send anything.

### B9. Coverage table and figures for the professor update
> From full_transcript_coverage.csv, make:
> 1. a one-page coverage table: complete / open by year, and by source tier;
> 2. a stacked bar chart of the source mix by quarter;
> 3. a list of the remaining 92 open slots, grouped by reason.
>
> Save to sp493/coverage/summary_for_prof.md plus PNGs in sp493/coverage/figures/.

### B10. Vet AlphaStreet (only if A7 approved it)
> Check alphastreet.com's terms of use and robots.txt. If automated access to the transcript pages is allowed
> without login, write an extractor, validate it word-for-word on 2 pages against a known transcript, then fetch
> only the KHC 2021 Q4 and 2022 Q1 Q&A transcripts at 5 s or more per request. Combine each with the prepared
> remarks already on file (verbatim concatenation with source headers). Update the results and rebuild. If the
> terms forbid it, log that and stop.

### B11. Random read-check sample (for A9)
> Pick 15 random complete slots from full_transcript_coverage.csv, stratified across sources (Fool, ROIC,
> MarketBeat, stockanalysis, official, machine). List ticker, quarter, canonical file and source URL in
> sp493/coverage/readcheck_sample.md, with empty columns for Tanush's findings.

### B12. Keep the docs current (end of the night)
> Update docs/README_TANUSH.md and sp493/docs/ISEF_RESEARCH_PLAN_AND_AI_STATEMENT.md with the current numbers from the ledger
> and anything done tonight (B1–B11). Then tick the finished items in TASK.md and push.

---

## Suggested order for tonight

1. A1 (email) → A2 (database check) → A5 (Hershey, 10 min) → A10 (housekeeping).
2. Start **B4** in Claude Code (long run). While it runs: A3 (database pulls) or A4 + B8 (IR emails).
3. B1 for whatever you pulled; then A7 decisions with Advik; B5 → B6 → B7.
4. A6 + B2 (VMRK replays) and A8/A9 (spot checks) if time is left.
5. B12, push.

## Notes (write here)

- 2026-11-08: akashyap-0's GitHub account is gone, so both old repos 404 (they were not private). New private repos are
  `tanushappapogu-max/ai-washing-research` (main and sp493-full-coverage pushed from Tanush's laptop, full history) and
  `tanushappapogu-max/ai-washing-transcripts` (empty, for Advik to push the third-party text). Advik is not added yet:
  waiting on his new GitHub username.
- Transcript repo access (2026-11-07): GitHub account `tanushappapogu-max` gets "not found" for
  `tanushappapogu-max/ai-washing-transcripts`, and no invite is pending. Advik: please re-send the invite, or share the zip.
  Also: both repos return 404 without a login, so they are private. "This repo is public" above is out of date.
- A1: Advik's Nov 4 email asking for Fri Nov 13, 4:15 pm ET went out. Jason replied (coders yes) but didn't confirm
  the time. A re-checked draft that asks again is in `sp493/coverage/prof_update_draft.md`. Not sent yet.
- Database access: not checked yet (A2).
- IR emails: 18 drafts are in Tanush's Gmail drafts (not sent). 12 have a verified or listed IR address. T. Rowe
  Price, CRH, Kraft Heinz, Boston Scientific, EchoStar and Erie only take contact forms or hide the address, so those
  drafts have no recipient. Earlier note: none sent yet. 18 drafts in `sp493/coverage/ir_request_drafts.md`. Addresses verified for ED, AES and
  WMB; the others are marked "[fill in]".
- A7 decisions: pending. Recommendations, for Tanush and Advik to confirm:
  - AlphaStreet: no for now. Its transcript host doesn't respond (2026-11-08), it covers only KHC 2021 Q4/2022 Q1 Q&A,
    and KHC IR has been asked.
  - DOC 2023 Q3: count it if the "M&A announcement" call also covers Q3 results; otherwise mark not_applicable.
  - GEN 2023 Q3: the IR event feed lists an attached transcript, so fetch it (official source) and count it.
  - PEG 2022 Q2 and RVTY 2024 Q3: count them. Only 2 and 1 damaged characters remain in 9,672 and 10,253 words.
  - Machine transcripts: count them as complete, report them separately, and add a robustness check without them.
- A8 listen-check results: pending.
- A9 read-check findings: pending (human). Automated pre-check of the 7 files on this laptop (2026-11-08): all name the
  right company and year. BA 2026 Q1 official has 49 garbled characters (check that the repaired copy is used), and WMB
  2022 Q3 official has no Q&A detected (check whether the file holds the Q&A). The 8 secondary files are in the private
  repo. The sample is in `sp493/coverage/readcheck_sample.md`.
- Where I stopped (Tanush's laptop, 2026-11-07):
  - B4/B5: partial. Ran on the 4,898 transcripts on this laptop. Run these again after copying the private repo in:
    `python sp493/analysis_full/run_measure.py && python sp493/analysis_full/summarize.py`.
  - B6: code and coding guide done. Final run after the copy: `python sp493/validation/build_sample.py`.
  - B7, B8, B9, B11: done.
  - A1 and A11: drafts only.
  - B1–B3 and B10: waiting on Part A items or decisions.
  - B12: README_TANUSH updated (ISEF plan left alone on purpose).
