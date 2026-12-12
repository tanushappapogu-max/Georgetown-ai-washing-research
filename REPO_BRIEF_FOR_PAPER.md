# Repo brief for the paper: AI talk on earnings calls, Mag 7 and S&P 493

Audit of the `ai-washing-research` repository (local folder `gtown_research`), branch `main`, commit `11dedcd5` (2026-11-12). First written 2026-11-10 at commit `1305342f` of branch `sp493-full-coverage`; revised 2026-11-14 to (a) cover the whole earnings-call study, with the Mag 7 results set beside the S&P 493 results, (b) bring every S&P 493 number up to current `main`, and (c) add what `main` gained after Nov 10: 21 recovered transcripts, a page-furniture fix in the measure, two sets of meeting figures with timing results, and a tokenizer for a planned classifier. Written for a reader who cannot see the repo and needs to draft a replicable Data and Methods section.

## Key facts

```
 1. ONE STUDY, TWO SAMPLES  Same frozen keyword filter (filter_earnings_calls.py) applied to (a) the Mag 7 and
                (b) the other 493 S&P 500 firms. The Mag 7 work came first (Sept-Oct 2026); the 493 followed (Oct 28 on).
 2. MAG 7       7 firms x 19 calendar quarters (2021 Q4 - 2026 Q2) = 133 calls, all on file. 106 calls from 6 firms
                are sentence-comparable (Amazon's Whisper transcripts and 8 caption files are not) and carry the headline.
 3. S&P 493     493 firms (S&P 500 per a Wikipedia revision fetched 2026-10-28, minus the Mag 7), 2021 Q1 - 2026 Q2
                (22 quarters). 10,846 firm-quarters; 10,536 eligible; 10,509 complete transcripts (99.7%);
                10,491 measured (18 Bio-Techne files parse to nothing); 487 firms.
 4. SOURCES     Mag 7: company IR text 62 calls, Motley Fool 29, YouTube captions 22, Whisper of IR audio 19, archive 1.
                S&P 493: Motley Fool 3,661 | ROIC 2,841 | MarketBeat 2,516 | stockanalysis 128 | other sites 125 |
                company text 1,193 | machine transcripts of company audio 45.
 5. PRE/POST    Mag 7: by calendar quarter (post = 2022 Q4 on). S&P 493: by call date (post = on or after 2022-11-30).
 6. MEASURE     A sentence is "AI" if it has a core term OR only weak terms (bare "model", "agent", "algorithm", ...).
                Share = AI sentences / all sentences in the call; groups are unweighted means over calls.
 7. HEADLINE    AI sentence share, pre -> post ChatGPT:
                  Mag 7 (106 calls)        6.05%  -> 20.79%  (+14.74 pts; firm-bootstrap 95% CI 10.45-17.78)   x3.4
                  S&P 493 tech (72 firms)  1.293% ->  6.573% (+5.28; CI 4.45-6.21)                             x5.1
                  S&P 493 non-tech (415)   0.646% ->  1.356% (+0.71; CI 0.59-0.83)                             x2.1
                  S&P 493 all (487)        0.7416% -> 2.1276% (+1.386; CI 1.176-1.622)                         x2.9
 8. CORE ONLY   Mag 7 4.00% -> 15.32% (x3.8) | S&P 493 0.134% -> 1.336% (x9.97) | tech x11.2 | non-tech x8.6.
    WORD BASED  Mag 7 0.380% -> 1.359% (x3.6) | S&P 493 0.0114% -> 0.1045% (x9.15).
 9. WEAK TERMS  Share of AI sentences that are weak-only, pre-ChatGPT: Mag 7 35% (252 of 713), S&P 493 79.4%
                (8,900 of 11,216; 85.6% in non-tech). Whole Mag 7 corpus: 2,788 weak-only of 10,382 AI units.
10. TREND       Mag 7: jump in 2023, level since 2024 (core share 16.6% in 2024, 15.8% in 2025, 15.3% in 2026 H1).
                S&P 493: jump in early 2023, flat through 2024, second rise in 2025; 2026 Q2 slightly below 2026 Q1.
11. DIFFUSION   S&P 493 non-tech calls with >=3 core AI sentences ("real AI discussion"): 4.4% before ChatGPT,
                47.7% in 2026. With >=1: 18.6% -> 67.5%. Tech (>=3): 27.3% -> 95.8%.
    TIMING      Repo figures put the Mag 7 ahead of S&P 493 non-tech by ~2 years (halfway points: 2023 Q1 vs 2025 Q2)
                or ~3 years (level lags), depending on the construction. Descriptive; no intervals.
12. TOPICS      Generative wording peaks in 2023 (Mag 7 19.7% of AI units in 2023 Q2; S&P 493 21.2% of core AI units
                in 2023 Q3) and fades to ~1% by 2026 Q2; agent wording passes it in 2025 Q1 in both samples.
13. VALIDATION  Nothing has been human-coded in either sample. S&P 493: 900-sentence stratified sample drawn, scoring
                code written. Mag 7: 150-row review sheet blank; one 40-sentence spot check (33 of 40 clearly AI).
14. DEFECTS     Found in this audit and still open on main: 251 MarketBeat files mis-parsed (94 lose >half their
                text); "NIM" (net interest margin) counted as a core AI term in banks; Quartr provenance documented
                for 34% of non-Fool text. Fixed on main since Nov 10: FactSet/vendor page furniture in official files.
15. NOT IN THIS BRIEF  By request: the legacy 10-K/8-K study, and Mag 7-only analyses the S&P 493 has not reached
                (FinBERT tone, opportunity/risk classifier, agent-launch and model-release alignment). No financial
                outcome data exists for either sample.
```

## How to read this brief

- **Every number has a source in square brackets.** `[path/to/file]` means it was read from that repo file. `[ran: …]` means a command or a throwaway script was run on the named files and the number is what it printed. Paths are relative to the repo root.
- **EXPLORATORY** marks numbers computed for this brief that no repo script produces. They are correct for the data as it stands but have not been reviewed by the authors. A paper that uses one needs the analysis added to the repo.
- **UNVERIFIED** marks a claim that could not be checked, with the reason.
- **Conflicts** between documents are stated where they arise, with which value the code produces.
- **Which corpus a number is from.** S&P 493 numbers are from current `main` (10,491 measured calls, after the Nov 11 page-furniture fix) unless a line says "Nov 10 corpus", which means the 10,470 calls as measured on Nov 9–10, before 21 transcripts were added and before the fix. Sentence-level exploratory counts made for this brief (core-term triggers, legacy vocabulary, "NIM") are on the Nov 10 corpus, because 18 of the 21 recovered transcripts are not on the audit machine.
- **Branches.** `main` is what is described. Two other branches hold work that is not on `main`: `sp493-full-coverage` and `graphs-nov13` (an earlier meeting-figure script, `meeting_figures.py`, and an Obsidian vault). Where a result exists only there, the text says so.
- Nothing in the repo was modified except this file. Scratch scripts live outside the repo.
- "Sentence" and "unit" mean the same thing except for caption-format files (§5.4).
- Mag 7 and S&P 493 material sit side by side in §1–§9. §10 holds Mag 7 reference detail that is too long for the main flow. §14 is the only place with opinions. The checklist of emailed numbers is at the end.

**Contents:** Study overview · 0 Snapshot · 1 Samples · 2 Period and grid · 3 Sources and collection · 4 Integrity, ledger, quarantine · 5 Text processing · 6 Dictionary and filter · 7 Measures · 8 Results · 9 Validation · 10 Mag 7 reference detail · 11 What is left out · 12 External data · 13 Reproducibility · 14 Gaps, risks, honest read · 15 Appendix · Checklist of emailed numbers

---

## Study overview: how the two samples relate

**Timeline** [git log; sp493/AUDIT_LOG.md; README_TANUSH.md]

| When | What |
|---|---|
| Before Sept 2026 | SEC-filing study (10-K Item 1A, 8-K) of 25 firms. Superseded; in `archive/`. Not covered here (§11) |
| 2026-09-30 | `filter_earnings_calls.py` written and frozen: the AI dictionary, built on Mag 7 transcripts |
| Sept 30 – Oct 8 | Mag 7 study: 105 calls (2022 Q4 – 2026 Q2), extended to 116 with official IR transcripts, then to 133 by adding 17 pre-ChatGPT calls; canonical dataset; time series, topics, tone; first write-up for Prof. Schloetzer |
| Oct 25–28 | Prof. Schloetzer asks for a human-coded validation sample, a word-based share, a check for older AI vocabulary, and extension to the S&P 493 |
| Oct 28 – Nov 3 | S&P 493, stage 1: Motley Fool transcripts only (2,380 calls) |
| Nov 3 – Nov 10 | S&P 493, stage 2: full coverage from company IR sites, ROIC, MarketBeat and others; ledger and audits |
| Nov 7 – Nov 12 | The filter run on every S&P 493 transcript; word-based share; validation sample drawn; page-furniture fix (Nov 11); two sets of meeting figures (diffusion, lags vs the Mag 7, generative vs agents, sectors); tokenizer for a planned classifier |
| Nov 13 | Meeting with Prof. Schloetzer (nothing in the repo records its outcome) |

**What exists for each sample.** This table fixes the scope of the brief: a Mag 7 result is included only where the S&P 493 has the same kind of result.

| Analysis | Mag 7 | S&P 493 | In this brief |
|---|---|---|---|
| Corpus with documented sources | Yes (133 calls) | Yes (10,509 calls) | §1–§4 |
| AI sentence share, pre/post and by quarter | Yes | Yes | §8.1, §8.7 |
| Core-only share | Yes | Yes | §8.5 |
| Word-based share | Yes (computed inside the S&P 493 scripts) | Yes | §8.5 |
| Weak-only breakdown | Yes | Yes | §6.10, §8.6 |
| By firm | Yes (7 firms) | Within-firm changes; by sector | §8.2, §8.4 |
| Older-vocabulary check | Yes | Half of the firms, Fool only (repo); full corpus (exploratory) | §6.7 |
| Topic mix: generative vs agents | Yes (all AI units) | Yes (core AI units) | §8.9 |
| Diffusion (share of firms mentioning AI) | Not meaningful with 7 firms | Yes | §8.8 |
| Timing / lag between the samples | Yes (as the leader series) | Yes | §8.14 |
| Human validation | Sample sheet blank; 40-sentence spot check | Sample drawn, not coded | §9 |
| FinBERT tone; tone vs 10-K baseline | Yes | **No** | Left out (§11) |
| Opportunity / risk classifier | Yes (exploratory) | **No** | Left out (§11) |
| Agent talk vs agent launches; model-release alignment | Yes | **No** | Left out (§11) |
| Financial outcomes | No | No | §12 |

**The three comparability caveats that apply to every Mag 7 vs S&P 493 table** (details in §2.3, §5, §10.9):

1. **Different window.** Mag 7 starts 2021 Q4 (4 pre-ChatGPT quarters); S&P 493 starts 2021 Q1 (7).
2. **Different pre/post rule.** Mag 7 splits by calendar quarter; S&P 493 by call date. The rules differ for 16 S&P 493 calls (§2.3).
3. **Different parsers and exclusions.** Mag 7 files go through firm-specific parsers, and bare "model" is switched off as a weak term for Tesla and Apple. S&P 493 files go through the Fool, FactSet or generic reader, and bare "model" is on for every firm. 12 of the 23 Mag 7 pre-ChatGPT calls in the headline come from a folder whose approval status the repo's documents disagree on (§10.1).

---

## 0. Snapshot

| Item | Value | Source |
|---|---|---|
| Repo root on the audit machine | `C:\Users\advik\Downloads\gtown_research` (the prompt calls it `ai-washing-research`; that is the GitHub repo name) | [ran: pwd, git remote -v] |
| Branch | `main` (tracks `origin/main`). Other branches: `sp493-full-coverage` at `81b4b9b3` and `origin/graphs-nov13` at `8d1f6076`, which hold an earlier meeting-figure script and an Obsidian vault that are **not on `main`** | [ran: git branch -a -vv] |
| Latest commit | `11dedcd5fa0b6e8cb2344684ab008c340cf1ca97`, 2026-11-12 19:04:12 −0500 ("graphs", Tanush Appapogu) | [ran: git log -1] |
| Remote | `origin https://github.com/tanushappapogu-max/ai-washing-research.git` | [ran: git remote -v] |
| Untracked files | `.venv_tmp_dummy`, `found.json`, `sp493/full_coverage/chunk4.json`, `chunk5.json`, `chunk6.json` and this brief (`REPO_BRIEF_FOR_PAPER.md`); nothing else in the repo was changed | [ran: git status --short] |
| Audit dates | 2026-11-10 (first pass, commit `1305342f`); 2026-11-14 (this revision, `main` at `11dedcd5`) | |

### 0.1 `git log --oneline -30`

```
11dedcd5 graphs
6bb45cba sp493: figure set for the Nov 13 meeting (two waves, ripple, sector diffusion, sector-topic map, vocabulary relay, who talks AI, source check)
d3f73160 tokenizer v2
5f78f8a1 tokenizer
6e72330f recover 21 more transcripts, mark 33 no-call quarters, warmer coding guide (coverage 99.7%)
c1a46632 Merge Advik's classifier pipeline (origin/sp493-full-coverage) with the 2026-11-10 recovery
d5eaebd4 sp493: recover 21 more transcripts, mark 33 no-call quarters, warmer coding guide (coverage 99.7%)
1305342f sp493/classifier: use sentence-transformers 6.x embedding-dimension API (mpnet smoke test passed)
5953d6fd sp493/classifier: README, data contract, methods draft, pending classifier-vs-keyword summary
a7a81854 sp493/classifier: CPU classifier robustness-check pipeline (labels, features, grouped nested CV, gated corpus scoring) + tests
394cd0e9 sp493: one-page brief for the Nov 13 call, with the split by GICS sector
e0fab2eb sp493: AI measure on all 10,470 transcripts, source-agreement test, coder sample fixes, recheck of the 81 open slots
fb4368ca Merge branch 'sp493-full-coverage' into main
04f6846d transcirpts we still need
02933d41 Move to the new repo; TASK.md progress notes; IR email addresses
7a0a71f6 sp493: AI measure on the transcripts on hand, validation sample tools, prof update
6c85610a sp493: machine transcripts of official AEP (6) and ZBRA (5) call recordings (unresolved 92 -> 81)
560051c2 TASK.md: how to get the transcript text from the private ai-washing-transcripts repo
9181dc8d Add TASK.md: Tanush's task list for tonight (human tasks, Claude Code prompts, professor update draft)
b6bb239b sp493: confirm no-call slots, WMB Analyst Day, HSY/KHC Q&A (unresolved 99 -> 92)
bcb74caf sp493: count Loews prepared remarks as call text (researcher decision), unresolved 115 -> 99
e00d1049 sp493 recovery: rescan of open slots (unresolved 148 -> 115)
96a39d33 sp493 recovery: former-name and abbreviation matching, wider Q&A/opening patterns, status decisions
b6a63c8e README_TANUSH: update coverage to 10,424/10,572 (148 open), MarketBeat block, audit results
ee950e06 sp493 recovery phases 2-3: sweep complete, audits, rebuilt ledger (unresolved 806 -> 148)
f6bddcbc sp493 recovery: stricter opening/LLM-text screens, host back-off on 403/429, full search trail for open slots
92bb8fe6 Merge pull request #6 from akashyap-0/sp493-full-coverage
f1b24a68 Add README_TANUSH.md: project status handoff for Tanush (S&P 493 coverage, files, rules, how to rebuild, next steps)
44d18b3c sp493 recovery checkpoint (paused): secondary sweep through firm 80/167, 9 machine transcripts
11469336 Merge pull request #5 from akashyap-0/sp493-full-coverage
```

**Branch note.** After `1305342f` the history split. `main` continued with the recovery, the tokenizer, the page-furniture fix and two figure sets (commits above). The branch `sp493-full-coverage` instead received `0176f4f2`, `f099976d`, `81b4b9b3` (a script `sp493/analysis_full/meeting_figures.py` and an Obsidian vault `sp493/obsidian_meeting/`), and `origin/graphs-nov13` adds the `figures_nov13` set on top of that. Those three commits are not merged into `main`. One file on `main` (`sp493/figures_nov13/make_figures.py`) imports `meeting_figures.py` and so cannot run from `main` alone.

### 0.2 Top-level tree (depth 3; data folders collapsed with file counts)

Legend: **[493]** S&P 493, current. **[M7]** Mag 7 earnings-call study (complete, written up). **[SEC]** legacy 10-K / 8-K study. **[local]** git-ignored, exists only on this machine. File counts are totals under the folder [ran: scratch tree script].

```
sp493/                                  [493] 16,665 files
  universe.csv, universe.sha256, ENVIRONMENT.txt     the 493 firms; hash; pinned versions
  sp493_pull.py                                      Fool-only pull (universe, discover, download, filter, report)
  SEARCH_AND_PULL_METHOD.md, AUDIT_LOG.md, ADVIK_DATA.md, FULL_COVERAGE_PROMPT.md,
  DATA_SECTION_DRAFT.md, ISEF_RESEARCH_PLAN_AND_AI_STATEMENT.md
  acquisition/            2      per-request fetch logs for the Fool pull (half1/half2 .jsonl)
  earnings_calls/         2,380  Fool "Tier A" verbatim transcripts, 2021 Q4 on (270 firm folders)
  earnings_calls_fool_llm/ 1,802 Fool "Tier B" LLM-layout pages (never counted as transcripts)
  earnings_calls_ai_only/ 2,382  filter output for the 2,380 Tier A files + 2 stats JSON (superseded by analysis_full/)
  full_coverage/          10,011 the full-coverage collection (Nov 3–9)
    results/              493    one JSON search/outcome log per firm
    raw/official_text/               1,273  company IR transcripts                       (in git)
    raw/official_machine_transcript/ 45     faster-whisper transcripts of official audio  (in git)
    raw/secondary_verbatim/          5,780  MarketBeat / ROIC / stockanalysis / other     [local]
    raw_encoding_repaired/           1,006  repaired copies of files with garbled characters [local]
    quarantine/                      67     rejected files, kept with a reason            [local]
    fool_2021/                       1,321  Fool Tier A for 2021 Q1–Q3 (1,307 transcripts) + coverage/acquisition logs
    *.py (17 scripts), integrity_dispositions.csv, integrity_exceptions.csv,
    rejected_source_urls.csv, first_public_evidence.csv
    (manual_inbox/ is named in TASK.md but does not exist)
  coverage/               43     THE LEDGER (full_transcript_coverage.csv), audits, queues, logs, prof drafts,
                                 brief_nov13.html, figures/source_mix_by_quarter.png
  analysis_full/          19     the AI measure on the whole corpus: run_measure.py, summarize.py, brief_numbers.py,
                                 source_agreement.py, make_figures.py, call_measures.csv, summary_*.csv, brief_numbers.json
                                 (sentences.csv.gz is git-ignored and NOT on this machine)
  validation/             5      build_sample.py, score.py, CODING_GUIDE.md, sample_key.csv, strata_population.csv
                                 (sample.csv, the file coders see, is git-ignored and NOT on this machine)
  classifier/             12     embedding + logistic-regression robustness check; code only, results/ is empty
  figures/                11     nine meeting figures (fig01-fig09), figure_numbers.json, TALKING_POINTS.md      (new, Nov 12)
  figures_nov13/          21     second meeting figure set (00-07), PDF, data/*.csv, SPEAKER_NOTES.md, script      (new, Nov 12)
  model/                  8      BPE tokenizer for a planned classifier: tokenizer.py, check_tokenizer.py, out/, figures/ (new, Nov 10-12)

filter_earnings_calls.py                [M7][493] THE AI DICTIONARY AND FILTER (frozen; hash-checked)
build_earnings_call_canonical.py        [M7] builds earnings_calls_canonical/
earnings_call_scope.py, EARNINGS_CALL_SCOPE.md   [M7] frozen scope ("Gate 1")
earnings_calls/                 125     [M7] raw transcripts, 7 firm folders (116 transcripts) + logs
earnings_calls_pre2022_extra/   18      [M7] 17 pre-ChatGPT calls from unapproved sources + README
earnings_calls_ai_only/         109     [M7] filter output for the base 105 calls, FILTER_METHOD.md, _stats.json, _validation.json
earnings_calls_canonical/       13      [M7] canonical sentence/passage/call tables, Gate 4 validation
earnings_calls_canonical_extended/ 5    [M7] same tables for all 133 calls
analysis_calls/                 45      [M7] scripts 01–10, out/, out_extended/, out_vernacular/
figures_calls/ (7), figures_calls_extended/ (14)   [M7] figures
obsidian_vault/                 31      [M7] topic/company notes generated by analysis_calls/06_obsidian_vault.py

archive/                        44      [SEC] superseded SEC pipeline, one-off scripts, old docs, old sp493 working files
export/                         170     [SEC] outputs of the SEC study (git-tracked)
derived/                        6       [SEC][local] passage datasets and LLM annotation outputs
output/risk_factor_text/        277     [SEC][local] AI risk-factor passages per 10-K
blind_annotation/               47      [SEC] blinded LLM annotation run
ANNOTATION_CODEBOOK.md, annotation_prompt.md, label_schema.py, llm_annotate.py   [SEC] label schema and LLM labeller

cache/                          12,409  [local] every downloaded original
  sp493_sources/fool/ (3,835), pages/ (7,558), sec/ (493), sitemaps/ (70), audio/ (46)
  filing_html/ (282), company_facts/ (50), earnings_call_sources/ (11), tmp_* scratch
tests/                          6       test_pipeline.py [SEC], test_validation_score.py, test_classifier.py, test_run_measure.py,
                                        test_tokenizer.py, test_check_tokenizer.py [493]
requirements.txt, README.md, README_TANUSH.md, TASK.md, METHODS_FACTS.md, PROJECT_EXPLAINED_SIMPLE.md
credentials.json                        [local] Google OAuth client file for the legacy Drive upload (not read)
```

### 0.3 Every README, task file, codebook and methods note

| File | One-line summary |
|---|---|
| `README.md` | Repo front page; still describes the project as the Mag 7 study (133 expected calls) with `sp493/` as an extension. |
| `README_TANUSH.md` | Hand-off note (2026-11-04, updated 11-05 and 11-07): where the S&P 493 work stands, rules, how to rebuild. **Coverage numbers in it are stale** (10,424/10,572). Its first section is the clearest short statement of how the Mag 7 study and the S&P 493 extension relate. |
| `TASK.md` | Task list of 2026-11-05 with human tasks (A1–A11), Claude Code prompts (B1–B12), and dated progress notes through 2026-11-08. |
| `EARNINGS_CALL_SCOPE.md` | Frozen Mag 7 scope ("Gate 1", 2026-10-06, "pending approval"): unit of analysis, denominators, what may not be claimed. §1 still says S&P 500 expansion is out of scope. |
| `METHODS_FACTS.md` | 110 KB fact sheet for the Mag 7 methods write-up. |
| `PROJECT_EXPLAINED_SIMPLE.md` | Plain-language overview of the whole project as of late September 2026. |
| `ANNOTATION_CODEBOOK.md` | Human-coder codebook for the SEC passage labels (generated from `label_schema.py`). |
| `annotation_prompt.md` | Blinded LLM annotation prompt v1.0.0 for the SEC passages. |
| `analysis_calls/MEETING_SUMMARY.md` | Summary of Mag 7 results prepared for a meeting with Prof. Schloetzer. |
| `analysis_calls/out_vernacular/SUMMARY.md` | Results of the "old vernacular" check (half-1 Fool calls + Mag 7). |
| `earnings_calls/ACQUISITION_LOG.md`, `ACQUISITION_LOG_GATE4_ERRATUM.md`, `INDEX.md` | How each Mag 7 transcript was obtained; index of the Mag 7 raw files. |
| `earnings_calls_ai_only/FILTER_METHOD.md`, `INDEX.md` | The filter's rules in prose with its Mag 7 QA checks; per-file AI counts. |
| `earnings_calls_canonical/README.md`, `data_dictionary.md`, `GATE4_VALIDATION_REPORT.md` | Canonical Mag 7 dataset description, column dictionary, and structural validation report. |
| `earnings_calls_pre2022_extra/README.md` | Why 17 pre-ChatGPT Mag 7 calls sit in a separate, unapproved folder. |
| `blind_annotation/STATUS.md`, `codebook.txt`, `codebook_v1.1_amendment.txt` | Status and codebooks of the blinded LLM annotation of SEC passages. |
| `archive/README.md`, `archive/docs/*`, `archive/sec_pipeline/*.md` | See §11.6. |
| `sp493/SEARCH_AND_PULL_METHOD.md` | The Fool-only collection method (2026-10-28): universe, window, fiscal mapping, Tier A/B, file layout. **Written before the full-coverage expansion**; window and source rules in it are superseded (see §3). |
| `sp493/AUDIT_LOG.md` | Log of the 2026-10-28/29 session: bugs found and fixed in the Fool pull; first old-vernacular results. |
| `sp493/ADVIK_DATA.md` | Step-by-step instructions for running the Fool pull on the second laptop (half 2). |
| `sp493/FULL_COVERAGE_PROMPT.md` | The verbatim task prompt and decisions (2026-11-03) for the multi-agent full-coverage collection. |
| `sp493/DATA_SECTION_DRAFT.md` | First draft of the paper's Data section, updated Nov 10 to the current ledger (10,509 of 10,536). |
| `sp493/ISEF_RESEARCH_PLAN_AND_AI_STATEMENT.md` | Science-fair research plan and AI-use statement; numbers stale (8,809/10,572). |
| `sp493/ENVIRONMENT.txt` | Pinned Python/nltk/bs4 versions, filter SHA-256, Wikipedia revision id, universe SHA-256. |
| `sp493/analysis_full/WORD_VS_SENTENCE.md` | Note comparing word-based and sentence-based shares. **Stale: written when only 4,898 calls were measured.** |
| `sp493/analysis_full/COVERAGE.txt` | One line: `call_measures.csv` covers 10,491 calls, 0 missing (on the machine that ran it). |
| `sp493/validation/CODING_GUIDE.md` | The human coding guide, rewritten on Nov 10 in a warmer register (pasted in full in §9). |
| `sp493/classifier/README.md`, `METHODS.md`, `SCHEMA.md` | Classifier robustness check: how to run, draft methods text, data contract. Status "blocked on labels". |
| `sp493/coverage/full_transcript_validation.md` | 1,354-line validation report of the corpus (counts, every quarantine and disposition, validator output). |
| `sp493/coverage/transcripts_missing_by_quarter.md` | Every open slot by quarter with what was searched. |
| `sp493/coverage/half1_completeness_audit.md`, `half2_completeness_audit.md` | Audits of the Fool-only pull for each half of the universe. |
| `sp493/coverage/summary_for_prof.md`, `prof_update_draft.md`, `ir_request_drafts.md`, `readcheck_sample.md` | Coverage summary and email draft for Prof. Schloetzer; 18 unsent IR request drafts; 15-slot read-check sheet (unfilled). |
| `sp493/coverage/brief_nov13.html` | One-page HTML brief for the Nov 13 call, filled from `brief_numbers.json`. |
| `sp493/figures/TALKING_POINTS.md` | Talking points for the nine figures in `sp493/figures/`, with every quoted number (114 lines). States the working definitions "clear AI term" (core) and "real AI discussion" (≥3 core sentences). |
| `sp493/figures_nov13/SPEAKER_NOTES.md` | One-line takeaway per figure of the second set, "twists", and five caveats (34 lines). |
| `sp493/model/out/tokenizer_report.md` | Report on the trained tokenizer: vocabulary size, token lengths, how AI terms split, unknown characters. |

---

## 1. Samples (firm universes)

### 1.0 The Mag 7 sample

Seven firms, fixed by name: Alphabet, Amazon, Apple, Meta, Microsoft, Nvidia, Tesla. `COMPANIES = ["meta", "microsoft", "nvidia", "alphabet", "amazon", "apple", "tesla"]` [filter_earnings_calls.py:53]. No selection rule beyond the label "Magnificent 7"; scope frozen in `EARNINGS_CALL_SCOPE.md` ("Gate 1", 2026-10-06).

| Firm | Ticker(s) | GICS sector (as used in the old-vernacular script) | Fiscal year end | Calls in the 133-call build | Sentence-comparable calls (pre / post) |
|---|---|---|---|---:|---|
| Alphabet | GOOGL, GOOG | Communication Services | Dec | 19 | 4 / 15 |
| Amazon | AMZN | Consumer Discretionary | Dec | 19 | 0 / 0 (all Whisper transcripts) |
| Apple | AAPL | Information Technology | Sep | 19 | 4 / 9 |
| Meta | META | Communication Services | Dec | 19 | 4 / 15 |
| Microsoft | MSFT | Information Technology | Jun | 19 | 4 / 15 |
| Nvidia | NVDA | Information Technology | Jan | 19 | 4 / 15 |
| Tesla | TSLA | Consumer Discretionary | Dec | 19 | 3 / 14 |
| **Total** | | | | **133** | **23 / 83 = 106** |

[earnings_calls_canonical_extended/earnings_call_call_units.csv; sp493/analysis_full/mag7_word_share.csv; analysis_calls/10_old_vernacular.py MAG7_SECTOR; sp493/sp493_pull.py:618 MAG7_FYE]

- Only three of the seven are GICS Information Technology. In the S&P 493 "tech" means GICS Information Technology (§1.2), so "Mag 7 vs S&P 493 tech" is not a comparison of like sector definitions.
- "Sentence-comparable" means every unit of the call is a Punkt sentence. Amazon (19 calls, Whisper transcripts of its own IR audio) and 8 unpunctuated caption files (Tesla 2, Apple 6) are excluded from sentence-share figures and included in word-share and topic figures (§5.4, §10.3).
- The eight Mag 7 tickers are removed from the S&P 493 universe (below), so the two samples do not overlap.

### 1.1 How the 493 firms were defined

| Question | Answer | Source |
|---|---|---|
| Constituent list | Wikipedia "List of S&P 500 companies", constituents table, **revision id 1382178819**, fetched 2026-10-28: 503 tickers | [sp493/sp493_pull.py:52, 262-282; sp493/ENVIRONMENT.txt; sp493/SEARCH_AND_PULL_METHOD.md §4.1] |
| File | `sp493/universe.csv` (493 rows, 11 columns), SHA-256 `c95f8a1a…cf3c5f` in `sp493/universe.sha256`; hash re-checked today and matches | [ran: sha256 of sp493/universe.csv] |
| Mag 7 removal | 8 tickers removed: `MAG7 = {"AAPL", "AMZN", "GOOGL", "GOOG", "META", "MSFT", "NVDA", "TSLA"}` → 495 tickers | [sp493/sp493_pull.py:55] |
| Dual share classes | Rows sharing a CIK are one company; the first-listed ticker is kept and the other goes in `other_tickers`. Two cases: **FOXA** (other: FOX) and **NWSA** (other: NWS) → 493 companies | [sp493/sp493_pull.py:280-289; ran: universe.csv rows with other_tickers] |
| Additions/deletions 2021–2026 | **Fixed list, not point-in-time.** Current members (as of the 2026-10-28 revision) are tracked over the whole window; firms that left the index since 2021 are not in the sample. The method doc calls this "a known survivorship limitation" | [sp493/SEARCH_AND_PULL_METHOD.md §4.1] |
| How many firms joined the index inside the window | 89 of 493 have `date_added` ≥ 2021-01-01; 67 have `date_added` ≥ 2022-11-30. (`date_added` is the Wikipedia "Date added" column; latest value 2026-10-06) | [ran: snippet on sp493/universe.csv] |
| Firms excluded | None are dropped from the universe. 6 firms have no eligible quarter and so contribute no calls: BRK.B, EXPD, NVR and ED (hold no earnings calls; ED was added to this list on Nov 10), FDXF (listed 2026-06-01, no standalone call in window), VYLR (listed 2026-10-01, after the window). So **487 firms are eligible and all 487 have at least one measured call** | [sp493/coverage/full_transcript_coverage.csv; sp493/analysis_full/call_measures.csv] |
| Assigned halves | Sorted by ticker and alternated: 247 firms half 1 (Tanush), 246 half 2 (Advik). A collection logistics field only | [sp493/sp493_pull.py:308-312] |

Note for the writer: several tickers and names in `universe.csv` reflect the index as of October 2026 (for example VMRK "Vivmark Residential", which the recheck file identifies as the former Equity Residential, same CIK; MRSH; XYZ for Block; SKYD; HONA; Q; ECHO). They are as they appear in the Wikipedia revision.

Code that builds the universe (dual-class and Mag 7 handling) [sp493/sp493_pull.py:280-289]:

```python
    by_cik, order = {}, []
    for row in rows:                                  # dual-class: first listed ticker kept
        if row["cik"] in by_cik:
            by_cik[row["cik"]]["other_tickers"].append(row["ticker"])
            continue
        row["other_tickers"] = []
        by_cik[row["cik"]] = row
        order.append(row["cik"])
    firms = [by_cik[c] for c in order
             if by_cik[c]["ticker"] not in MAG7 and not MAG7 & set(by_cik[c]["other_tickers"])]
```

### 1.2 Sector classification and the definition of "tech"

- **Field:** `gics_sector` and `gics_sub_industry` in `sp493/universe.csv`. **Source:** the same Wikipedia table (columns "GICS Sector" and "GICS Sub-Industry"), as of revision 1382178819. They are current classifications applied to the whole window, not historical ones. No SIC code is used for the S&P 493. [sp493/sp493_pull.py:277-278]
- **"Tech" = GICS sector "Information Technology" (72 firms). "Non-tech" = every other sector (421 firms in the universe; 415 with measured calls).** There is no hand-made list and no sub-industry rule. [sp493/analysis_full/brief_numbers.py:66]

```python
        sp.append({"group": "S&P 493 tech" if sector.get(r["ticker"]) == "Information Technology" else "S&P 493 non-tech",
```

Consequences of this rule the writer should know: firms in Communication Services (e.g. Netflix, Comcast, Disney) and Consumer Discretionary (e.g. Airbnb, Booking) are "non-tech"; Financials includes payment networks. The seven Mag 7 firms are outside the 493 entirely.

**Table 1. Firms by GICS sector** [ran: snippet on sp493/universe.csv, the ledger and call_measures.csv]

| GICS sector | Firms in universe | Firms with ≥1 eligible quarter | Firms with ≥1 measured call | Firms with a non-December fiscal year end |
|---|---:|---:|---:|---:|
| Industrials | 83 | 81 | 81 | 15 |
| Financials | 76 | 75 | 75 | 6 |
| Information Technology ("tech") | 72 | 72 | 72 | 41 |
| Health Care | 60 | 60 | 60 | 11 |
| Consumer Discretionary | 45 | 44 | 44 | 18 |
| Consumer Staples | 34 | 33 | 33 | 18 |
| Utilities | 31 | 30 | 30 | 1 |
| Real Estate | 30 | 30 | 30 | 0 |
| Materials | 24 | 24 | 24 | 1 |
| Energy | 21 | 21 | 21 | 0 |
| Communication Services | 17 | 17 | 17 | 4 |
| **Total** | **493** | **487** | **487** | **115** |

Sub-industries inside Information Technology [ran: snippet]: Application Software 14, Semiconductors 14, Technology Hardware, Storage & Peripherals 9, Communications Equipment 6, Systems Software 6, Semiconductor Materials & Equipment 5, IT Consulting & Other Services 4, Electronic Equipment & Instruments 4, Internet Services & Infrastructure 3, Electronic Components 3, Electronic Manufacturing Services 3, Technology Distributors 1.

---

## 2. Period and the company-quarter grid

### 2.0 The two grids side by side

| | Mag 7 | S&P 493 |
|---|---|---|
| Window | Calendar 2021 Q4 – 2026 Q2 (19 quarters) | Calendar 2021 Q1 – 2026 Q2 (22 quarters) |
| Pre-ChatGPT quarters | 4 (2021 Q4 – 2022 Q3) | 7 (2021 Q1 – 2022 Q3) |
| Grid | 7 × 19 = 133 | 493 × 22 = 10,846 |
| Eligible | 133 | 10,536 |
| Complete transcript | 133 (100%) | 10,509 (99.7%) |
| Measured | 133 for word share and topics; **106** for sentence shares | **10,491** |
| Pre / post calls in the headline | 23 / 83 | 3,283 / 7,208 |
| Pre/post rule | calendar quarter ≥ 2022 Q4 | call date ≥ 2022-11-30 |
| Where the grid lives | `earnings_calls/coverage_manifest.csv`; `earnings_calls_canonical_extended/earnings_call_call_units.csv` | `sp493/coverage/full_transcript_coverage.csv` |

[earnings_call_scope.py:32-34; EARNINGS_CALL_SCOPE.md §2; ledger; call_measures.csv; mag7_word_share.csv]

The Mag 7 has three nested builds: 105 calls (15 per firm, 2022 Q4 on; the original), 116 (adding 11 official IR transcripts for early Alphabet, Meta and Microsoft quarters), and 133 (adding 17 pre-ChatGPT calls kept in `earnings_calls_pre2022_extra/`). **All Mag 7 numbers in this brief are from the 133-call build** unless marked "base 116". Details and the list of the 17 are in §10.1. There are no Mag 7 calls for 2021 Q1–Q3.

### 2.1 The S&P 493 grid and "eligible"

- **Grid:** 493 firms × 22 calendar quarters = **10,846 slots**, one ledger row each [sp493/coverage/full_transcript_coverage.csv: 10,846 rows].
- **Eligible** = the firm was publicly listed and held a quarterly earnings call for that quarter. The ledger column `eligibility_status` takes four values [ran: snippet on the ledger]:

| `eligibility_status` | Slots | Firms | Meaning |
|---|---:|---:|---|
| `eligible` | 10,536 | 487 | counted |
| `pre_ipo` | 185 | 15 | before the firm's first public listing / first standalone call (CEG 4, FDXF 22, GEHC 7, GEV 12, HONA 21, HOOD 1, KVUE 9, Q 18, RDDT 12, SKYD 18, SNDK 16, SOLV 12, SW 13, TKO 10, VLTO 10) |
| `not_yet_public` | 22 | 1 | VYLR, listed 2026-10-01 (after the window) |
| `not_applicable` | 103 | 10 | no earnings call held: BRK.B 22, EXPD 22, NVR 22, **ED 22, TROW 8**, KVUE 3 (2025 Q4–2026 Q2), **NSC 1, SOLV 1, TECH 1**, VMRK 1 (2026 Q2) |

The bold entries (33 slots) were added on 2026-11-10 (§2.4).

Eligibility logic [sp493/full_coverage/build_final_ledger.py, `ELIGIBILITY_OVERRIDES`, `NO_CALL_FIRMS`, `NO_CALL_SLOTS`, `NOT_YET_PUBLIC`, `eligibility()`]:

```python
ELIGIBILITY_OVERRIDES = {
    ("GEHC", 2022, 4): ("eligible", "Reclassified from pre_ipo: GE HealthCare listed 2023-01-04 and held its first standalone results call for Q4 2022 on 2023-01-30, after listing (...)"),
}
NO_CALL_FIRMS = {   # firms whose logs state they hold no quarterly earnings calls; Fool has no page for any of their slots
    "BRK.B": "Berkshire Hathaway does not hold quarterly earnings calls (annual meeting only); results via 10-Q/press release",
    "NVR": "NVR does not hold earnings calls; results via 8-K press release only",
    "EXPD": "Expeditors does not host earnings calls; answers written investor questions in 8-K filings",
    "ED": "Consolidated Edison does not hold quarterly earnings calls: no 2021-2026 SEC filing mentions a conference or "
          "earnings call, its earnings releases announce none, and no transcript exists on the Fool, ROIC or Seeking Alpha",
}
NO_CALL_SLOTS = {("VMRK", 2026, 2): "...", **{("KVUE", y, q): "..." for y, q in ((2025, 4), (2026, 1), (2026, 2))},
                 **{("TROW", y, q): "..." for y in (2021, 2022) for q in (1, 2, 3, 4)},
                 ("NSC", 2025, 2): "...", ("SOLV", 2024, 1): "...", ("TECH", 2026, 2): "..."}
NOT_YET_PUBLIC = {"VYLR"}    # listed 2026-10-01, after the window: no slot falls on or after its listing

def eligibility(k):
    tk = k[0]
    if k in ELIGIBILITY_OVERRIDES:
        return ELIGIBILITY_OVERRIDES[k]
    if tk in NO_CALL_FIRMS:
        return "not_applicable", NO_CALL_FIRMS[tk]
    if k in NO_CALL_SLOTS:
        return "not_applicable", NO_CALL_SLOTS[k]
    o = results.get(k)
    if o and o["outcome"] == "pre_ipo":
        ...
        status = "not_yet_public" if tk in NOT_YET_PUBLIC else "pre_ipo"
        ...
        return status, note
    return "eligible", ""
```

(Reason strings abbreviated with "..." here; the full text is in the file and is copied into the ledger's `notes` column.)

The `pre_ipo` outcome for a slot comes from the per-firm search log (`sp493/full_coverage/results/<TICKER>.json`), written by the collection agents with listing-date evidence; `sp493/full_coverage/first_public_evidence.csv` (493 rows) holds the first public date and evidence per firm.

Eligible quarters per firm [ran: snippet]: 469 firms have all 22; the other 18 have 21 (4 firms), 18, 15, 14, 12 (2), 10 (3), 9 (2), 6, 4 (2), 1.

### 2.2 Calendar vs fiscal quarter

**Mag 7.** The seven firms' fiscal labels are mapped by a fixed table [earnings_call_scope.py:41-62]: Microsoft FY Q1–Q4 → calendar Q3, Q4 of the prior year, Q1, Q2; Apple FY Q1 → calendar Q4 of the prior year, Q2–Q4 → Q1–Q3; Nvidia FY*n* Q*q* → calendar year *n*−1, quarter *q* (its quarters end about one month after the calendar quarter they are assigned to); the others are calendar-year firms. Code in §10.1. The result is the same "calendar quarter holding most of the fiscal quarter's months" rule as below.

**S&P 493, rule (in words):** the fiscal quarter a call reports is the latest fiscal quarter-end month that falls at least 7 days before the call date. That fiscal quarter is assigned to the calendar quarter containing its **middle month** ("the calendar quarter that holds most of its months"). A fiscal year end in the first 7 days of a month counts as the previous month (52/53-week years).

**Code** [sp493/sp493_pull.py:166-173 and 201-213]:

```python
def fye_month(fye):
    """SEC fiscalYearEnd 'MMDD' -> month. A year end in the first 7 days of a
    month belongs to the previous month (52/53-week years, e.g. '0201' -> Jan)."""
    m, d = int(fye[:2]), int(fye[2:])
    if d <= 7:
        m = 12 if m == 1 else m - 1
    return m

def calendar_quarter(call_date, fy_end_month):
    """Reported quarter = latest fiscal quarter-end month at least 7 days before the
    call; it goes to the calendar quarter of its middle month."""
    ends = {(fy_end_month - 3 * k - 1) % 12 + 1 for k in range(4)}
    y, m = call_date.year, call_date.month
    for back in range(0, 14):
        mm = (m - back - 1) % 12 + 1
        yy = y + (m - back - 1) // 12
        if mm in ends and (call_date - date(yy, mm, monthrange(yy, mm)[1])).days >= 7:
            break
    mid_m, mid_y = (mm - 2) % 12 + 1, (yy if mm != 1 else yy - 1)
    return mid_y, (mid_m - 1) // 3 + 1
```

Worked examples given in the method doc: Nvidia FY23 Q4 → 2022 Q4; Apple FY23 Q1 → 2022 Q4; Microsoft FY23 Q2 → 2022 Q4 [sp493/SEARCH_AND_PULL_METHOD.md §4.2].

**Where the fiscal year end comes from:** SEC EDGAR `submissions` JSON, field `fiscalYearEnd`, one request per firm when `universe.csv` was built [sp493/sp493_pull.py:291-306]. One override: `FYE_OVERRIDE = {"BRO": "12"}` (SEC lists Brown & Brown as 0119; it reports on the calendar year) [sp493/sp493_pull.py:115]. `universe.csv` itself still says month 1 for BRO; the override is applied when the file is loaded.

**How it was applied in practice (three code paths):**
1. Fool pages (3,661 calls): `sp493_pull.py` applies `calendar_quarter()` to the call date printed on the page, with fallbacks to Fool's fiscal label for reposted pages and for firms whose quarters end mid-month (Costco) [sp493/SEARCH_AND_PULL_METHOD.md §4.4, §4.4a].
2. Agent-collected official and secondary files: each collection agent was told to apply the same middle-month rule and record "Calendar quarter assigned" in the file header [archive/sp493_full_coverage/search_workflow.js, step 6].
3. The automated secondary sweep (ROIC, MarketBeat, stockanalysis) accepts a page only if `calendar_quarter(call_date, fye)` equals the slot [sp493/full_coverage/sweep_secondary.py:79-95].

**Check run for this brief (EXPLORATORY, scratch script, on the Nov 10 ledger):** of the 10,374 complete ledger rows with an ISO call date, 10,346 match `calendar_quarter(call_date, fye_month)`; **28 do not**: AZO 14, COST 11, COR 2, PEP 1. AZO and COST have fiscal quarters that end mid-month; their rows follow the fiscal label instead. No firm has two complete slots with the same call date. Days from calendar-quarter end to call date: mean 31.7, median 31, min −40, max 120. [ran: scratch snippet using sp493_pull.calendar_quarter on the ledger]

**Cross-check built into the pull:** the fiscal year end implied by Fool's own labels and call dates agrees with SEC for 236 of 244 firms in half 1 and 231 of 241 in half 2 [sp493/coverage/half1_fiscal_year_ends.csv, half2_fiscal_year_ends.csv, column `agree`].

**Firms with a non-December fiscal year end: 115 in `universe.csv` (114 after the BRO override)** [ran: snippet]:

| FYE month | N | Tickers |
|---|---:|---|
| Jan | 22 | ADSK, BBY, BRO*, CRM, CRWD, DELL, DG, DLTR, HD, KR, LOW, LULU, MRVL, P, ROST, TGT, TJX, ULTA, VEEV, WDAY, WMT, WSM |
| Feb | 1 | STZ |
| Mar | 8 | DECK, FLEX, GEN, MCHP, MCK, RL, STE, TTWO |
| Apr | 5 | BF.B, CASY, MDT, NTAP, SJM |
| May | 8 | CTAS, DRI, FDX, FDXF, GIS, NKE, ORCL, PAYX |
| Jun | 22 | ADP, BR, CAH, CLX, COHR, EL, FOXA, JKHY, KLAC, LITE, LRCX, NWSA, PG, PH, RMD, SMCI, SNDK, STX, SYY, TECH, TPR, WDC |
| Jul | 4 | CPRT, CSCO, INTU, PANW |
| Aug | 6 | ACN, AZO, COST, FDS, JBL, MU |
| Sep | 22 | APD, ATO, BDX, BEN, COR, DHI, DIS, EMR, FFIV, FICO, J, JCI, PTC, QCOM, RJF, ROK, SBUX, SWKS, TDG, TEL, TSN, V |
| Oct | 13 | A, ADI, AMAT, AVGO, CIEN, COO, DE, HPE, HPQ, HRL, KEYS, NDSN, SNPS |
| Nov | 4 | ADBE, CCL, LEN, MKC |

\* BRO is overridden to December in code.

### 2.3 Pre / post ChatGPT

**Mag 7: the cutoff is a quarter.** Post = reported calendar quarter ≥ 2022 Q4 (`FIRST_POST_QUARTER = (2022, 4)`, analysis_calls/common.py:14). Pre = 2021 Q4 – 2022 Q3.

**S&P 493: the cutoff is a date, not a quarter: a call is post-ChatGPT if its call date is on or after 2022-11-30.** [sp493/analysis_full/run_measure.py, `CHATGPT`, `post_chatgpt()`]

```python
CHATGPT = "2022-11-30"
...
def post_chatgpt(row):
    d = row["call_date"]
    if re.match(r"\d{4}-\d\d-\d\d$", d or ""):
        return int(d >= CHATGPT)
    return int((int(row["calendar_year"]), int(row["calendar_quarter"])) >= (2022, 4))
```

What that produces in `call_measures.csv` [ran: snippet]:
- Every 2022 Q4 call is post (472 of 472; calls for calendar Q4 are held January–March 2023 for most firms).
- **16 calls assigned to calendar 2022 Q3 are coded post**, because they were held between 2022-11-30 and 2022-12-08 (fiscal quarters ending October/November): AVGO, BF.B, CASY, CIEN, COO, CRM, DG, FERG, HRL, KR, LULU, MRVL, P, SNPS, ULTA, VEEV. The other 455 calls of 2022 Q3 are pre. (None of the 16 firms is in the Mag 7.)
- **Fallback:** 96 measured calls (114 complete ledger rows) have a call date that is blank or not in ISO form (e.g. "February 10, 2022", "24-Apr-2024"; 22 blank, mostly AEP and FOXA machine transcripts). For those the quarter rule applies: post if calendar quarter ≥ 2022 Q4.
- Totals: 3,283 pre calls, 7,208 post calls.

**Alternative cutoffs elsewhere in the code (conflict to be aware of):**

| Where | Rule | Used for |
|---|---|---|
| `sp493/analysis_full/run_measure.py:248` | call date ≥ 2022-11-30, else quarter ≥ 2022 Q4 | **All S&P 493 headline numbers** |
| `sp493/analysis_full/brief_numbers.py:28, 77` | `PRE_LAST = "2022Q3"`: post if calendar quarter > 2022 Q3 | The Mag 7 rows in the Nov 13 brief |
| `sp493/analysis_full/summarize.py:131` | pre = quarters ≤ 2022 Q3 | Base period for the indexed series in `word_vs_sentence.csv` |
| `analysis_calls/common.py:14` | `FIRST_POST_QUARTER = (2022, 4)` | All Mag 7 analyses and the old-vernacular analysis |
| `sp493/sp493_pull.py:58, 899` | `pre_chatgpt = call_date < 2022-11-30` | Fool-pull coverage tables |
| `sp493/validation/build_sample.py` | uses the `post_chatgpt` column from `run_measure.py` | Validation strata |

So the S&P 493 figures use the date rule and the Mag 7 comparison uses the quarter rule. They differ only for the 16 calls above (applying the Mag 7's quarter rule to the S&P 493 changes its headline in the fourth decimal; §8.11). The meeting figures on `main` draw the ChatGPT line between calendar 2022 Q3 and 2022 Q4 for both samples. No other cutoff (for example excluding 2022 Q4, or a later "GPT-4" date) exists anywhere in the code.

### 2.4 The no-call quarters

**Current state: 33 no-call quarters were written into the ledger on 2026-11-10** (commit `d5eaebd4` / `6e72330f`, "recover 21 more transcripts, mark 33 no-call quarters"). They are now `eligibility_status = not_applicable` with the reason in `notes`. [ledger; build_final_ledger.py `NO_CALL_FIRMS`, `NO_CALL_SLOTS`]

| Ticker | Quarters | N | Reason recorded in the ledger |
|---|---|---:|---|
| ED (Consolidated Edison) | 2021 Q1 – 2026 Q2 | 22 | "does not hold quarterly earnings calls: no 2021-2026 SEC filing mentions a conference or earnings call, its earnings releases announce none, and no transcript exists on the Fool, ROIC or Seeking Alpha". The code comment adds: EDGAR full-text search finds no ED filing of any form mentioning a "conference call" or "earnings call", while e.g. Exelon has 66 such 8-Ks |
| TROW (T. Rowe Price) | 2021 Q1 – 2022 Q4 | 8 | "held its first-ever quarterly earnings call for Q1 2023 (May 2, 2023; opened by IR as 'our first quarterly earnings call'); before that it released results without a call" |
| NSC (Norfolk Southern) | 2025 Q2 | 1 | "cancelled it after announcing the Union Pacific merger and held a joint merger investor call instead" |
| SOLV (Solventum) | 2024 Q1 | 1 | "Apr 23, 2024 notice announced only a carve-out results release and materials for Q1 2024 … no call or webcast" |
| TECH (Bio-Techne) | 2026 Q2 | 1 | "results release (8-K, Aug 12, 2026) says it no longer holds investor conference calls for quarterly results because of the Merck KGaA transaction" |

**Conflict with the Nov 10 email (34 quarters, 10,535 eligible).** The Nov 9 recheck file (`sp493/coverage/transcript_recheck_2026-11-09.csv`, 81 rows) lists **34** rows with `finding = no_call_held`: the 33 above plus ECHO (EchoStar) 2026 Q1. The ledger applied 33; ECHO 2026 Q1 stays eligible and open (`unavailable_online`). So the email's 10,569 − 34 = 10,535 became **10,569 − 33 = 10,536** in the ledger.

None of the 33 is an acquisition exit, spin-off or late IPO; those cases are in `pre_ipo` / `not_applicable` already.

### 2.5 Attrition table (S&P 493)

| Step | Count | Removed | Reason | Source |
|---|---:|---:|---|---|
| Firms × quarters | 10,846 | | 493 × 22 | [ledger row count] |
| Not yet public / pre-listing | | −207 | 185 `pre_ipo` + 22 `not_yet_public` | [ledger] |
| No call held, known by Nov 4 | | −67 | BRK.B 22, EXPD 22, NVR 22, VMRK 2026 Q2 | [ledger at commit cd0709fb, via git show] |
| **Eligible as emailed Nov 5** | **10,572** | | | [ledger at commits cd0709fb … bcb74caf] |
| Kenvue 2025 Q4, 2026 Q1, 2026 Q2 → no call held | | −3 | "the results release states Kenvue will not host a quarterly conference call (pending Kimberly-Clark transaction)" | [ledger diff, commits bcb74caf → b6bb239b, 2026-11-05] |
| **Eligible as emailed Nov 10** | **10,569** | | | [ledger at commit 1305342f] |
| ED 22, TROW 8, NSC, SOLV, TECH → no call held | | −33 | §2.4 | [ledger diff, commit d5eaebd4, 2026-11-10] |
| **Eligible (current ledger)** | **10,536** | | 487 firms | [ledger] |
| No complete transcript | | −27 | 18 not found, 7 partial, 1 quarantined, 1 needs a decision (§2.6) | [ledger] |
| **Complete transcript** | **10,509** | | `existing_complete` 3,658 + `new_complete` 6,851 | [ledger] |
| Parser produced zero units | | −18 | **All 18 are Bio-Techne (TECH) ROIC files, 2021 Q4 – 2026 Q1**, `parse_flags` = "Q&A start not detected: all text under Prepared remarks; PARSE FAILED: zero units" | [call_measures.csv rows with blank ai_share] |
| **Measured calls** | **10,491** | | 487 firms; 3,283 pre, 7,208 post | [call_measures.csv; summary_pre_post.csv] |

Coverage rates: 10,509 / 10,536 = 99.74%; 10,491 / 10,536 = 99.57%.

**How 10,572 became 10,569 and then 10,536:** the three Kenvue quarters (Nov 5), then the 33 no-call quarters (Nov 10).

Coverage history from git [ran: git show of the ledger at each commit that touched it]:

| Commit | Time (−0500) | Eligible | Complete | Official | Secondary | Machine |
|---|---|---:|---:|---:|---:|---:|
| cd0709fb | 11-04 21:06 | 10,572 | 8,809 | 1,176 | 7,633 | 0 |
| 83c8293a | 11-04 21:31 | 10,572 | 8,817 | 1,176 | 7,641 | 0 |
| 44d18b3c | 11-04 23:45 | 10,572 | **9,766** | 1,176 | 8,581 | 9 |
| ee950e06 | 11-05 20:48 | 10,572 | 10,424 | 1,176 | 9,218 | 30 |
| e00d1049 | 11-05 21:02 | 10,572 | 10,457 | 1,176 | 9,250 | 31 |
| bcb74caf | 11-05 21:14 | 10,572 | 10,473 | 1,191 | 9,250 | 32 |
| b6bb239b | 11-05 21:30 | 10,569 | 10,477 | 1,192 | 9,251 | 34 |
| 6c85610a – 1305342f | 11-05 23:32 – 11-09 | 10,569 | **10,488** | 1,192 | 9,251 | 45 |
| d5eaebd4 – 81b4b9b3 (current) | 11-10 – 11-12 | **10,536** | **10,509** | 1,193 | 9,271 | 45 |

The Nov 5 email's "9,766 / 10,572 (92%)" is the row for commit `44d18b3c` (92.4%). The jump in official from 1,176 to 1,191 at `bcb74caf` is the 15 Loews prepared-remarks files being counted (§3.6).

**The 21 transcripts recovered on Nov 10** (script `sp493/full_coverage/recover_phase5.py`; 130 new rows in `recovery_log.csv`, phase `recovery-5`) [ran: comparison of call_measures.csv with the Nov 10 version]:

| Firm | Quarters | Source | Note |
|---|---|---|---|
| VMRK | 2023 Q1 – 2026 Q1 (13) | ROIC | found under the firm's former ticker EQR (Vivmark Residential = Equity Residential, same CIK) |
| ZBRA | 2025 Q2, 2025 Q4 | ROIC | |
| CMI | 2021 Q4 | stockanalysis | replaces the quarantined ROIC page that carried a Meritor call |
| WST | 2023 Q3 | stockanalysis | replaces the quarantined ROIC page that carried a Westrock Coffee call |
| VST | 2025 Q4 | stockanalysis | replaces the quarantined ROIC page with LLM text |
| GEN | 2023 Q3 | official IR text | file already on disk; accepted after review |
| PEG | 2022 Q2 | ROIC | file already on disk; accepted "with an encoding note" (2 garbled characters; words intact) |
| RVTY | 2024 Q3 | MarketBeat | same (1 garbled character) |

No call measured before Nov 10 changed: all 10,470 earlier rows of `call_measures.csv` are identical in the current file [ran: row-by-row comparison].

**The 18 transcripts in the first five rows are not on the audit machine** (third-party text is not in git; they were collected on the other laptop). `verify_claims.py` run here reports them as missing files (§4.4). Their call-level counts are in the committed `call_measures.csv`.

### 2.6 What is still missing (S&P 493)

**27 eligible slots have no complete transcript** [ledger; `sp493/coverage/manual_obtainment_queue.csv`].

| Status | Slots | Firms |
|---|---:|---|
| `unavailable_online` (no open transcript found) | 18 | CRH 7, AES 3, WMB 3, AWK, CEG, ECHO, EXC, VST (2021 Q1) |
| `partial_only` | 7 | HSY 2 (Q&A missing), KHC 2 (Q&A missing), BSX, ERIE, MCHP (opening missing) |
| `quarantined` | 1 | CBOE 2023 Q2 (only source has LLM text) |
| `requires_review` | 1 | DOC 2023 Q3 (only call found is an M&A announcement) |

`sp493/coverage/transcripts_needed_for_jason.csv` (20 rows) is the list to request from the professor: AES 3, AWK, BSX, CRH 7, CBOE, CEG, ERIE, EXC, KHC 2, MCHP, VST 2021 Q1.

**Does missingness cluster?** [ran: snippet on the ledger]

| Year | Eligible | Open | | Sector | Eligible | Open |
|---|---:|---:|---|---|---:|---:|
| 2021 | 1,891 | 6 | | Materials | 515 | 7 |
| 2022 | 1,897 | 6 | | Utilities | 656 | 7 |
| 2023 | 1,911 | 5 | | Consumer Staples | 714 | 4 |
| 2024 | 1,930 | 1 | | Energy | 462 | 3 |
| 2025 | 1,938 | 4 | | Financials | 1,641 | 2 |
| 2026 (2 quarters) | 969 | 5 | | Communication Services, Health Care, Information Technology, Real Estate | 334 / 1,299 / 1,550 / 659 | 1 each |
| | | | | Consumer Discretionary, Industrials | 968 / 1,738 | 0 |

No quarter has more than 3 open slots. The gaps cluster by firm: CRH (7 of Materials' 7) and AES, AWK, CEG, EXC, VST (Utilities).

In addition, **18 complete transcripts are unmeasured** (all TECH; §2.5), so Bio-Techne contributes 3 measured calls instead of 21.

**Mag 7:** nothing is missing (133 of 133). The quality question there is source type, not coverage (§3.7).

---

## 3. Transcript sources and collection

### 3.0 Mag 7 sources

Source type of each of the 133 Mag 7 calls, assigned by string tests on each file's metadata header [earnings_call_scope.py:132-148; ran: crosstab on earnings_calls_canonical_extended/earnings_call_call_units.csv]:

| Source type | Calls | Firms | Unit type |
|---|---:|---|---|
| Official IR transcript, PDF | 37 | Alphabet 18, Meta 19 | sentence |
| Official IR transcript, HTML | 15 | Microsoft 15 | sentence |
| Official IR transcript, DOCX | 4 | Microsoft 4 (FY22 Q2 – FY23 Q1) | sentence |
| Official IR PDF, FactSet CallStreet layout | 6 | Nvidia FY26 Q1 – FY27 Q2 | sentence |
| Official Alphabet PDF recovered from an Internet Archive capture (typed `unknown` by the code) | 1 | Alphabet 2021 Q4 | sentence |
| Motley Fool (third-party verbatim) | 29 | Apple 6, Nvidia 12, Tesla 11 | sentence |
| YouTube auto-captions | 22 | Apple 13, Tesla 8, Nvidia 1 | caption sentence (14) or ~30-second caption segment (8) |
| Whisper transcript of the company's own IR audio (`faster-whisper small.en`) | 19 | Amazon 19 | Whisper unit |
| **Total** | **133** | | |

- **Source order used** [sp493/SEARCH_AND_PULL_METHOD.md §2.2; earnings_calls/ACQUISITION_LOG.md]: official IR transcript → Motley Fool verbatim page → YouTube auto-captions of the firm's own or a known livestream upload → local Whisper transcript of official IR audio. Fool pages written with an LLM (2025 on) were not used; Tesla 2025 Q1 – 2026 Q2 therefore stayed on captions.
- **By period:** the 28 pre-ChatGPT calls are 11 official IR (Alphabet 2022 Q1–Q3, Meta ×4, Microsoft ×4) and the 17 "extras" (11 Motley Fool, 4 Whisper, 1 archived official PDF, 1 YouTube captions). The 105 post calls are 51 official, 18 Fool, 21 captions, 15 Whisper.
- **How collected:** by hand and by one-off scripts in September–October 2026 (`earnings_calls/acquire_historical_transcripts.py`, `earnings_calls/ACQUISITION_LOG.md`); every downloaded original is cached in `cache/earnings_call_sources/` (11 files for the Oct 6 acquisition).
- **The YouTube captions** are of third-party uploads for Apple (Benzinga, Shacknews, EARNMOAR), of Tesla's own channel for Tesla except 2026 Q2 (Benzinga), and of Yahoo Finance for Nvidia FY24 Q4.
- **Source and period are confounded in the Mag 7 too:** 12 of the 23 pre-ChatGPT calls behind the headline are third-party or archived text added later, for firms (Apple, Nvidia, Tesla) whose post-period text is a mix of Fool, captions and official.

Full detail on the three builds, the 17 extras and their disputed approval status: §10.1.

### 3.1 S&P 493 sources and counts

One canonical transcript per eligible slot. Counts are of the 10,509 complete slots in the ledger [ran: snippet on sp493/coverage/full_transcript_coverage.csv, using the same classification as sp493/coverage/make_prof_summary.py:27-39, with stockanalysis split out].

| Source | Ledger `transcript_quality` | Complete calls | Share | Measured calls (non-zero units) |
|---|---|---:|---:|---:|
| Official company transcript (IR site PDF/HTML/DOCX, or SEC exhibit) | `official_verbatim` | 1,193 | 11.4% | 1,193 |
| Machine transcript of the company's own recording | `official_machine_transcript` | 45 | 0.4% | 45 |
| Motley Fool, verbatim ("Tier A") layout | `secondary_verbatim` | 3,661 | 34.8% | 3,661 |
| ROIC (roic.ai) | `secondary_verbatim` | 2,841 | 27.0% | 2,823 |
| MarketBeat | `secondary_verbatim` | 2,516 | 23.9% | 2,516 |
| stockanalysis.com | `secondary_verbatim` | 128 | 1.2% | 128 |
| Other open sites | `secondary_verbatim` | 125 | 1.2% | 125 |
| **Total** | | **10,509** | | **10,491** |

"Other open sites" by publisher: Bullfincher 74, EarningsCalls.dev 34, Platform Aeronaut Transcripts 15, TickerTrends 1, The Transcript (thetranscript.net) 1 [ran: snippet on the ledger].

The Nov 10 email's "other 250" was stockanalysis 125 + other open sites 125; it is 253 now (stockanalysis 128).

In the analysis code the sources are collapsed to four **source tiers** (`source_tier` in `call_measures.csv`) [sp493/analysis_full/run_measure.py:78-87]:

```python
def source_tier(row):
    q = row["transcript_quality"]
    if q == "official_verbatim":
        return "official"
    if q == "official_machine_transcript":
        return "machine"
    pub = (row["source_publisher"] + " " + row["source_url"] + " " + row["canonical_file"]).lower()
    if "fool" in pub or "/earnings_calls/" in pub:
        return "fool"
    return "secondary"          # MarketBeat, ROIC, stockanalysis (mostly Quartr-derived) and other open sites
```

Measured calls by tier: fool 3,661; secondary 5,592; official 1,193; machine 45 [sp493/analysis_full/brief_numbers.json → coverage.by_tier].

**Table 3a. Source × calendar year (complete calls)** [ran: snippet on the ledger; matches sp493/coverage/summary_for_prof.md where the two overlap. Columns: Fool, ROIC, MarketBeat, stockanalysis, Other, Official, Machine]

| Year | Eligible | Complete | Fool | ROIC | MarketBeat | stockanalysis | Other | Official | Machine |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 1,891 | 1,885 | 1,522 | 152 | 115 | 16 | 7 | 71 | 2 |
| 2022 | 1,897 | 1,891 | 800 | 482 | 415 | 23 | 18 | 142 | 11 |
| 2023 | 1,911 | 1,906 | 620 | 549 | 477 | 26 | 22 | 203 | 9 |
| 2024 | 1,930 | 1,929 | 710 | 520 | 456 | 20 | 20 | 194 | 9 |
| 2025 | 1,938 | 1,934 | 9 | 758 | 702 | 31 | 39 | 388 | 7 |
| 2026 | 969 | 964 | 0 | 380 | 351 | 12 | 19 | 195 | 7 |
| All | 10,536 | 10,509 | 3,661 | 2,841 | 2,516 | 128 | 125 | 1,193 | 45 |

Fool supplies 81% of 2021 (1,522 / 1,885), 42% of 2022, 33% of 2023, 37% of 2024, 0.5% of 2025 and none in 2026. Quarterly versions: by source tier in §8.7 (Table 8b); by source in `sp493/obsidian_meeting/assets/fig_e_source_mix.csv` and the figures `fig_e_source_mix.png` and `sp493/coverage/figures/source_mix_by_quarter.png`.

Pre/post split of measured calls by tier [sp493/analysis_full/summary_pre_post.csv]: fool 2,145 pre / 1,516 post; secondary 956 / 4,636; official 171 / 1,022; machine 11 / 34. **65% of pre-ChatGPT calls are Fool; 64% of post-ChatGPT calls are non-Fool secondary.**

**Table 3b. Source × GICS sector (complete calls)** [ran: snippet on the ledger]

| Sector | Fool | ROIC | MarketBeat | stockanalysis | Other | Official | Machine | All |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Communication Services | 123 | 48 | 80 | 0 | 7 | 64 | 11 | 333 |
| Consumer Discretionary | 442 | 177 | 195 | 0 | 46 | 108 | 0 | 968 |
| Consumer Staples | 283 | 203 | 127 | 16 | 1 | 80 | 0 | 710 |
| Energy | 231 | 128 | 49 | 3 | 0 | 48 | 0 | 459 |
| Financials | 498 | 380 | 447 | 41 | 37 | 236 | 0 | 1,639 |
| Health Care | 515 | 314 | 334 | 29 | 7 | 99 | 0 | 1,298 |
| Industrials | 489 | 593 | 401 | 28 | 6 | 213 | 8 | 1,738 |
| Information Technology | 622 | 329 | 401 | 3 | 6 | 183 | 5 | 1,549 |
| Materials | 117 | 143 | 167 | 0 | 15 | 65 | 1 | 508 |
| Real Estate | 215 | 216 | 184 | 7 | 0 | 35 | 1 | 658 |
| Utilities | 126 | 310 | 131 | 1 | 0 | 62 | 19 | 649 |
| All | 3,661 | 2,841 | 2,516 | 128 | 125 | 1,193 | 45 | 10,509 |

Official transcripts come from 111 firms [sp493/analysis_full/summary_pre_post.csv, tier: official, firms]. The ledger's `source_publisher` shows whose text the "official" file is: many are vendor transcripts posted by the company (FactSet CallStreet "corrected transcript", Refinitiv/LSEG StreetEvents "edited transcript", S&P Global, one Bloomberg). 396 official files are in FactSet CallStreet layout [call_measures.csv, parser = filter:factset].

### 3.2 How each source was collected

The collection happened in two stages with different rules. The writer should not describe it as a single uniform scrape.

**Stage 1: Motley Fool only (2026-10-28 to 11-03).** Script: `sp493/sp493_pull.py` (subcommands `universe`, `selftest`, `discover`, `download`, `filter`, `report`); 2021 Q1–Q3 added later by `sp493/full_coverage/fool_2021q1q3.py`, which runs the same code with the window patched.
- Discovery from Fool's monthly sitemaps (`fool.com/sitemap/YYYY/MM`), matching URL slugs to universe tickers and names.
- One request at a time, at least 2.5 s apart, user agent `Mozilla/5.0 (compatible; ai-washing-research academic study of earnings calls)` [sp493/sp493_pull.py:63-64].
- Page text converted by taking each `<h2>`/`<p>` in the article from "Prepared Remarks:" to the end of the "Call participants:" list.
- **Tier A vs Tier B.** Fool pages in the old layout (`<h2>Prepared Remarks:</h2>`) are Tier A and counted. Pages in the 2025+ layout ("Full Conference Call Transcript", with the page note "Parts of this article were created using Large Language Models") are Tier B: 1,802 pages saved under `sp493/earnings_calls_fool_llm/`, **never counted as transcripts**. Basis for the rule: against official Mag 7 transcripts of the same calls, old-layout pages matched 94–97% of words in order and new-layout pages 87–89% [sp493/SEARCH_AND_PULL_METHOD.md §3; sp493/AUDIT_LOG.md §2].
- When Fool has two pages for one company-quarter, the earliest main earnings call is kept, Tier A before Tier B [sp493/SEARCH_AND_PULL_METHOD.md §4.4].
- Two completeness audits (`sp493/coverage/half1_completeness_audit.md`, `half2_completeness_audit.md`) found and fixed matching and dating bugs (list in `sp493/AUDIT_LOG.md` §3).

**Stage 2: full coverage (2026-11-03 to 11-10).** The task prompt is `sp493/FULL_COVERAGE_PROMPT.md`.

| Source | How collected | Scripts / logs |
|---|---|---|
| Official IR transcripts (1,193) | **One LLM agent per firm** (Claude Code multi-agent workflow) browsed the firm's IR site, events archive and SEC exhibits, extracted PDF/HTML text with tools, and saved it with a metadata header. Each agent wrote a per-firm JSON log of every search and outcome. Agents were instructed to save text "exactly as published, without editing the wording" | Workflow: `archive/sp493_full_coverage/search_workflow.js`; logs: `sp493/full_coverage/results/<TICKER>.json` (493 files, 7,326 slot rows); files: `sp493/full_coverage/raw/official_text/` (1,273 files) |
| Secondary transcripts found by the agents (ROIC, MarketBeat, stockanalysis, others) | Same per-firm agents, after the IR search | same; files in `sp493/full_coverage/raw/secondary_verbatim/` |
| ROIC, MarketBeat, stockanalysis sweep for slots still open | Deterministic script. ROIC: firm listing `/quote/<TK>/transcripts` → per-quarter pages. MarketBeat: `/earnings/reports/<date>-<slug>-stock/` for the known call date ± 1 day. Fixed HTML extractors per site (`extract_roic`, `extract_marketbeat`, `extract_stockanalysis`) | `sp493/full_coverage/sweep_secondary.py`, `fetch_tools.py:169-239`; a last pass over the open slots on Nov 10 by `recover_phase5.py` (same acceptance test; found VMRK on ROIC under its former ticker EQR); every URL tried is a row of `sp493/coverage/recovery_log.csv` (6,256 rows) |
| Machine transcripts (45) | Probe each `audio_available` slot's URL; download openly served media; transcribe locally | `probe_audio.py` → `sp493/coverage/audio_probe.csv` (125 rows); `transcribe_audio.py` |
| Loews / Kenvue prepared remarks (16) | Company-published written remarks already on disk were declared the call text by a researcher decision | `sp493/full_coverage/loews_prepared_remarks.py` |

Fetching rules in stage 2 [sp493/full_coverage/fetch_tools.py:24-66]: user agent `gtown-research-bot/1.0 (academic research; Georgetown student project)`; at least 5 s between requests to a host; no cookies or credentials; two consecutive 403/429/503 responses from a host stop all further requests to it for the run; raw response bytes cached under `cache/sp493_sources/pages/` (7,558 files).

Acceptance test for a swept secondary page [sp493/full_coverage/sweep_secondary.py:79-95]: the call date maps to the slot's calendar quarter; at least 1,500 words; company named; opening remarks present in the first 1,500 characters and the text does not start at the Q&A; a Q&A present; no LLM-instruction text.

Manual collection: none recorded. `sp493/full_coverage/manual_inbox/` does not exist and there is no `manual_log.csv`.

**Access conflicts to be aware of when writing the Data section**
- `sp493/DATA_SECTION_DRAFT.md` says "We use no paywalled, login or registration-gated source, and no site that blocks automated access." `sp493/SEARCH_AND_PULL_METHOD.md` §1 (written Oct 28) lists **roic.ai** among paywalled/login-only sources not to be used; ROIC then became the second-largest source after Advik approved MarketBeat, ROIC and stockanalysis.com on 2026-11-04 [sp493/full_coverage/sweep_secondary.py:3-5; README_TANUSH.md §5].
- `sp493/FULL_COVERAGE_PROMPT.md` and the agent prompt allowed "signing in with the saved free account to see content a site gates behind login" unless the site's terms forbid automated access. Each results row has a `tos_note`. A keyword scan of `tos_note` over the 6,915 `new_complete` rows (run on the Nov 10 version of the logs) found no note saying a login was used; the notes that mention logins say the gated site was *not* accessed [ran: scratch scan of results/*.json]. This is a partial check, not proof.
- MarketBeat began returning 403 to the script on 2026-11-05, partway through the sweep; the project did not work around it. Consequences: 75 firms' MarketBeat pages were never searched [README_TANUSH.md §2], and the MarketBeat files were never audited against their source pages (§4.2).

### 3.3 Source priority and de-duplication

Rule: **official text > official captions / machine transcript of official audio > complete secondary verbatim (existing Fool Tier A first, then the others) > none.** One canonical file per slot; other versions are listed in the ledger's `alternate_files` / `secondary_source_url` and never counted twice.

Code [sp493/full_coverage/build_final_ledger.py, constants `PRIORITY`, `ORIGIN_RANK` and the row loop]:

```python
PRIORITY = {"official_verbatim": 1, "official_caption": 2, "official_machine_transcript": 2, "secondary_verbatim": 3}
...
ORIGIN_RANK = {"fool_tierA": 0, "results": 1, "orphan": 2, "fool_tierB": 3}
...
        good = sorted((c for c in cs if c["complete"] and not c["problem"] and c["quality"] in PRIORITY),
                      key=lambda c: (PRIORITY[c["quality"]], ORIGIN_RANK[c["origin"]]))
        canon = good[0] if good and el == "eligible" else None
```

Notes:
- Among secondary sources there is **no ranking between ROIC, MarketBeat and stockanalysis**: whichever the firm's results log names for the slot is used (`origin = "results"`).
- A candidate is dropped if its file is missing, quarantined (by path or by content hash), rejected, or, for Fool files, if the file's own header names a different call than the slot.
- The builder asserts that no file is canonical for two slots and that no firm has two complete slots with the same call date [build_final_ledger.py, the `assert` block after the ledger is written; sp493/coverage/full_transcript_validation.md "Other checks": 0].
- How often a second version exists: 617 call pairs are compared in `sp493/analysis_full/source_agreement_pairs.csv` (§8.10).

### 3.4 The Quartr provenance claim

The claim in the drafts: "Most MarketBeat, ROIC and stockanalysis text traces back to one provider, Quartr."

What the repo actually holds:
- The claim rests on the **publisher credit recorded per file** in the ledger's `source_publisher` column. MarketBeat pages carry a "Provided by …" line that the extractor reads (`provider` field, `fetch_tools.py:177`); collection agents typed labels such as "MarketBeat (Quartr)", "MarketBeat (transcript provided by Quartr)", "StockAnalysis.com (Quartr data)".
- Counts of complete calls whose `source_publisher` contains "Quartr" [ran: snippet on the ledger]:

| Site | Complete calls | Publisher label mentions Quartr | Share |
|---|---:|---:|---:|
| MarketBeat | 2,516 | 1,806 | 71.8% |
| stockanalysis.com | 128 | 109 | 85.2% |
| ROIC | 2,841 | **0** | 0% |
| Other open sites | 125 | 0 | 0% |
| **All non-Fool secondary** | **5,610** | **1,915** | **34.1%** |

- **There is no evidence in the repo that ROIC text comes from Quartr.** No ROIC row is labelled so, no script tests it, and no document gives a basis. The remaining 710 MarketBeat rows are labelled just "MarketBeat" (the attribution was not recorded, which is not the same as absent).
- So "most non-Fool text is from Quartr" is supported for MarketBeat and stockanalysis (1,915 of 2,644 labelled), and **UNVERIFIED for the corpus as a whole** (1,915 of 5,610 non-Fool secondary calls = 34%).
- One MarketBeat label reads "MarketBeat (Quartr transcript, AI-generated speech-to-text)" (16 calls) [ledger `source_publisher`], and the validation report notes "VRTX 2026 Q1 is a machine-generated publisher transcript". Whether Quartr's transcripts in general are human-edited or speech-to-text is not established anywhere in the repo.
- A related measured fact: for 83 calls held both as a Fool Tier A page and as a "Quartr site" file, the median share of Fool's words found in order in the other text is 95.3% (§8.10).

### 3.5 The 45 S&P 493 machine transcripts

| Item | Value | Source |
|---|---|---|
| ASR | `faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}`; 12 CPU threads | [header line "Speech-to-text" in all 45 files; sp493/full_coverage/transcribe_audio.py:33-34, 102] |
| Input | The company's own openly served recording (`audio/mpeg` or `video/mp4`), URL and SHA-256 of the audio in each file header | [transcribe_audio.py; sp493/coverage/audio_probe.csv] |
| Firms | AEP 19, FOXA 11, NSC 7, ZBRA 5, CRH 1, PSA 1, PWR 1 (7 firms) | [ledger `source_publisher`] |
| Period split | 11 pre-ChatGPT, 34 post | [summary_pre_post.csv] |
| Audio length | mean 55.2 min, range 32.3–75.0 min | [ran: header "Audio duration" lines] |
| Format | one `[mm:ss] text` line per recognised segment; no speaker labels; silence/hold music skipped by voice-activity detection | [file headers] |
| Acceptance standard | audio ≥ 20 min; last segment reaches ≥ 90% of the audio; 90–220 words per minute; company named; Q&A wording present; call wording present in the first 6,000 characters; no run of ≥ 6 identical segments | [transcribe_audio.py:74-94] |
| Outcome | 45 of 45 transcribed recordings passed; 47 recordings were direct media (2 ZBRA recordings not yet transcribed); 73 more are webcast player pages with no linked media and 5 need registration (not used) | [recovery_log.csv; audio_probe.csv] |
| How flagged | Ledger `transcript_quality = official_machine_transcript`; `call_measures.csv` `source_tier = machine`; file header "MACHINE TRANSCRIPT - not verbatim and not company-produced" | |
| How reported | As their own tier in `summary_by_quarter.csv`, `summary_pre_post.csv` (subset "tier: machine") and the validation strata. **They are included in every "all calls" figure**; no "excluding machine" row exists in the outputs | [summarize.py:73-75] |
| Human listen-check | Planned (TASK.md A8), "pending" | [TASK.md Notes] |
| Dictionary difference | Machine transcripts also count lower-case "ai" as AI (§6.3) | [filter_earnings_calls.py:137, 204-206] |
| Call dates | 22 machine-transcript rows have a blank call date (AEP, FOXA), so their pre/post status comes from the calendar quarter | [ran: snippet] |

### 3.6 Prepared-remarks-only rows

16 complete rows are written prepared remarks with no live call or Q&A, counted as the quarter's call text by researcher decision (2026-11-05): Loews (L) 15 quarters, 2022 Q4 – 2026 Q2, and Kenvue 2025 Q3. They are flagged `prepared_remarks_only = 1` in `call_measures.csv` (from `text_scope = prepared_remarks_only` in the results logs) and tiered `official`. `summary_pre_post.csv` reports every measure with and without them (subset "excl. prepared-remarks-only": 0.7411% → 2.1247%, vs 2.1216% with them). [sp493/full_coverage/loews_prepared_remarks.py; call_measures.csv; summary_pre_post.csv]

### 3.7 Mag 7 and S&P 493 collection compared

| | Mag 7 | S&P 493 |
|---|---|---|
| Who collected | The students, by hand and with one-off scripts | Stage 1 by script (`sp493_pull.py`); stage 2 by one LLM agent per firm plus deterministic sweeps |
| First-choice source | Official IR transcript | Official IR transcript |
| Share of calls from official company text | 63 of 133 (47%), counting the archived Alphabet PDF | 1,193 of 10,509 (11.4%) |
| Motley Fool | 29 (22%) | 3,661 (34.8%) |
| Other third-party text sites | none | 5,610 (53.4%): ROIC, MarketBeat, stockanalysis, others |
| Machine transcripts / captions | 41 (31%): 19 Whisper, 22 YouTube captions | 45 (0.4%): Whisper of company audio |
| LLM-written Fool pages | not used | not used (1,802 "Tier B" pages set aside) |
| Rules shared | Never edit transcript text; never overwrite a raw file; every original cached with URL and hash; main earnings call only; same frozen filter [sp493/SEARCH_AND_PULL_METHOD.md §1] | same |

The Mag 7 are **not** in the S&P 493 ledger or `call_measures.csv`. The S&P 493 code touches the Mag 7 in one place: `sp493/analysis_full/summarize.py:94-120` re-runs the filter on the 133 raw Mag 7 files to produce `sp493/analysis_full/mag7_word_share.csv`, which supplies the Mag 7 sentence, core and word shares used in this brief (§10.9).

---

## 4. Integrity checks, ledger, quarantine

### 4.1 The ledger

S&P 493. `sp493/coverage/full_transcript_coverage.csv`: **10,846 rows** (493 firms × 22 quarters), 23 columns, built by `sp493/full_coverage/build_final_ledger.py` from the Fool coverage files, the per-firm results logs, the files on disk, the quarantine folder and the encoding log.

| Column | Definition |
|---|---|
| `ticker`, `security`, `cik`, `assigned_half` | From `universe.csv` |
| `calendar_year`, `calendar_quarter` | The slot (2021 Q1 – 2026 Q2) |
| `fiscal_period_label` | The source's own period label, e.g. `FY24_Q1` or `2024_Q3` |
| `call_date` | Call date as recorded. ISO `YYYY-MM-DD` for 10,395 of the 10,509 complete rows; free text for 92; blank for 22 |
| `eligibility_status` | `eligible`, `pre_ipo`, `not_yet_public`, `not_applicable` (§2.1) |
| `coverage_status` | Eligible rows only: `existing_complete` (3,658; canonical file is a Fool Tier A page from stage 1), `new_complete` (6,851), `unavailable_online` (18), `partial_only` (7), `quarantined` (1), `requires_review` (1). (`audio_available` and `needs_manual_obtainment` are possible values with no rows now.) Blank for ineligible rows |
| `transcript_quality` | Among eligible rows: `official_verbatim` (1,193), `official_machine_transcript` (45), `secondary_verbatim` (9,271), `partial` (6), `none` (21). `llm_summary_only` marks a slot whose only file is a Fool Tier B page |
| `canonical_file` | Repo-relative path of the one file counted for the slot |
| `source_publisher`, `source_url` | Publisher label and URL of the canonical file. Publisher labels are free text typed by many agents (164 distinct strings among complete rows; e.g. ROIC appears as "ROIC AI (roic.ai)", "ROIC AI", "ROIC.ai", "Roic AI", …) |
| `secondary_source_url` | URLs of other versions of the same call |
| `search_evidence` | The searches run for the slot, joined with " \| " |
| `notes` | Eligibility notes, corrections, history, encoding and source-limitation notes |
| `alternate_files` | Other files on disk for the slot, each tagged `[origin, quality, problem]` |
| `results_outcome` | The outcome the firm's results log gives |
| `encoding_status`, `encoding_repaired_file` | `repaired_copy` and the path of the repaired copy, where one exists (984 complete rows); `requires_review` stays visible on the 2 files accepted with an encoding note (PEG 2022 Q2, RVTY 2024 Q3) |
| `audio_url` | Official audio/webcast URL where the slot has one |
| `unresolved_reason` | Why an open slot is open |

### 4.2 Every integrity check

| Check | Logic | Caught | Resolution | Source |
|---|---|---|---|---|
| **Claimed files exist** (`verify_claims.py`) | Every `new_complete` row of every results log names a file that exists and is not under `quarantine/`; every universe firm has a results log | On the machine that holds all the text: 0. On the audit machine today: 18 missing files, all transcripts recovered on the other laptop on Nov 10 (output below). At the 2026-11-04 reconciliation: 6 "complete" claims reversed (empty, truncated, contaminated or wrong-company files) and the missing VRSN log rebuilt from 16 file headers | Corrected in the results logs with a `reconciliation` record | [ran: verify_claims.py; ISEF plan Part 2 §4; integrity_dispositions.csv] |
| **Wrong-company text** (`integrity_check.py`) | Company name, ticker or a known alias must appear in the first 6,000 characters of the body | 36 flags; all 36 dispositioned `false_positive_name_check` after review (e.g. Mondelez, Costco, Coherent files whose opening uses a different form of the name) | No change | [ran: integrity_check.py; integrity_dispositions.csv] |
| **Cross-agent file collisions** | Parallel agents sharing temp paths wrote another firm's text into a file | 19 files (CMS 18 official-text files that held Ameren/Best Buy calls; BDX 1 that held a Boston Scientific call) | Quarantined; all 19 re-collected (`replaced_by` filled) | [quarantine_manifest.csv] |
| **Source page carries another firm's call** | Found by read-check and the name check | 2 ROIC pages: CMI 2021 Q4 (Meritor), WST 2023 Q3 (Westrock Coffee). Plus 5 Loews URLs carrying CNA Financial or Loblaw calls, rejected before saving | Quarantined; URLs added to `rejected_source_urls.csv` (9 URLs) so the sweep never re-uses them; CMI and WST were re-sourced from stockanalysis on Nov 10 | [quarantine_manifest.csv; rejected_source_urls.csv] |
| **LLM-processed publisher text** | Regex for leaked transcription instructions (`Identify speakers: begin each`, `{thought`, …) | 2 ROIC pages: CBOE 2023 Q2, VST 2025 Q4 | Quarantined; VST re-sourced from stockanalysis on Nov 10; CBOE still open | [integrity_check.py:42-43; quarantine_manifest.csv] |
| **Exact duplicates** | Identical body hash | 44 files (MS 22, WTW 22), duplicate copies of valid files | Duplicates quarantined; originals kept as canonical. Current run: `duplicate bodies []` | [quarantine_manifest.csv; ran: integrity_check.py] |
| **Empty or short body** | No body, or fewer than 1,500 words | 3 files (AMGN 2025 Q1, 2025 Q3 empty; AMGN 2026 Q1 309 words) | Rejected, re-fetched as `*_refetch.md` | [integrity_dispositions.csv] |
| **Truncated start** | For secondary files: no call-opening wording in the first 1,500 characters, or Q&A wording in the first 600 | 6 files (AMGN 2025 Q4, BSX 2025 Q4, IRM 2025 Q1, MCHP FY23 Q2, SNA 2025 Q1 ×2); 1 false positive (LDOS 2025 Q2) | Downgraded to partial; slots `partial_only` or re-sourced | [integrity_dispositions.csv] |
| **Dropped paragraphs** (`audit_secondary.py`) | Re-read the source page, extract paragraphs with the validated extractor, require ≥ 98% of source paragraphs to appear in the saved file | 3,010 files audited: **54 defective** (stockanalysis 35: DHR, MKC, BMY; ROIC 19: SYK), 2,950 ok, 6 not judged (MarketBeat 403) | All 54 re-extracted and replaced (`defective_replaced`) | [sp493/coverage/audit_secondary.csv] |
| | **Coverage of that audit by site:** ROIC 2,842 files (all); stockanalysis 160 (all); **MarketBeat 8 attempted, 2 judged**. MarketBeat's 2,516 canonical files are unaudited against source; the 19 ROIC and stockanalysis files added on Nov 10 came after this audit | | | [audit_secondary.csv by host] |
| **Encoding** (`mojibake_scan.py`, `encoding_repair.py`) | Count UTF-8-read-as-cp1252 markers (`Ã.`, `Ä.`, `â€.`, `Â `) | 1,016 files logged: 454 with ≥ 3 markers (all secondary), 513 with 1–2, 49 official PDF extractions with single cp1252 bytes | 1,004 got a repaired **copy** in `raw_encoding_repaired/` (accepted only if no marker remains and the ASCII text is byte-identical); 12 `requires_review`, of which 2 were read by hand on Nov 10 and accepted as canonical (`ENCODING_ACCEPTED` in build_final_ledger.py: only punctuation or accented letters affected) and 10 are never canonical. Raw files untouched. The measure reads the repaired copy | [encoding_repair_log.csv; ran: mojibake_scan.py] |
| **Fool file/slot mismatch** | A Fool file's own header names a different call than its slot | 3 (BEN 2021 Q2, JCI 2021 Q2, PH 2021 Q3; filename clashes in the 2021 Q1–Q3 pull) | Rebuilt | [full_transcript_validation.md "Other checks"; README_TANUSH.md §7] |
| **Credential leak** | Strings from the git-ignored login file must not appear in any saved file | 0 | | [ran: integrity_check.py] |
| **Orphan files** | Files on disk no results row names | 23 at reconciliation (VRSN 16, AMCR 6, TEL 1), dispositioned `valid_unlogged_file` (22) | VRSN log created; others canonical or alternates | [integrity_dispositions.csv] |
| **Ledger invariants** | 10,846 unique rows; every eligible row has a status; no file canonical twice; no two complete slots of a firm share a call date | 0 | asserted at build time | [build_final_ledger.py, `assert` block] |
| **Third-party text vs official text** (`source_agreement.py`) | Word-level alignment of two versions of the same call | Not a pass/fail check; results in §8.8 | | |
| **Human read-check** | 15 random complete slots listed for a person to compare with the source | Not done (sheet unfilled) | | [sp493/coverage/readcheck_sample.md; TASK.md A9 "pending (human)"] |

`integrity_dispositions.csv` has 139 rows: `wrong_company_quarantined` 67 (the label covers all 67 quarantined files, including the 44 duplicates and 2 LLM-text files), `false_positive_name_check` 36, `valid_unlogged_file` 22, `truncated_start` 6, `invalid_empty` 2, `accepted_with_encoding_note` 2, and one each `invalid_truncated`, `contaminated`, `partial_official_script`, `false_positive_opening_check`.

### 4.3 Contents of `quarantine/`, `manual_inbox/`, `raw_encoding_repaired/`

| Folder | Files | Content |
|---|---:|---|
| `sp493/full_coverage/quarantine/` | 67 `.md` | Exact duplicates 44 (MS 22, WTW 22); wrong company from cross-agent temp-file collision 19 (CMS 18, BDX 1); wrong company on the source page 2 (CMI, WST); LLM-processed text 2 (CBOE, VST). 19 have a like-for-like replacement on file; CMI, WST and VST were later re-sourced from another site. None counted as complete. Manifest: `sp493/coverage/quarantine_manifest.csv` (67 rows: file, original path, slot, problem, SHA-256, replacement) |
| `sp493/full_coverage/manual_inbox/` | **does not exist** | Named in TASK.md for transcripts obtained by hand from library databases; none have been obtained |
| `sp493/full_coverage/raw_encoding_repaired/` | 1,006 | Repaired copies: `official_text/` 50, `secondary_verbatim/` 956. (The log lists 1,004 repaired copies; the 2-file difference was not traced.) 984 of the canonical complete transcripts are read from a repaired copy |

All three are git-excluded (local only).

### 4.4 `verify_claims.py`: full output

Run on the audit machine, 2026-11-14, from the repo root:

```
$ python sp493/full_coverage/verify_claims.py
6934 new_complete rows; 18 with a missing file; 0 pointing into quarantine
   ('CMI.json', 2021, 4, 'sp493/full_coverage/raw/secondary_verbatim/cmi/CMI_2021_Q4_secondary_verbatim.md')
   ('VMRK.json', 2023, 1, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2023_Q1_secondary_verbatim.md')
   ('VMRK.json', 2023, 2, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2023_Q2_secondary_verbatim.md')
   ('VMRK.json', 2023, 3, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2023_Q3_secondary_verbatim.md')
   ('VMRK.json', 2023, 4, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2023_Q4_secondary_verbatim.md')
   ('VMRK.json', 2024, 1, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2024_Q1_secondary_verbatim.md')
   ('VMRK.json', 2024, 2, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2024_Q2_secondary_verbatim.md')
   ('VMRK.json', 2024, 3, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2024_Q3_secondary_verbatim.md')
   ('VMRK.json', 2024, 4, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2024_Q4_secondary_verbatim.md')
   ('VMRK.json', 2025, 1, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2025_Q1_secondary_verbatim.md')
   ('VMRK.json', 2025, 2, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2025_Q2_secondary_verbatim.md')
   ('VMRK.json', 2025, 3, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2025_Q3_secondary_verbatim.md')
   ('VMRK.json', 2025, 4, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2025_Q4_secondary_verbatim.md')
   ('VMRK.json', 2026, 1, 'sp493/full_coverage/raw/secondary_verbatim/vmrk/VMRK_2026_Q1_secondary_verbatim.md')
   ('VST.json', 2025, 4, 'sp493/full_coverage/raw/secondary_verbatim/vst/VST_2025_Q4_secondary_verbatim.md')
   ('WST.json', 2023, 3, 'sp493/full_coverage/raw/secondary_verbatim/wst/WST_2023_Q3_secondary_verbatim.md')
   ('ZBRA.json', 2025, 2, 'sp493/full_coverage/raw/secondary_verbatim/zbra/ZBRA_2025_Q2_secondary_verbatim.md')
   ('ZBRA.json', 2025, 4, 'sp493/full_coverage/raw/secondary_verbatim/zbra/ZBRA_2025_Q4_secondary_verbatim.md')
493 results logs for 493 firms; firms without a log: []
```

**How to read this.** The 18 "missing" files are the third-party transcripts recovered on the other laptop on Nov 10. Third-party text is deliberately not in git, so a machine has them only if they were copied over. On Nov 10, before that recovery, the same command printed `6915 new_complete rows; 0 with a missing file; 0 pointing into quarantine` on this machine. The committed validation report (`sp493/coverage/full_transcript_validation.md`, built where the files exist) is the place to read the zero-missing result for the current ledger.

**What it verifies:** (1) each results-log row with `outcome == "new_complete"` names a file that exists on disk; (2) none of those files is inside `quarantine/`; (3) all 493 universe firms have a results log. **What it does not verify:** file content, call identity, counts in any email or draft, the ledger itself (6,934 results rows vs 6,851 `new_complete` ledger rows: the ledger keeps a Fool Tier A file as canonical where both exist), or any analysis number.

`integrity_check.py` output today (abridged; it scans the 7,098 raw files on this machine):

```
files 7098 {'official_machine_transcript': 45, 'official_text': 1273, 'secondary_verbatim': 5780}
suspect 33
   ... (33 flags, each with its recorded disposition)
unreviewed suspects 0
duplicate bodies []
credential hits in raw files []
5696 ('new_complete', 'secondary_verbatim')
1193 ('new_complete', 'official_verbatim')
207 ('pre_ipo', 'none')
164 ('unavailable_online', 'none')
45 ('new_complete', 'official_machine_transcript')
10 ('requires_review', 'none')
7 ('partial_only', 'partial')
4 ('audio_available', 'none')
```

Tests on `main`, run 2026-11-14 on the audit machine (Windows): `python -m unittest discover -s tests` → `Ran 64 tests … FAILED (errors=1, skipped=1)`. The suite grew from 31 to 64 tests with `test_run_measure.py`, `test_tokenizer.py` and `test_check_tokenizer.py`. The one error is in the tokenizer tests: a subprocess call to `sp493/model/tokenizer.py` exits with status 1 on this machine. Cause not traced (UNVERIFIED; the script's own usage lines assume a Unix path, `.venv/bin/python`). The skip needs `statsmodels`. `pytest` is not installed in `.venv`.

### 4.5 Mag 7 integrity checks

The Mag 7 corpus has no ledger of this kind (133 files, all present). Its checks are in the canonical build and the "Gate 4" validation [earnings_calls_canonical/gate4_validation.json, GATE4_VALIDATION_REPORT.md, build_validation.json; all on the **base 116-call build**; no Gate 4 run exists for the 133-call build]:

| Check | Logic | Result |
|---|---|---|
| Coverage against the frozen scope | `earnings_call_scope.py` writes `earnings_calls/coverage_manifest.csv`: every expected firm-quarter has a file | 133 of 133 in the extended build |
| Verbatim check | every stored unit must be found in its source file once whitespace and known page furniture are removed | 0 failures in 9,884 AI rows; 1 failure in 54,350 units (a non-AI Meta 2022 Q3 unit) |
| Duplicate ids | | 0 |
| Speaker attribution | inline labels left inside turns are corrected in the canonical build | 176 AI-unit speaker corrections; 69 AI rows from `meta_2022_Q2` and `meta_2022_Q3` marked `unverified_raw_label_misplacement` [earnings_calls/ACQUISITION_LOG_GATE4_ERRATUM.md] |
| Filter vs an independent teammate filter | overlap of flagged text on the 105 calls both cover (neither is validated) | 93.4% of core-term units overlap a teammate passage; 96.7% of teammate passages contain a canonical unit; weak-only units 26.6% |
| Human review | 150-row sample sheet | blank (§9.8) |

The report labels all of this "mechanical checks run by code; NOT human validation".

---

## 5. Text processing

The Mag 7 and the S&P 493 share one sentence splitter and one classifier. They differ in the parser that turns a transcript file into speaker turns and sections.

All text processing for the S&P 493 measure is in two files: the frozen `filter_earnings_calls.py` (parsers, sentence splitter, classifier) and `sp493/analysis_full/run_measure.py` (routing, a generic reader for layouts the filter cannot parse, word counts).

### 5.1 Which parser reads which file

`run_measure.measure()` asks the filter's `detect_format()` for the layout. If it is one of `fool`, `factset`, `captions`, the filter's own parser is used; otherwise `generic_turns()` in `run_measure.py` is used [sp493/analysis_full/run_measure.py:182-207].

Layout detection [filter_earnings_calls.py:814-828] (the first three branches never fire for S&P 493 folders, which are tickers):

```python
def detect_format(company, meta_text, body_lines):
    body = "\n".join(body_lines[:400])
    if company == "meta":
        return "meta"
    if company == "microsoft":
        return "msft"
    if company == "alphabet":
        return "alphabet"
    if "callstreet" in body.lower():
        return "factset"
    if "Motley Fool" in meta_text or "Prepared Remarks:" in body:
        return "fool"
    if any(SEGMENT.match(l) for l in body_lines[:20]):
        return "captions"
    raise ValueError(f"unknown transcript format for {company}")
```

Parser actually used, measured calls [ran: snippet on call_measures.csv, column `parser`]:

| Parser | Fool | Official | Secondary | Machine | All |
|---|---:|---:|---:|---:|---:|
| `filter:fool` (filter's Motley Fool parser) | 3,661 | | | | 3,661 |
| `filter:factset` (filter's FactSet CallStreet parser, after page lines are dropped) | | 395 | | | 395 |
| `filter:captions` (filter's `[mm:ss]` caption parser) | | | **251** | 45 | 296 |
| `generic` (`run_measure.generic_turns`) | | 788 | 5,339 | | 6,127 |
| `generic (fallback)` (filter parser raised an error or returned nothing) | | 10 | 2 | | 12 |
| **All** | 3,661 | 1,193 | 5,592 | 45 | 10,491 |

**Mag 7 parsers.** The Mag 7 files go through `filter_earnings_calls.process_file`, which uses the same `detect_format` with all six branches live [filter_earnings_calls.py; unit types from build_earnings_call_canonical.py:246-251]:

| Format | Parser function (lines) | Used for | Speaker rule | Q&A start rule |
|---|---|---|---|---|
| meta | `parse_meta` (372-436) | Meta IR PDFs (19 calls) | "Name, Title" header lines; inline "Name:" | first Operator turn after management has spoken |
| msft | `parse_msft` (449-475) | Microsoft IR (19) | ALL-CAPS "NAME:" labels | transition phrase ("let's move to the Q&A") |
| alphabet | `parse_alphabet` (667-717) | Alphabet IR PDFs (19), some extracted one word per line | inline "Name, Title:" / "Name (Firm):" | first Operator turn after management |
| factset | `parse_factset` (490-533) | Nvidia FY26 Q1 on (6) | dotted rule, name line, title line | "QUESTION AND ANSWER SECTION" header |
| fool | `parse_fool` (545-609) | Apple 6, Nvidia 12, Tesla 11 | "Name -- Title" lines and the participant roster | "Questions & Answers:" header, else phrase |
| captions | `parse_captions` (740-807) | Amazon 19 (Whisper), Apple 13, Tesla 8, Nvidia 1 (YouTube) | none (`Speaker not labeled`) | a firm-specific phrase in `QA_MARKERS` |

The canonical Mag 7 build adds two speaker corrections on top (`build_earnings_call_canonical.py:195-239`). **None of the three firm-specific parsers (meta, msft, alphabet) is ever used in the S&P 493**, and the S&P 493's generic reader is never used for the Mag 7. The two samples share only the Fool, FactSet and caption parsers.

### 5.2 Speakers: operators, executives, analysts

- **Speaker roles are not used in any measure in this brief, for either sample.** The Mag 7 canonical dataset does store a speaker and a speaker role for each AI unit (`speaker`, `speaker_role` in `earnings_call_sentences.csv`), but no share is computed by speaker.
- **`call_measures.csv` has no speaker field.** For the S&P 493 the only structure kept is the section (prepared remarks vs Q&A).
- The filter's Fool and FactSet parsers do attach speaker names and titles to turns (Fool: `Name -- Title` lines and the closing "Call participants:" roster; FactSet: name line then title line after a dotted rule) [filter_earnings_calls.py:540-609, 490-533], but `run_measure.py` discards them.
- The generic reader labels every turn `Speaker not labeled` and **deletes speaker-label lines** so that names and titles are not counted as sentences [run_measure.py:108-120, 150-157]:

```python
def is_label(line, block_has_more):
    """A speaker-label line: short, title-like, no sentence punctuation (e.g. 'Hans Vestberg Verizon
    Communications Inc. - Chairman & CEO', 'Operator', 'Jane Doe, CFO [00:01:23]')."""
    s = line.strip()
    if s in ("Operator", "Operator:"):
        return True
    words = s.split()
    if not words or len(words) > 12 or fec.TERMINAL.search(s) or SENT_INSIDE.search(s):
        return False
    if TIMESTAMP.search(s) or s.endswith(":"):
        return True
    caps = sum(w[:1].isupper() or not w[:1].isalpha() for w in words) / len(words)
    return block_has_more and caps >= 0.6
```

- **Operator lines are not removed.** What the operator says ("Our first question comes from…") stays in the text and counts in the denominator, in every parser. Only the label line "Operator" is dropped.
- **Safe-harbor boilerplate is not removed.** The filter has a `SAFE_HARBOR` pattern, but it only adds a flag to a sentence that is already AI; it never excludes a sentence [filter_earnings_calls.py:181-183, 215-216].
- Analysts vs executives: not distinguished. Analyst questions are in the Q&A section and count like any other sentence.

**Page furniture removed since Nov 11 (commit `d3f73160`).** A Nov 10 audit by the authors found that page headers and footers were reaching the units: "without this, page furniture reached more than 6,000 units in 396 official calls; the generic reader likewise drops Refinitiv/LSEG/S&P page footers and counts repeated lines with whitespace collapsed (8,271 more units in 323 calls)" [run_measure.py docstring]. Two changes in `run_measure.py` (the filter file itself is unchanged and still hash-checked):
- FactSet files: `drop_factset_page_lines()` removes CallStreet footers, running headers that put the company and "Corrected Transcript" on one line, repeated company lines, bare "Q"/"A" role markers and a merged disclaimer, while following the parser's speaker name/title state so that a dropped line never turns a line of speech into a name. The count is written to `parse_flags` ("N FactSet page header/footer lines dropped before parsing": 404 calls).
- Generic reader: `FURNITURE` gains Refinitiv/LSEG consent lines and S&P Global footers, and repeated-line detection now collapses whitespace first.
- Tests: `tests/test_run_measure.py` (new).
- Effect: 8,373 fewer units in total; only official-tier calls change; the headline moves in the third decimal (§8.1).

What the generic reader removes before splitting [run_measure.py, `generic_turns`]: everything after a `DISCLAIMER` line in the second half of the file; page furniture matching `FURNITURE` (vendor URLs, "STREETEVENTS", copyright lines, page numbers); any line of ≤ 15 words with no sentence-ending punctuation that repeats 3 or more times in the file (running headers); everything before a `PRESENTATION` / `PREPARED REMARKS` / `MANAGEMENT DISCUSSION SECTION` header (cover page and participant list).

### 5.3 Prepared remarks vs Q&A

| `section_method` | Rule | Calls |
|---|---|---:|
| `filter parser` | Fool: the `Questions & Answers:` header (else the phrase rule). FactSet: the `QUESTION AND ANSWER SECTION` header | 4,056 |
| `explicit Q&A header` | Generic reader: a line matching `QUESTIONS AND ANSWERS`, `QUESTION-AND-ANSWER (SESSION)`, `Q&A (SESSION)` | 474 |
| `Q&A phrase (filter markers)` | No header: Q&A starts at the sentence containing the first match of the filter's "fool" or "nvidia" Q&A phrases (e.g. "first question", "question comes from", "let's go to the Q&A") | 5,685 |
| `none` | No Q&A start found: **all text counted as prepared remarks** | 276 |

[ran: snippet on call_measures.csv; run_measure.py:49-59, 136-166; filter_earnings_calls.py:313-348]

**Failure rate of the split.** 344 of 10,491 measured calls (3.3%) have zero Q&A units: 276 with `section_method = none` plus 68 Fool calls flagged "Q&A start not detected" [ran: snippet; `units_qa == 0`]. By tier: fool 68 of 3,661 (1.9%), official 65 of 1,193 (5.4%; includes the 16 prepared-remarks-only rows), secondary 207 of 5,592 (3.7%), machine 4 of 45. The "first question" phrase rule is used for 54% of calls and has not been checked against hand-marked Q&A starts.

### 5.4 Sentence splitter

Library: **nltk `PunktTokenizer("english")`** (nltk 3.10.2 recorded in `sp493/ENVIRONMENT.txt` and installed), with 38 extra abbreviation types. No other custom rules (no special handling of numbers). [filter_earnings_calls.py:47, 67-82]

```python
# Abbreviations Punkt must not treat as sentence ends (lowercase, no final dot).
ABBREVIATIONS = {
    "u.s", "u.k", "inc", "vs", "mr", "mrs", "ms", "dr", "no", "e.g", "i.e",
    "approx", "a.i", "corp", "co", "ltd", "jr", "sr", "st", "dept", "fig",
    "est", "cf", "al", "p.m", "a.m", "jan", "feb", "mar", "apr", "jun", "jul",
    "aug", "sep", "sept", "oct", "nov", "dec",
}

_punkt = PunktTokenizer("english")
_punkt._params.abbrev_types.update(ABBREVIATIONS)


def split_sentences(text, unit_mode="punkt"):
    if unit_mode == "lines":
        return [s.strip() for s in text.split("\n") if s.strip()]
    return [s.strip() for s in _punkt.tokenize(text) if s.strip()]
```

Before splitting, the lines of a turn are joined with single spaces; a line ending in a single hyphen is joined to the next with no space (PDF line-wrap inside a compound word) [filter_earnings_calls.py:246-259].

Sentences never cross a speaker turn (splitting is done turn by turn) [run_measure.py:210-216].

The code calls the result a **"unit"**, not a sentence, because for caption-format files a unit can be a caption line (§5.6). For the 10,195 S&P 493 calls not read by the caption parser, a unit is always a Punkt sentence. The Mag 7 canonical build names four unit types: `sentence` (Punkt sentence from a text transcript), `caption_sentence` (Punkt sentence from punctuated YouTube captions), `whisper_unit` (sentence-like piece of a Whisper transcript) and `caption_segment` (one ~30-second caption line from unpunctuated captions). A Mag 7 call is "comparable to sentences" only if all its units are `sentence` or all are `caption_sentence`: 106 of 133 calls [build_earnings_call_canonical.py:246-251, 502].

### 5.5 Units and words per call

S&P 493 rows: measured calls, from `call_measures.csv` columns `units` and `words`. Mag 7 row: from `sp493/analysis_full/mag7_word_share.csv` [ran: snippet].

| Source | Calls | Mean units | Median units | Mean words | Median words | Words per unit |
|---|---:|---:|---:|---:|---:|---:|
| Fool | 3,661 | 528.3 | 524 | 8,903 | 8,927 | 16.85 |
| ROIC | 2,823 | 487.1 | 492 | 8,427 | 8,601 | 17.30 |
| MarketBeat | 2,516 | 532.3 | 534 | 8,939 | 9,134 | 16.79 |
| stockanalysis | 128 | 487.0 | 496 | 8,130 | 8,290 | 16.69 |
| Other | 125 | 524.8 | 519 | 9,205 | 8,964 | 17.54 |
| Official | 1,193 | 510.4 | 516 | 8,691 | 8,869 | 17.03 |
| Machine | 45 | 485.5 | 517 | 8,194 | 8,924 | 16.88 |
| All S&P 493 | 10,491 | 515.4 | 517 | 8,751 | 8,876 | 16.98 |
| Mag 7 (106 sentence-comparable calls) | 106 | 501.2 | 497 | 8,697 | 8,644 | 17.35 |

S&P 493 corpus totals: **5,407,402 units and 91,803,176 words** in 10,491 calls (5,415,775 units before the Nov 11 page-furniture fix). Mag 7, all 133 calls: 61,973 units and 1,137,593 words as re-parsed by `summarize.py` (the canonical dataset records 61,961 units; the 12-unit difference is discussed in §10.9).

Is sentence length or count systematically different by source? Words per unit range from 16.69 to 17.54 across sources (a spread of 5%). Median units per call range from 492 (ROIC) to 534 (MarketBeat). ROIC calls are about 7% shorter in units and 4–6% shorter in words than Fool or MarketBeat calls; the cause was not investigated (firm mix, period mix and text differences are all possible). Where the same call is read from two sources, unit counts differ: e.g. for the first row of `source_agreement_pairs.csv`, 536 units from the Fool file vs 671 from the Quartr-site file of the same call (the Fool parser and the generic reader segment turns differently).

Extremes: 134 calls have fewer than 150 units (MarketBeat 91, stockanalysis 19, official 18, ROIC 4, Fool 2); 12 have more than 1,200. **Most of the very short MarketBeat calls are a parsing fault, not short calls** (§5.6).

### 5.6 Known parsing faults (found during this audit; EXPLORATORY scratch checks)

**(a) 251 MarketBeat transcripts are read by the caption parser.** Their first 20 body lines contain a line that starts with `[mm:ss]`, so `detect_format` returns `captions`. That parser is built for machine transcripts: it keeps only lines that begin with a timestamp, labels the file "YouTube auto-captions, no speaker labels", sets `machine = True` (so lower-case "ai" counts as AI), and for text with few sentence-ending marks treats each line as one unit. 19 firms are affected: EG 22, EIX 19, HWM 19, INCY 19, MET 19, NEM 19, RSG 19, SO 19, SWK 19, NTRS 18, DOC 16, ALGN 7, NKE 7, ROL 7, CVX 6, MO 6, SPG 5, HIG 4, OMC 1 [ran: snippet on call_measures.csv, parser = filter:captions and source_tier = secondary].

For each measured call the audit compared the words in the classified units with the words in the file body [ran: scratch script wordloss.py]:

| Parser | Calls | Median share of body words that reach the units | Calls below 50% |
|---|---:|---:|---:|
| `filter:fool` | 3,661 | 95.2% | 0 |
| `generic` | 6,109 | 97.6% | 0 |
| `filter:factset` | 395 | 85.6% | 0 |
| `filter:captions` (all) | 296 | 94.6% | 94 |
| of which MarketBeat | 251 | 95.2% | **94** |

**94 MarketBeat calls keep less than half of their text** (down to 1.7%): EG 22, HWM 19, MET 19, RSG 19, NKE 7, ROL 7, OMC 1. (Before the Nov 11 fix, 4 IDEXX official files were also below half; they no longer are.) Examples: MET 2022 Q1 is 1 unit and 645 words out of a 9,252-word body; NKE 2025 Q3 is 80 units and 152 words out of 8,950. This fault is **not** addressed by the Nov 11 fix and is still present on `main`. The other 157 caption-parsed MarketBeat calls keep ≥ 90% of their words but are still classified with the machine-transcript "ai" rule and have all text in "prepared remarks" (183 of the 251 carry "Q&A start not detected"; the other 68 are flagged "unpunctuated captions: units are ~30s caption segments").

These calls are in every S&P 493 headline number. Their effect is in §8.11: removing the 94 worst calls moves the levels from 0.742% → 2.128% to 0.668% → 2.036% and leaves the difference unchanged.

**(b) 18 Bio-Techne (TECH) ROIC files parse to zero units** and are excluded (§2.5). Cause not traced.

**(c) 12 calls fell back to the generic reader** (10 official files, 2 secondary) because the filter's FactSet parser raised `AttributeError` or a filter parser returned nothing.

**(d) FactSet-layout official files keep a median 85.6% of body words** (after the furniture fix) (the cover page, participant list and disclaimer are dropped by design; the source-agreement script also notes that FactSet running page headers are left inside sentences by the filter's FactSet parser [sp493/analysis_full/source_agreement.py:20-22]).

**(e) Machine transcripts keep a median 81.0%** of body words (the timestamps are counted as body words in this comparison, so this overstates the loss).

Parse flags: 943 of 10,491 measured calls carry a non-empty `parse_flags` value; 404 of those are the informational "FactSet page header/footer lines dropped" note [ran: snippet].

The word-loss comparison above covers the 10,473 measured calls whose file is on the audit machine (it excludes the 18 recovered on the other laptop).

### 5.7 Word tokenization (for the word-based measure)

One regular expression, applied to each unit's text [run_measure.py:48]:

```python
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’&.-]*")
```

A word starts with a letter or digit and continues through letters, digits, apostrophes, `&`, `.` and `-`. So "A.I.", "Q&A", "AI-powered", "3.5" and "don't" are one word each. No lower-casing, stemming or stop-word removal. `words` in `call_measures.csv` is the sum over the call's units, so it counts only text that reached the units.

---

## 6. The AI dictionary and filter

Everything in this section is in one file, **`filter_earnings_calls.py`** at the repo root (1,184 lines; SHA-256 `3a9b355c…08dd0`). **The same file, unchanged, classifies the Mag 7 and the S&P 493**, so everything in §6.1–§6.6 applies to both samples. Two things differ in how it is called: the Mag 7 passes the firm folder name, which switches bare "model" off for Tesla and Apple (§6.4), and the S&P 493 run sets the machine-transcript flag for 251 MarketBeat files by mistake (§5.6). It is a set of regular expressions; there is no model, no TF-IDF, no embedding and no context window.

### 6.1 The tiers at a glance

| Tier | Code name | Effect | Counted in headline `ai_share`? | Counted in core-only and word shares? |
|---|---|---|---|---|
| **Core** | `CORE_TERMS` (23 named patterns) | Unit is AI | Yes | Yes |
| Machine-only "ai" | `MACHINE_AI` | In caption-format files only, lower-case "ai" also counts as a core hit | Yes | Yes |
| **Weak** | `WEAK_TERMS` (12 named patterns) | Unit is AI **even with no core term**; flagged `uncertain` ("weak-only") | **Yes** | No |
| **Borderline: automation** | `AUTOMATION_TERMS` | Only if no core or weak term: unit is `auto`, not AI | No (denominator only) | No |
| **Borderline: infrastructure** | `INFRA_TERMS` | Only if no core, weak or automation term: unit is `infra`, not AI | No (denominator only) | No |
| Out | | Everything else | No | No |

There are no other tiers. "Weak-only" means: at least one weak term matched and no core term matched, in the same unit (sentence). The test is per sentence; neighbouring sentences are never consulted.

### 6.2 Core terms, verbatim [filter_earnings_calls.py:89-132]

`_rx(pattern)` compiles case-insensitively unless `cs=True` (case-sensitive).

```python
def _rx(pattern, cs=False):
    return re.compile(pattern, 0 if cs else re.IGNORECASE)


# Core terms: a hit puts the sentence in the AI set, no flag.
CORE_TERMS = [
    ("AI", _rx(r"(?<![A-Za-z])AIs?(?![A-Za-z])", cs=True)),
    ("A.I.", _rx(r"(?<![A-Za-z])A\.I\.")),
    ("artificial intelligence", _rx(r"\bartificial (?:general )?intelligence\b")),
    ("GenAI/OpenAI/xAI", _rx(r"\b(?:GenAI|OpenAI|xAI)\b", cs=True)),
    ("OpenAI/ChatGPT (any case)", _rx(r"\bopen ?ai\b|\bchat ?gpt\b")),
    ("x.ai / Character.ai", _rx(r"\bx\.ai\b|\bcharacter\.ai\b|\bXAi\b")),
    ("Apple Intelligence", _rx(r"\bapple intelligence\b")),
    ("generative", _rx(r"\bgenerative\b")),
    ("agentic", _rx(r"\bagentic\b")),
    ("machine learning", _rx(r"\bmachine[- ]learning\b")),
    ("deep learning", _rx(r"\bdeep[- ]learning\b")),
    ("neural network", _rx(r"\bneural (?:net|nets|network|networks|engine|engines)\b")),
    ("LLM", _rx(r"\bLLMs?\b", cs=True)),
    ("language model", _rx(r"\b(?:large )?language models?\b")),
    ("ML model phrase", _rx(
        r"\b(?:foundation(?:al)?|frontier|reasoning|multimodal|diffusion|"
        r"open[- ]source|open[- ]weights?|ranking|recommendation|retrieval|"
        r"ML|trained|video[- ]generation|image[- ]generation|world)\s+models?\b")),
    ("training/inference compute", _rx(
        r"\b(?:training|inference)\s+(?:compute|clusters?|runs?|workloads?|"
        r"capacity|infrastructure|chips?|costs?|demand|tokens?|requests?)\b|"
        r"\bmodels?\s+(?:training|inference)\b|\btrain(?:ing|ed)?\s+(?:\w+\s+){0,3}models?\b")),
    ("parameter model", _rx(
        r"\bparameters?\s+models?\b|\b\d+(?:\.\d+)?\+?\s?(?:B|billion|trillion|T)\+?\s+parameters?\b")),
    ("superintelligence", _rx(r"\bsuperintelligen(?:ce|t)\b")),
    ("AGI", _rx(r"\bAGI\b", cs=True)),
    ("chatbot", _rx(r"\bchat ?bots?\b")),
    ("computer vision / NLP", _rx(r"\bcomputer vision\b|\bnatural language processing\b|\bNLP\b")),
    # Named AI products, models, labs, AI chips (case-sensitive).
    ("named AI product", _rx(
        r"\b(?:ChatGPT|Copilots?|Gemini|Gemma|Bard|Llama|Claude|Anthropic|"
        r"Bedrock|Trainium\d?|Inferentia\d?|TPUs?|Nova|Amazon Q|Q Developer|"
        r"DeepMind|DeepSeek|Grok|Mistral|Perplexity|NotebookLM|Imagen|Veo|"
        r"Midjourney|Stable Diffusion|Sora|Phi|Phi-\d|NIMs?|NeMo|TensorRT|GR00T|"
        r"MTIA|Maia|MAI|Emu|Movie Gen|Segment Anything|Stargate|AlphaFold|Dojo)\b|"
        r"\bTraining and Inference Accelerator\b", cs=True)),
    ("named AI product (any case)", _rx(r"\bcopilots?\b|\bgemini\b|\banthropic\b|\bdeepseek\b")),
]
```

In plain words, the core list is:
- **The token "AI" / "AIs", upper case only** (not preceded or followed by a letter); "A.I."; "artificial intelligence" / "artificial general intelligence".
- "GenAI", "OpenAI", "xAI" (case-sensitive); "open ai" / "openai", "chat gpt" / "chatgpt" (any case); "x.ai", "character.ai"; "Apple Intelligence".
- "generative"; "agentic"; "machine learning"; "deep learning"; "neural net(s)/network(s)/engine(s)"; "LLM(s)" (case-sensitive); "(large) language model(s)".
- "X model(s)" where X is foundation(al), frontier, reasoning, multimodal, diffusion, open-source, open-weight(s), ranking, recommendation, retrieval, ML, trained, video-generation, image-generation, world.
- "training/inference" followed by compute, cluster(s), run(s), workload(s), capacity, infrastructure, chip(s), cost(s), demand, token(s), request(s); "model(s) training/inference"; "train/training/trained" followed within three words by "model(s)".
- "parameter(s) model(s)"; a number followed by B/billion/trillion/T "parameter(s)".
- "superintelligence/superintelligent"; "AGI" (case-sensitive); "chatbot(s)" / "chat bot(s)"; "computer vision"; "natural language processing"; "NLP".
- **Named products, case-sensitive:** ChatGPT, Copilot(s), Gemini, Gemma, Bard, Llama, Claude, Anthropic, Bedrock, Trainium, Inferentia, TPU(s), Nova, Amazon Q, Q Developer, DeepMind, DeepSeek, Grok, Mistral, Perplexity, NotebookLM, Imagen, Veo, Midjourney, Stable Diffusion, Sora, Phi, Phi-N, NIM(s), NeMo, TensorRT, GR00T, MTIA, Maia, MAI, Emu, Movie Gen, Segment Anything, Stargate, AlphaFold, Dojo, "Training and Inference Accelerator".
- Any case: copilot(s), gemini, anthropic, deepseek.

The named-product list was written for the Mag 7. Not in it (noted in `sp493/AUDIT_LOG.md` §9 as a gap for Advik to decide): Salesforce "Einstein". Also absent: Watson, watsonx, Agentforce, "GPT" on its own, "predictive", "analytics".

### 6.3 Machine-transcript rule, false-positive guards and flags [filter_earnings_calls.py:134-137, 175-189]

```python
# Only for machine transcripts (Whisper / YouTube captions), where casing is
# unreliable: "ai"/"Ai" is AI. In official/human transcripts lowercase "ai"
# is logged as a false-positive candidate instead.
MACHINE_AI = _rx(r"(?<![A-Za-z])ai'?s?(?![A-Za-z])")
...
# Lowercase/mixed-case "ai" tokens that the case-sensitive AI rule rejects;
# counted as false positives. Titles before "Ai" (a surname) likewise.
FALSE_POSITIVE_AI = _rx(r"(?<![A-Za-z])(?:ai|Ai|aI)s?(?![A-Za-z])", cs=True)
AI_COMPANY_DOMAIN = _rx(r"\bx\.ai\b|\bcharacter\.ai\b|\bXAi\b")
SURNAME_AI = _rx(r"\b(?:Mr|Ms|Mrs|Dr)\.\s+Ai\b", cs=True)

SAFE_HARBOR = _rx(
    r"forward[‐-]looking statements?|safe harbor|undertake no obligation|"
    r"could cause (?:actual )?results to differ|differ materially")

CONTEXT_DEPENDENT = _rx(
    r"^(?:(?:And|So|But|Now|Well|Yes|Yeah|Okay|OK)[,]?\s+)?"
    r"(?:It|It's|It’s|This|That|That's|That’s|These|Those|They|They're|They’re|Them|Which)\b"
    r"(?!\s+(?:month|year|quarter|week|morning|afternoon|time|fall|spring|summer|winter)\b)",
    cs=True)
```

- `SURNAME_AI`: "Mr./Ms./Mrs./Dr. Ai" is blanked before matching (the only text removed before classification).
- `SAFE_HARBOR`, `CONTEXT_DEPENDENT` and `LONG_WORDS = 150` add **flags** to units already classed AI. They never change the class and are not used in any S&P 493 measure (`run_measure.py` keeps only the `uncertain` flag).
- `machine=True` is passed when the file's detected format is `captions`. In the S&P 493 run that is the 45 machine transcripts **and 251 MarketBeat transcripts** (§5.6).

### 6.4 Weak terms, verbatim [filter_earnings_calls.py:139-167]

```python
# Weak terms: a hit (with no core hit) includes the sentence with ⚑ uncertain.
MODEL_BARE = _rx(
    r"(?<!business )(?<!operating )(?<!financial )(?<!revenue )(?<!pricing )"
    r"(?<!subscription )(?<!economic )(?<!cost )(?<!delivery )(?<!hybrid )"
    r"(?<!partnership )(?<!retail )(?<!franchise )(?<!go-to-market )(?<!role )"
    r"(?<!licensing )(?<!monetization )(?<!consumption )(?<!distribution )"
    r"(?<!sales )(?<!service )(?<!services )(?<!margin )(?<!pricing )"
    r"\bmodels?\b(?!\s+(?:year|[3SXY]\b|lineup))")
WEAK_TERMS = [
    ("AI accelerator name", _rx(
        r"\b(?:Blackwell|Hopper|Rubin|GB[23]00|[AHB]100|H20|H200|DGX|HGX|NVLink|CUDA)\b", cs=True)),
    ("AI platform name", _rx(
        r"\b(?:Foundry|Fairwater|Omniverse|Cosmos|Isaac|Dynamo|Siri|Private Cloud Compute)\b", cs=True)),
    ("Meta ads-model name", _rx(r"\b(?:GEM|Andromeda|Lattice)\b", cs=True)),
    ("agent", _rx(r"\bagents?\b")),
    ("inference", _rx(r"\binferenc\w*")),
    ("tokens", _rx(r"\btokens?\b")),
    ("algorithm", _rx(r"\balgorithm\w*")),
    ("recommendation system", _rx(r"\brecommendation (?:systems?|engines?)\b")),
    ("model architecture/performance", _rx(
        r"\bmodels?\s+(?:architecture|performance|capabilit\w+|weights|parameters)\b")),
    ("model (bare)", MODEL_BARE),
    ("Alexa", _rx(r"\bAlexa\b", cs=True)),
    ("autonomous driving", _rx(
        r"\bWaymo\b|\bself[- ]driving\b|\bautonom\w+|\bFSD\b|\bAutopilot\b|"
        r"\brobo[- ]?taxi\w*|\bCybercab\b")),
]
# Weak terms switched off per company because they mean something else there.
WEAK_OFF = {"tesla": {"model (bare)"}, "apple": {"model (bare)"}}   # car / device models
```

**"model (bare)" exclusion rules.** The word "model"/"models" is a weak hit **unless**:
- it is immediately preceded by one of these 23 words: business, operating, financial, revenue, pricing, subscription, economic, cost, delivery, hybrid, partnership, retail, franchise, go-to-market, role, licensing, monetization, consumption, distribution, sales, service, services, margin; or
- it is immediately followed by "year", "3", "S", "X", "Y" (Tesla models) or "lineup".

These are the only false-positive exclusion patterns in the filter. There is no exclusion for, e.g., "automatic renewal" (not needed: "automat…" is borderline, not AI), "capital-light model", "funding model", "credit model", "risk model", "valuation model", "model portfolio", "our model" (an analyst's spreadsheet), "insurance agent", "transfer agent", "paying agent", "autonomous" in a non-driving sense ("autonomous business units"), "tokens" (loyalty), or "algorithm" in general.

**`WEAK_OFF` fires only in the Mag 7.** It is keyed on the folder names `tesla` and `apple`, so in the Mag 7 run bare "model" is not a weak term for those two firms (car models, device models). S&P 493 folders are tickers, so there bare "model" is a weak hit for every firm, including carmakers (Ford, GM). This is one reason the weak-only share of AI sentences is far higher in the S&P 493 than in the Mag 7 (§6.10). [filter_earnings_calls.py:167, 209-210; run_measure.py:285]

Weak names written for the Mag 7 that also match ordinary words in the wider index: Foundry, Cosmos, Isaac, Dynamo, Lattice, GEM, Andromeda, Rubin, Hopper, DGX (which is also Quest Diagnostics' ticker).

### 6.5 Borderline terms, verbatim [filter_earnings_calls.py:169-173]

```python
AUTOMATION_TERMS = _rx(r"\bautomat\w*|\brobot\w*|\bOptimus\b|\bhumanoid\w*")
INFRA_TERMS = _rx(
    r"\bGPUs?\b|\bdata ?cent(?:er|re)s?\b|\bcap ?ex\b|\bcapital expenditures?\b|"
    r"\baccelerated computing\b|\bcompute\b|\bservers?\b|\bsupercomput\w+|"
    r"\baccelerators?\b|\binfrastructure\b")
```

A sentence with one of these words **and no core or weak term** is `auto` or `infra`: it is not AI and adds only to the denominator. "capex", "capital expenditures", "infrastructure" and "servers" are in the infrastructure list, so most borderline units in non-tech firms are ordinary capital-spending sentences. The borderline tier matters only as a stratum of the validation sample.

### 6.6 The tier-assignment logic, verbatim [filter_earnings_calls.py:192-226]

```python
@dataclass
class Verdict:
    kind: str                      # "ai" | "auto" | "infra" | "out"
    terms: list = field(default_factory=list)
    flags: list = field(default_factory=list)
    false_positive_ai: int = 0


def classify(sentence, machine=False, company=""):
    scrubbed = SURNAME_AI.sub(" ", sentence)
    fp = len(SURNAME_AI.findall(sentence))
    core = [name for name, rx in CORE_TERMS if rx.search(scrubbed)]
    if machine:
        if MACHINE_AI.search(scrubbed) and "AI" not in core:
            core.append("AI (machine transcript, any case)")
    else:
        fp += len(FALSE_POSITIVE_AI.findall(AI_COMPANY_DOMAIN.sub(" ", scrubbed)))
    off = WEAK_OFF.get(company, set())
    weak = [name for name, rx in WEAK_TERMS if name not in off and rx.search(scrubbed)]
    flags = []
    if core or weak:
        if not core:
            flags.append("uncertain")
        if SAFE_HARBOR.search(sentence):
            flags.append("uncertain: safe-harbor")
        if CONTEXT_DEPENDENT.search(sentence):
            flags.append("context-dependent")
        if len(sentence.split()) > LONG_WORDS:
            flags.append("long")
        return Verdict("ai", core + weak, flags, fp)
    if AUTOMATION_TERMS.search(sentence):
        return Verdict("auto", false_positive_ai=fp)
    if INFRA_TERMS.search(sentence):
        return Verdict("infra", false_positive_ai=fp)
    return Verdict("out", false_positive_ai=fp)
```

How `run_measure.py` turns the verdict into the two AI tiers [run_measure.py:213-215, 224-227]: `uncertain = int("uncertain" in v.flags)`; an AI unit is counted in `ai_weak_only` if `uncertain`, otherwise in `ai_core`.

### 6.7 The legacy-vocabulary list

Defined in **`analysis_calls/10_old_vernacular.py:65-111`**, not in the filter. Two lists, `SPECIFIC` (22 patterns: predictive analytics, predictive model(l)ing, predictive maintenance, advanced analytics, data science, cognitive (non-clinical), intelligent automation/assistant/…, RPA, speech/image/… recognition, object detection, machine vision, virtual/digital/voice assistant, conversational …, self-learning, learning algorithm, natural language, bare "ML", AIOps/MLOps, recommender, anomaly detection, digital labor/worker, Einstein/Watson/Kensho) and `BROAD` (10 patterns: analytics, algorithm, automation, big data, digital transformation, data-driven, personalization, bot(s), other "predictive", other "intelligent"). **The full verbatim lists are quoted in §10.4** ("Old-vernacular analysis"). The script's own comment says several patterns were added or narrowed after reading pre-ChatGPT hits, "so they lean toward finding old-vernacular AI talk".

**What the repo has computed** [analysis_calls/out_vernacular/SUMMARY.md, strict_vs_broad.csv, term_trends.csv; sp493/AUDIT_LOG.md §6]: the analysis was run on two samples: (a) **half 1 of the S&P 493 universe, Fool Tier A only, 2021 Q4 – 2025 Q1** (1,276 calls; balanced panel of 93 firms), and (b) **the Mag 7** (106 sentence-comparable calls, 6 firms, 23 pre / 83 post). It has **not been re-run on the full S&P 493 corpus.**

S&P 493 half 1: 93 unflagged sentences with SPECIFIC terms in 474 pre-ChatGPT calls, against 1,879 the filter already flags; balanced-panel shares:

| Definition | Before | After | After ÷ before |
|---|---|---|---|
| Strict (filter) | 0.78% | 2.13% | 2.72 [2.05, 3.49] |
| + SPECIFIC | 0.82% | 2.18% | 2.66 |
| + SPECIFIC + BROAD | 1.23% | 2.55% | 2.07 |
| Core terms only | 0.17% | 1.37% | 8.1 |

Mag 7 (mean of per-call shares; firm-bootstrap 95% CI, 1,000 resamples, seed 20261029) [analysis_calls/out_vernacular/strict_vs_broad.csv, sample `mag7_all`]:

| Definition | Before % [CI] | After % [CI] | Difference pp [CI] | After ÷ before [CI] |
|---|---|---|---|---|
| Core terms only | 4.00 [1.65, 7.33] | 15.32 [9.83, 19.78] | 11.32 [6.94, 14.83] | 3.83 [2.37, 7.91] |
| Strict (filter) | 6.05 [2.29, 11.86] | 20.79 [14.21, 26.76] | 14.74 [10.45, 17.78] | 3.44 [2.20, 7.10] |
| + SPECIFIC | 6.14 [2.34, 12.07] | 20.88 [14.27, 26.90] | 14.73 [10.44, 17.76] | 3.40 [2.17, 7.00] |
| + SPECIFIC + BROAD | 6.95 [3.02, 12.61] | 21.24 [14.51, 27.10] | 14.29 [10.39, 16.99] | 3.06 [2.11, 5.19] |

In the Mag 7, unflagged units with any SPECIFIC term: 11 pre and 38 post (1.02 → 1.15 per 1,000 unflagged units); any BROAD term: 91 pre and 151 post (8.46 → 4.56 per 1,000). With approved sources only (3 firms, 11 pre / 45 post calls) the strict share is 3.97% → 22.26%. Per-term Mag 7 counts are in §10.4. In both samples older vocabulary adds little to the pre-ChatGPT level and does not rise in a way that would indicate relabelling.

**Full S&P 493 corpus frequencies (EXPLORATORY; Nov 10 corpus: computed for this brief from a scratch re-run of the measure, same regexes, all 5,402,637 units of the 10,470 calls measured at that date)** [ran: scratch script sent.py]:

| | Pre-ChatGPT | Post-ChatGPT |
|---|---:|---:|
| Units | 1,713,865 | 3,688,772 |
| Units the filter does not flag as AI ("unflagged") | 1,702,650 | 3,614,190 |
| Units with any SPECIFIC term | 708 | 1,990 |
| … of which unflagged | 502 | 1,082 |
| Unflagged SPECIFIC units per 1,000 unflagged units | **0.295** | **0.299** |
| … tech | 0.849 | 0.944 |
| … non-tech | 0.203 | 0.195 |
| Units with any BROAD term | 8,094 | 18,678 |
| … of which unflagged | 6,934 | 13,143 |
| Unflagged BROAD units per 1,000 unflagged units | 4.072 | 3.636 |

For scale: the filter flags 11,215 pre-ChatGPT units as AI (2,316 core). The 502 unflagged SPECIFIC units are 4.5% of that; 22% of the core count.

Per term, unflagged units pre / post and rate per 1,000 unflagged units pre → post [ran: same script]:

| SPECIFIC term | All units pre / post | Unflagged pre / post | Rate pre → post |
|---|---|---|---|
| data science / data scientist | 118 / 261 | 93 / 173 | 0.055 → 0.048 |
| Einstein / Watson / Kensho | 98 / 283 | 79 / 156 | 0.046 → 0.043 |
| cognitive (non-clinical) | 69 / 61 | 65 / 42 | 0.038 → 0.012 |
| machine vision | 71 / 198 | 65 / 182 | 0.038 → 0.050 |
| advanced analytics | 68 / 159 | 59 / 105 | 0.035 → 0.029 |
| predictive analytics | 57 / 96 | 47 / 68 | 0.028 → 0.019 |
| intelligent automation/assistant/… | 28 / 63 | 27 / 28 | 0.016 → 0.008 |
| robotic process automation / RPA | 33 / 31 | 19 / 11 | 0.011 → 0.003 |
| virtual/digital/voice assistant | 15 / 62 | 10 / 29 | 0.006 → 0.008 |
| ML (bare) | 97 / 260 | 10 / 42 | 0.006 → 0.012 |
| AIOps / MLOps | 12 / 38 | 9 / 22 | 0.005 → 0.006 |
| speech/image/… recognition | 13 / 43 | 8 / 21 | 0.005 → 0.006 |
| predictive model(l)ing | 18 / 43 | 7 / 11 | 0.004 → 0.003 |
| anomaly detection | 6 / 15 | 4 / 7 | 0.002 → 0.002 |
| predictive maintenance | 5 / 48 | 3 / 31 | 0.002 → 0.009 |
| conversational … | 5 / 92 | 3 / 41 | 0.002 → 0.011 |
| natural language (not NLP) | 3 / 144 | 1 / 59 | 0.001 → 0.016 |
| digital labor/worker | 1 / 78 | 1 / 51 | 0.001 → 0.014 |
| self-learning | 1 / 12 | 1 / 7 | 0.001 → 0.002 |
| object detection | 2 / 1 | 1 / 0 | 0.001 → 0.000 |
| learning algorithm(s) | 8 / 21 | 0 / 0 | 0 → 0 |
| recommender | 0 / 6 | 0 / 3 | 0 → 0.001 |

| BROAD term | Unflagged pre / post | Rate pre → post |
|---|---|---|
| automation/automate(d) | 2,859 / 6,412 | 1.679 → 1.774 |
| analytics | 1,883 / 2,966 | 1.106 → 0.821 |
| digital transformation | 925 / 645 | 0.543 → 0.178 |
| personalize/personalization | 661 / 1,466 | 0.388 → 0.406 |
| intelligent (other uses) | 419 / 1,072 | 0.246 → 0.297 |
| data-driven | 175 / 396 | 0.103 → 0.110 |
| predictive (other uses) | 111 / 242 | 0.065 → 0.067 |
| bot(s) | 65 / 166 | 0.038 → 0.046 |
| big data | 38 / 76 | 0.022 → 0.021 |
| algorithm | 0 / 0 | (always flagged: "algorithm" is a weak term) |

Call-mean AI share under wider definitions, S&P 493, Nov 10 corpus of 10,470 calls (EXPLORATORY) [ran: same script]:

| Definition | Pre | Post | Ratio |
|---|---:|---:|---:|
| Core only | 0.1341% | 1.3319% | 9.93 |
| Strict (filter: core or weak) | 0.7415% | 2.1225% | 2.86 |
| Strict + SPECIFIC | 0.7698% | 2.1510% | 2.79 |
| Strict + SPECIFIC + BROAD | 1.1619% | 2.4966% | 2.15 |

These are keyword counts. Whether a "predictive analytics" or "data science" sentence is about AI is exactly what the human coding would decide; the 400-row old-vernacular coder sheet built for that purpose is blank.

### 6.8 Topic sub-dictionaries

**None in the filter.** The only topic dictionary in the repo is `TOPICS` in `analysis_calls/04_network.py:35-55` (19 topics: generative AI, AI agents, LLMs/foundation models, machine learning, AGI/superintelligence, training & inference compute, AI chatbots/assistants, and 12 product families). It is quoted in full in §10.4. It was written for the Mag 7 (`04_network.py` applies it to all Mag 7 AI units); since Nov 12 `sp493/analysis_full/meeting_figures.py` carries a verbatim copy and applies it to S&P 493 core AI units; that script is on the `sp493-full-coverage` branch, and `sp493/figures_nov13/make_figures.py` on `main` reads its stored counts (§7.5, §8.9). The agent scripts use `AGENT_RX = r"agentic|AI agents?|\bagents\b"`.

### 6.9 History of the dictionary

`git log --follow -- filter_earnings_calls.py` [ran]:

```
c1dd6c68 2026-09-30 first batch of transcripts filtered
fb184fe2 2026-09-30 Filter earnings calls to AI sentences for all 7 companies
4b47e6a1 2026-09-30 first earning call filters
```

- **Three commits, all on 2026-09-30, within seven minutes. The file has not changed since.** It was written for the Mag 7 (105 calls) before the S&P 493 work began and has been frozen by project rule ("Never edit `filter_earnings_calls.py`") and by hash check ever since.
- A fourth commit the same evening (`a33883b7`, "Treat x.ai/Character.ai as AI; fill in FILTER_METHOD validation") touched only the method doc and validation JSON [§10.3].
- So the term lists were tuned by reading Mag 7 transcripts. Nothing was added, removed or re-weighted for the other 493 firms. The specification that produced the file is `archive/docs/EARNINGS_CALL_AI_FILTER_PROMPT.md`; the rules in prose are in `earnings_calls_ai_only/FILTER_METHOD.md`.
- An earlier, different filter exists: `earnings_calls/filter_ai_passages.py` (a teammate's passage-level filter, kept "for audit only"); and `analysis_calls/common.py:22-32` has a shorter `RE_AI` regex used only for 10-K sentences and tone baselines (§10.10 C12).

### 6.10 Flagged sentences by tier × period, both samples

S&P 493: all 10,491 measured calls [ran: sums of call_measures.csv columns]. Mag 7: the 106 sentence-comparable calls, and all 133 calls, as re-parsed by `sp493/analysis_full/summarize.py` [ran: sums of mag7_word_share.csv columns; weak-only = `ai_units − ai_core_units`].

| Sample | Period | Calls | Units | **Core** | **Weak-only** | AI (core + weak) | Weak-only share of AI | AI ÷ units (pooled) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Mag 7, comparable calls | Pre | 23 | 11,455 | 457 | 238 | 695 | 34.2% | 6.07% |
| Mag 7, comparable calls | Post | 83 | 41,672 | 6,298 | 2,289 | 8,587 | 26.7% | 20.61% |
| Mag 7, all 133 calls | Pre | 28 | 12,959 | 461 | 252 | 713 | 35.3% | 5.50% |
| Mag 7, all 133 calls | Post | 105 | 49,014 | 7,134 | 2,537 | 9,671 | 26.2% | 19.73% |
| S&P 493 tech | Pre | 483 | 245,467 | 1,152 | 1,989 | 3,141 | 63.3% | 1.28% |
| S&P 493 non-tech | Pre | 2,800 | 1,467,880 | 1,164 | 6,911 | 8,075 | **85.6%** | 0.55% |
| **S&P 493 all** | **Pre** | 3,283 | 1,713,347 | **2,316** | **8,900** | **11,216** | **79.4%** | 0.65% |
| S&P 493 tech | Post | 1,066 | 541,242 | 28,721 | 7,056 | 35,777 | 19.7% | 6.61% |
| S&P 493 non-tech | Post | 6,142 | 3,152,813 | 20,950 | 18,098 | 39,048 | 46.3% | 1.24% |
| **S&P 493 all** | **Post** | 7,208 | 3,694,055 | **49,671** | **25,154** | **74,825** | **33.6%** | 2.03% |
| S&P 493 all | Both | 10,491 | 5,407,402 | 51,987 | 34,054 | 86,041 | 39.6% | 1.59% |

- The Mag 7 canonical dataset (built under an earlier nltk version) records 61,961 units, 10,382 AI units, 7,594 core and **2,788 weak-only** for the 133 calls; the re-parse above gives 61,973 / 10,384 / 7,595 / 2,789. The "2,788 weak-only units" quoted in earlier drafts is the canonical figure [earnings_calls_canonical_extended/earnings_call_sentences.csv, sum of `is_uncertain`; §10.4, §10.9].
- S&P 493 borderline (non-AI) units: automation 3,373 pre / 7,861 post; infrastructure 15,628 pre / 44,560 post. Mag 7, 133 calls: automation 488, infrastructure 2,234 [canonical extended build].
- S&P 493 by source tier (core / weak-only): pre fool 1,597 / 6,030; pre secondary 628 / 2,267; pre official 89 / 591; pre machine 2 / 12; post fool 10,151 / 5,719; post secondary 30,356 / 15,180; post official 9,037 / 4,235; post machine 127 / 20.
- By section (all AI units): S&P 493 pre 4,449 prepared / 6,767 Q&A, post 33,040 / 41,785. Mag 7, 133 calls: 5,165 prepared / 5,217 Q&A.

**The contrast to carry into the paper:** before ChatGPT, one in three Mag 7 "AI" sentences is weak-only; in the S&P 493 it is four in five, and in non-tech firms six in seven.

**What triggers the weak-only units** (a unit can carry more than one weak term). S&P 493 [sp493/analysis_full/brief_numbers.json → weak_terms, current commit]:

| Weak term | S&P 493 pre: units (share of 8,900) | S&P 493 post: units (share of 25,154) | Mag 7, all 133 calls: units (of 2,788) |
|---|---|---|---|
| model (bare) | 5,869 (65.9%) | 14,723 (58.5%) | 622 (off for Tesla and Apple) |
| agent | 1,164 (13.1%) | 4,399 (17.5%) | 305 |
| autonomous driving (incl. any "autonom…") | 886 (10.0%) | 1,962 (7.8%) | 732 |
| algorithm | 671 (7.5%) | 2,226 (8.9%) | 29 |
| AI platform name | 225 (2.5%) | 379 (1.5%) | 145 |
| tokens | 71 (0.8%) | 555 (2.2%) | 101 |
| AI accelerator name | 30 (0.3%) | 468 (1.9%) | 690 |
| inference | 15 (0.2%) | 674 (2.7%) | 248 |

Mag 7 weak-only units by firm: Nvidia 1,071, Tesla 618, Meta 310, Microsoft 295, Alphabet 240, Amazon 236, Apple 18 [ran: canonical extended sentences]. In the Mag 7 the weak terms are mostly product and chip names the list was written for (Blackwell, FSD, Omniverse); in the S&P 493 they are mostly ordinary words.

S&P 493 pre-ChatGPT non-tech (Nov 10 corpus, 6,910 weak-only units): model (bare) 4,442 (64.3%), agent 1,095 (15.8%), autonomous 667 (9.7%), algorithm 643 (9.3%) [ran: scratch re-run].

**What triggers the S&P 493 core units (EXPLORATORY; Nov 10 corpus)** [ran: scratch scripts sent.py, named.py on the re-run]:

| | Pre tech (1,152) | Pre non-tech (1,164) | Post tech (28,632) | Post non-tech (20,855) |
|---|---|---|---|---|
| "AI" | 953 (82.7%) | 394 (33.8%) | 25,183 (88.0%) | 16,424 (78.8%) |
| named AI product | 10 (0.9%) | **383 (32.9%)** | 822 (2.9%) | 1,776 (8.5%) |
| machine learning | 130 (11.3%) | 225 (19.3%) | 233 (0.8%) | 496 (2.4%) |
| artificial intelligence | 77 (6.7%) | 149 (12.8%) | 302 (1.1%) | 765 (3.7%) |
| generative | 42 (3.6%) | 43 (3.7%) | 1,343 (4.7%) | 1,049 (5.0%) |
| agentic | not in top 16 | not in top 16 | 1,421 (5.0%) | 923 (4.4%) |

**A core-tier false positive found in this audit: "NIM" (S&P 493; Nov 10 corpus).** `NIMs?` is in the named-product list for Nvidia Inference Microservices. In banks, "NIM" is net interest margin. Among core units whose **only** core term is "named AI product":

| | Units | Of which the matched name is NIM / NIMs | Top firms |
|---|---:|---:|---|
| Pre-ChatGPT | 384 (16.6% of all 2,316 pre core units) | 358 | HBAN 49, COF 43, SCHW 32, SYF 32, RJF 31, FITB 28, CFG 25, NTRS 18 |
| Post-ChatGPT | 1,437 (2.9% of 49,487 post core units) | 1,083 | HBAN 189, CFG 134, COF 91, KEY 88, FITB 55, SCHW 52, RJF 50, PNC 45 |

Other names matched in those units: pre Claude 15, Nova 10, Bard 5; post Nova 140, Claude 117, Stargate 50, TPU(s) 59, Sora 17. (The counts are of the matched string; the sentences were not read, so some "Claude"/"Nova"/"Stargate" hits may be genuine.) Because these land in the **core** tier, they are also in the core-only share and the word share, and they are concentrated in Financials. The same rule is harmless in the Mag 7, where "NIM" does mean Nvidia's product.

---

## 7. Measures (exact formulas)

The formulas are the same for both samples. Code locations are given for the S&P 493 run (`sp493/analysis_full/run_measure.py`); the Mag 7 equivalents are `analysis_calls/01_timeseries.py:38` (`share = ai_units / total_units × 100`, from the canonical call table) and, for the core-only and word-based shares, `sp493/analysis_full/summarize.py:94-120`, which applies the S&P 493 definitions to the Mag 7 raw files.

Notation: for call *c* (one firm, one calendar quarter), let *U_c* be the set of units produced by the parser (all sections, all speakers, operator lines and safe-harbor text included), *n_c* = |*U_c*|. Each unit has a `kind` from `classify()` and, if `kind = ai`, a flag `uncertain` (weak-only).

### 7.1 Sentence-based AI share (the headline measure)

- **In words:** the share of a call's units that the filter marks AI, where AI means a core term **or** weak terms only.
- **Math:** `ai_share_c = #{u ∈ U_c : kind(u) = ai} / n_c`.
- **Denominator:** all units of the call. Nothing is excluded: operator speech, safe-harbor boilerplate, analyst questions and borderline units are all in it.
- **Unit of observation:** the call (firm-quarter).
- **Code** [sp493/analysis_full/run_measure.py:217-229 and 294]:

```python
    for u in units:
        sec = u["section"]
        c["units"] += 1
        c[f"units_{sec}"] += 1
        c["words"] += u["words"]
        c["ai_words"] += u["ai_words"]
        if u["kind"] == "ai":
            c["ai"] += 1
            c[f"ai_{sec}"] += 1
            c["ai_weak_only" if u["uncertain"] else "ai_core"] += 1
        elif u["kind"] in ("auto", "infra"):
            c[f"borderline_{u['kind']}"] += 1
...
            call["ai_share"] = round(m["ai"] / m["units"], 6) if m["units"] else ""
            call["ai_core_share"] = round(m["ai_core"] / m["units"], 6) if m["units"] else ""
            call["ai_word_share"] = round(m["ai_words"] / m["words"], 6) if m["words"] else ""
```

### 7.2 Core-only share

- **In words:** the share of a call's units that contain at least one core term.
- **Math:** `ai_core_share_c = #{u : kind(u) = ai and not uncertain(u)} / n_c`. Same denominator.
- **Code:** as above. A unit with both a core and a weak term counts as core.

### 7.3 Word-based AI share

- **In words:** words that lie inside a match of a **core** term, divided by all words in the call's units. Weak terms contribute nothing. In machine-format files the lower-case "ai" rule also counts.
- **Math:** `ai_word_share_c = Σ_u aiw(u) / Σ_u w(u)`, where *w(u)* is the number of `WORD` tokens in the unit and *aiw(u)* is the number of `WORD` tokens that overlap any core-term match span.
- **Code** [sp493/analysis_full/run_measure.py:169-179]:

```python
def ai_word_count(sentence, machine):
    scrubbed = fec.SURNAME_AI.sub(" ", sentence)
    spans = [m.span() for _, rx in fec.CORE_TERMS for m in rx.finditer(scrubbed)]
    if machine:
        spans += [m.span() for m in fec.MACHINE_AI.finditer(scrubbed)]
    if not spans:
        return 0
    covered = set()
    for a, b in spans:
        covered.update(range(a, b))
    return sum(1 for m in WORD.finditer(scrubbed) if any(i in covered for i in range(m.start(), m.end())))
```

- Consequences: "artificial intelligence" counts 2 words, "AI" 1, "large language models" 3, "train our own models" 4 (the `train … models` pattern spans the words in between). This is a count of **words inside dictionary matches**, not of words in AI sentences. It is a word-level analogue of the core-only share, which is why it tracks the core-only measure (×9.1 vs ×9.9) and not the headline sentence measure (×2.9).
- It does not depend on sentence splitting, but it does depend on which text reaches the units (§5.6).

### 7.4 Count and indicator measures

- **Counts** per call are in `call_measures.csv`: `ai`, `ai_core`, `ai_weak_only`, `ai_prepared`, `ai_qa`, `borderline_auto`, `borderline_infra`, `ai_words`.
- **"Firm mentions AI on the call" indicator (S&P 493):** two thresholds on core AI sentences are used in the meeting figures on `main`: `ai_core ≥ 1` ("at least one AI sentence") and **`ai_core ≥ 3`, called a "real AI discussion"** (`sp493/analysis_full/make_figures.py`) or "AI is a talking point" (`sp493/figures_nov13/make_figures.py`, `TH = 3`). Share of firms = calls meeting the threshold ÷ measured calls in the quarter (one call per firm-quarter). Outputs: `sp493/figures/figure_numbers.json` (fig02, fig03), `sp493/figures_nov13/data/03_pct_firms_with_3plus_core_ai.csv`. The choice of 3 is not justified in the repo beyond the label. No repo script computes the any-term version (`ai > 0`). Results in §8.8.
- **Firm onset quarter (S&P 493):** the first quarter from which the firm has ≥3 core AI sentences on at least half of its calls from then on [sp493/figures_nov13/make_figures.py:240-248]. Results in §8.14.
- **Halfway quarter and level lag (both samples):** definitions with the results in §8.14. Not computed for the Mag 7 (seven firms, all of which mention AI throughout).

### 7.5 Topic shares (generative AI vs agents and others)

- **Dictionary:** `TOPICS`, 19 named patterns (7 concepts, 12 product families), defined in `analysis_calls/04_network.py:35-55` and copied verbatim into `sp493/analysis_full/meeting_figures.py:42-62` (a file on the `sp493-full-coverage` branch, not on `main`); matched case-insensitively; topics are not mutually exclusive. The two that matter here: generative AI = `generative|gen[- ]?AI|genai`; AI agents = `agentic|AI agents?|\bagents\b`. Full list in §10.4.
- **Share, in words:** among AI sentences in a quarter, the percentage that match the topic pattern. `topic_share_q = #{AI units in quarter q matching the topic} / #{AI units in quarter q} × 100`. This is a pooled share over units, not a mean over calls.
- **The base differs between the samples:**

| | Mag 7 | S&P 493 |
|---|---|---|
| Script | `analysis_calls/04_network.py` (`shares_by_quarter`, lines 199-202) | Counts made by `meeting_figures.py --recount-topics` (branch `sp493-full-coverage`) and stored in it; plotted on `main` by `sp493/figures_nov13/make_figures.py`. A second, independent count from the sentence file is in `sp493/analysis_full/make_figures.py` (fig05), which groups "Generative AI & LLMs" together |
| Base (denominator) | **all AI units** (core or weak), all 7 firms, all unit types including Whisper and caption segments | **core AI units only** (weak-only excluded, so that insurance "agents" in weak-only sentences do not count) |
| Output | `figures_calls_extended/fig4a_topic_storyline.png`, `fig4b_topic_heatmap.png`; `analysis_calls/out_extended/topic_first_appearance.csv` | `sp493/figures_nov13/data/05_generative_vs_agents.csv`, `04_sector_topic_shares.csv`, `05_vocabulary_relay.png`, `04_sector_topic_map.png`; `sp493/figures/figure_numbers.json → fig05` |
| Coverage | 10,382 AI units | 51,864 of 51,980 core AI units (the 18 calls whose text is not on the counting machine are skipped) |

- `figures_nov13` also computes the Mag 7 on **core units only** (7,594 units), so a like-for-like series exists in the repo (§8.9).
- Because the S&P 493 topic counts need sentence text, which is not committed, they are stored as literals inside `meeting_figures.py` and re-checked by `--recount-topics`. They predate the Nov 11 page-furniture fix.

### 7.6 Tone

**Tone has not been run on the S&P 493, and by request the Mag 7 tone results are left out of this brief** (they are in the repo: §11).

**Tone has not been run on the S&P 493.** No S&P 493 script loads a tone model, and no S&P 493 output has a tone column. The only S&P 493 hook is an optional `coderN_tone` column (positive / neutral / negative) in the human coding sheet, which the coding guide marks optional and `score.py` does not read.

For the Mag 7 (details and numbers in §10.5):
- **Checkpoint:** `ProsusAI/finbert`, off the shelf, **not fine-tuned**, no revision pinned [analysis_calls/02_finbert_tone.py:20].
- **Score:** `tone = p_positive − p_negative` per unit; inputs truncated at 160 tokens.
- **Applied to:** every AI unit of the Mag 7 canonical dataset (10,382 in the extended build) and 682 AI sentences from the Mag 7's 10-K Item 1A.
- **"Relative to venue":** that phrase is not used in the repo. The repo's construct is the gap between AI-unit tone and a **non-AI baseline from the same source**: `gap(source) = mean tone of AI units in the source − mean tone of 2,500 randomly sampled non-AI sentences from the same source`, for three sources (calls: prepared remarks; calls: Q&A; 10-K Item 1A) [analysis_calls/05_tone_figures.py:65-80; 02b_baseline_tone.py:26-66]. The two sides are not frame-matched (different years, different splitter, different AI regex; §10.5).
- A separate exploratory model fine-tunes FinBERT on LLM-labelled SEC passages to tag "opportunity" / "risk" (`03_finetune_predict.py`); it is not validated on calls.

### 7.7 Prepared remarks vs Q&A

- `call_measures.csv` holds `units_prepared`, `units_qa`, `ai_prepared`, `ai_qa` for every call. `ai_prepared` and `ai_qa` count all AI units (core or weak); **there is no core-only count by section in `call_measures.csv`.** `sp493/analysis_full/make_figures.py` (fig06) computes core shares by section from the sentence file.
- Section shares for the S&P 493: core-term version in `figure_numbers.json → fig06` (repo); all-terms version `ai_prepared / units_prepared`, `ai_qa / units_qa` computed for this brief (EXPLORATORY). Both in §8.5.
- Mag 7: the canonical call table has the same counts by section (AI units 5,165 prepared / 5,217 Q&A in the 133-call build); no Mag 7 output reports section shares either.
- Section assignment quality: §5.3 (344 calls have no Q&A units; 54% of calls rely on a "first question" phrase).

### 7.8 Aggregation

**Call → firm-quarter.** Identity: one canonical call per firm-quarter.

**Firm-quarter → any group (quarter, period, sector, tier, pooled).** The **unweighted mean of call-level shares**: `mean_g = (1/|g|) Σ_{c ∈ g} share_c`. Every call counts equally regardless of its length or the firm's size. This is the only aggregation in the S&P 493 outputs. [sp493/analysis_full/summarize.py:38-39, 67-71, 77-86; brief_numbers.py:85-111]

```python
def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")
...
            a, b = mean([float(r[m]) for r in pre]), mean([float(r[m]) for r in post])
```

- **Pre/post means** are means over all calls in the period, **not** means of quarterly means and not firm means. A firm with more calls in a period has more weight; firms listed late contribute only post calls. The post period has 15 quarters and the pre period 7, so the post mean averages over a rising series.
- **No value weighting anywhere.** There is no market-cap, revenue or call-length weight, and no such data in the repo (§12).
- **Not computed in the repo:** the pooled ratio of sums (Σ AI units ÷ Σ units). For reference [ran: snippet on call_measures.csv and mag7_word_share.csv]: S&P 493 all calls 0.6546% → 2.0256%; tech 1.2796% → 6.6102%; non-tech 0.5501% → 1.2385%; core-only, all calls 0.1352% → 1.3446%; word share 0.0115% → 0.1061%. Mag 7 comparable calls 6.07% → 20.61%; core 3.99% → 15.11%; word 0.376% → 1.335%.
- **Sector-quarter and tier-quarter:** the same unweighted call mean within the cell (`summary_by_quarter.csv` by tier; `brief_numbers.json` → `by_quarter_sector`).
- **Within-firm:** per firm, mean of its post calls minus mean of its pre calls; summarised as share of firms up/down and the median and mean change [brief_numbers.py:114-134].
- **Indexed series** (`word_vs_sentence.csv`): each quarterly mean divided by the mean of the quarterly means for quarters ≤ 2022 Q3 [summarize.py:123-125].
- **Mag 7:** the same unweighted mean of call-level shares over the 106 sentence-comparable calls (6 firms; Amazon excluded), with quarter-based pre/post [brief_numbers.py:72-81; analysis_calls/01_timeseries.py]. The Mag 7's own headline figure (`fig1_headline_ai_talk.png`) uses a slightly different aggregation, the mean over quarters of the cross-firm quarterly mean, which gives 6.06% → 20.78% instead of 6.05% → 20.79% (§10.4).
- **Sector CIs for levels** (S&P 493) exist only in `meeting_figures.py` (`boot_levels`) on the `sp493-full-coverage` branch.
- **"Last four quarters"** (2025 Q3 – 2026 Q2) is the recent-period window used throughout the meeting figures, in place of the whole post-ChatGPT period.

---

## 8. Results that currently exist

Mag 7 and S&P 493 results are shown together wherever both exist. Two kinds of numbers are kept apart:
- **Repo outputs:** read from a file the repo's own scripts wrote. Tagged with the file.
- **EXPLORATORY:** computed for this brief by throwaway scripts outside the repo. Not reviewed by the authors. Tagged EXPLORATORY.

All shares are unweighted means of call-level shares, in percent, unless stated. "Pre" and "post" follow each sample's own rule (§2.3). Mag 7 sentence-share figures use the 106 sentence-comparable calls from 6 firms (Amazon excluded).

### 8.0 Inventory of analysis outputs

**S&P 493**

| Path | Made by | File date | What it holds |
|---|---|---|---|
| `sp493/analysis_full/call_measures.csv` | `run_measure.py` | 2026-11-11 (commit `d3f73160`, "tokenizer v2") | One row per complete call: counts and the three shares (10,509 rows; 10,491 with units) |
| `sp493/analysis_full/COVERAGE.txt`, `missing_files.csv` | `summarize.py`, `run_measure.py` | 11-10 | "covers 10491 complete company-quarters … 0 more are complete in the ledger but their text is not here" (true on the machine that ran it) |
| `sp493/analysis_full/summary_pre_post.csv` | `summarize.py` | 11-11 | Pre/post means, firm-bootstrap CI of the difference, ratio: all calls, excl. prepared-remarks-only, each source tier × 3 measures |
| `sp493/analysis_full/summary_by_quarter.csv` | `summarize.py` | 11-11 | Quarterly means by source tier × 3 measures |
| `sp493/analysis_full/word_vs_sentence.csv`, `fig_word_vs_sentence.png` | `summarize.py` | 11-11 | Sentence vs word share by quarter, **S&P 493 and Mag 7**, indexed to the pre-ChatGPT mean |
| `sp493/analysis_full/mag7_word_share.csv` | `summarize.py` | 11-09 | **Per Mag 7 call: sentence, core and word shares** (133 rows) |
| `sp493/analysis_full/brief_numbers.json` | `brief_numbers.py` | 11-11 | **Mag 7**, S&P 493 tech / non-tech and sector pre/post; within-firm; within-source; weak-term breakdown; sample summary |
| `sp493/coverage/brief_nov13.html` | `brief_numbers.py` + `brief_template.html` | 11-11 | One-page brief for the Nov 13 call |
| `sp493/figures/fig01…fig09.png`, `figure_numbers.json`, `TALKING_POINTS.md` | `sp493/analysis_full/make_figures.py` (needs the local-only `sentences.csv.gz` for figs 5, 6, 9) | 11-12 | Nine meeting figures and every number they quote: firm × quarter wall, "real AI discussion" diffusion, sector heatmap, diffusion lag vs the **Mag 7**, vocabulary waves, script vs Q&A, every firm before/after, top non-tech firms, the "model" problem |
| `sp493/figures_nov13/00…07.png`, `SP493_figures_Nov13.pdf`, `data/*.csv`, `SPEAKER_NOTES.md` | `sp493/figures_nov13/make_figures.py` | 11-12 | A second figure set for the same meeting: at a glance, two waves, ripple (**Mag 7** vs tech vs non-tech), sector diffusion, sector-topic map, vocabulary relay (**incl. Mag 7**), who talks AI, same rise in every source. **Built on the pre-fix `call_measures.csv`, and it imports `sp493/analysis_full/meeting_figures.py`, which is not on `main`** (§8.14) |
| `sp493/model/tokenizer.py`, `check_tokenizer.py`, `out/tokenizer.json`, `out/tokenizer_report.md`, `figures/architecture_*.png` | Tanush, commits `5f78f8a1`, `d3f73160`, `11dedcd5` | 11-10 to 11-12 | A byte-pair-encoding tokenizer trained on the S&P 493 sentences, for a planned small classifier. No model has been trained; not used by any result (§9.6) |
| On branches `sp493-full-coverage` / `graphs-nov13` only (not on `main`): `sp493/analysis_full/meeting_figures.py`, `sp493/obsidian_meeting/` | | 11-12 | Five meeting figures with tables (core share, firms with a core AI sentence, generative vs agents, sectors with CIs for levels, source mix), stored topic counts, and an Obsidian vault |
| `sp493/analysis_full/source_agreement_pairs.csv`, `_summary.csv`, `_fetch_log.csv` | `source_agreement.py` | 11-09 | Same call in two sources: word overlap and AI counts (not re-run after the recovery) |
| `sp493/coverage/summary_for_prof.md`, `figures/source_mix_by_quarter.png` | `make_prof_summary.py` | 11-10 | Coverage by source and year |
| `sp493/validation/sample_key.csv`, `strata_population.csv` | `build_sample.py` | 11-09 | §9. **Built on the 10,470-call corpus; not rebuilt after the recovery** |
| `sp493/classifier/classifier_vs_keyword_summary.csv` | `make_comparison_table.py` | 11-09 | Keyword numbers (Nov 9 values); every classifier cell "pending" |
| `sp493/analysis_full/WORD_VS_SENTENCE.md` | hand-written note | 11-09 | **Stale**: describes the 4,898-call partial run (0.69% → 2.16%) |
| `sp493/coverage/half{1,2}_call_units.csv`, `sp493/earnings_calls_ai_only/` | `sp493_pull.py filter` | Oct 29 – Nov 3 | Superseded Fool-only filter outputs (2,380 calls) |

**Mag 7** (only the outputs within this brief's scope; the full list including tone and release-alignment outputs is in §10.8)

| Path | Made by | What it holds |
|---|---|---|
| `earnings_calls_canonical_extended/earnings_call_call_units.csv` | `build_earnings_call_canonical.py` | One row per call (133): unit counts, AI counts by section, uncertain (weak-only) count, borderline counts, unit type, source type |
| `earnings_calls_canonical_extended/earnings_call_sentences.csv` | same | One row per AI unit (10,382) with text, speaker, section, matched terms, flags |
| `analysis_calls/out_extended/ai_share_pre_post.csv` | `analysis_calls/01_timeseries.py` | Per-firm pre/post AI share |
| `analysis_calls/out_extended/topic_first_appearance.csv` | `analysis_calls/04_network.py` | Per topic: total units, units by firm, first quarter |
| `analysis_calls/out_vernacular/strict_vs_broad.csv`, `term_trends.csv`, `quarterly_series.csv`, `SUMMARY.md` | `analysis_calls/10_old_vernacular.py` | Strict / +older-vocabulary shares with firm-bootstrap CIs, **Mag 7 and S&P 493 half 1** |
| `figures_calls_extended/fig1_headline_ai_talk.png`, `fig1b_…`, `fig2_…`, `fig4a_topic_storyline.png`, `fig4b_topic_heatmap.png`, `fig12_old_vernacular.png` | scripts 01, 04, 10 | §8.13 |

There is no log file of any analysis run.

### 8.1 Pre vs post ChatGPT, and how the CI is computed

**Headline table, both samples**

| Sample | Calls pre / post | Firms | AI share pre % | AI share post % | Diff pp [95% CI] | Ratio | Source |
|---|---|---:|---:|---:|---|---:|---|
| **Mag 7** | 23 / 83 | 6 | **6.05** | **20.79** | **14.74 [10.45, 17.78]** | 3.44 | [mag7_word_share.csv; brief_numbers.json; CI from analysis_calls/out_vernacular/strict_vs_broad.csv] |
| **S&P 493 all** | 3,283 / 7,208 | 487 | **0.7416** | **2.1276** | **1.3861 [1.1760, 1.6222]** | 2.869 | [summary_pre_post.csv] |
| S&P 493 tech | 483 / 1,066 | 72 | 1.293 | 6.573 | 5.280 [4.446, 6.210] | 5.08 | [brief_numbers.json] |
| S&P 493 non-tech | 2,800 / 6,142 | 415 | 0.646 | 1.356 | 0.710 [0.591, 0.833] | 2.10 | [brief_numbers.json] |

The Mag 7 starts from a level eight times the S&P 493's and adds 14.7 points; the S&P 493 adds 1.4. The ratio is higher for S&P 493 tech (5.1×) than for the Mag 7 (3.4×).

`sp493/analysis_full/summary_pre_post.csv`, in full (S&P 493):

| subset | measure | calls pre | calls post | firms | pre % | post % | diff pp | CI low | CI high | ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all calls | ai_share | 3,283 | 7,208 | 487 | 0.7416 | 2.1276 | 1.3861 | 1.1760 | 1.6222 | 2.869 |
| all calls | ai_core_share | 3,283 | 7,208 | 487 | 0.1341 | 1.3363 | 1.2022 | 1.0214 | 1.3903 | 9.965 |
| all calls | ai_word_share | 3,283 | 7,208 | 487 | 0.0114 | 0.1045 | 0.0931 | 0.0789 | 0.1085 | 9.150 |
| excl. prepared-remarks-only | ai_share | 3,283 | 7,192 | 487 | 0.7416 | 2.1308 | 1.3892 | 1.1780 | 1.6257 | 2.873 |
| excl. prepared-remarks-only | ai_core_share | 3,283 | 7,192 | 487 | 0.1341 | 1.3381 | 1.2040 | 1.0237 | 1.3928 | 9.979 |
| excl. prepared-remarks-only | ai_word_share | 3,283 | 7,192 | 487 | 0.0114 | 0.1047 | 0.0933 | 0.0790 | 0.1087 | 9.165 |
| tier: fool | ai_share | 2,145 | 1,516 | 456 | 0.6879 | 1.9815 | 1.2936 | 0.9491 | 1.6776 | 2.881 |
| tier: fool | ai_core_share | 2,145 | 1,516 | 456 | 0.1419 | 1.2635 | 1.1215 | 0.8205 | 1.4664 | 8.902 |
| tier: fool | ai_word_share | 2,145 | 1,516 | 456 | 0.0123 | 0.1081 | 0.0958 | 0.0688 | 0.1270 | 8.777 |
| tier: machine | ai_share | 11 | 34 | 7 | 0.2784 | 0.8453 | 0.5668 | -0.0889 | 2.6889 | 3.036 |
| tier: machine | ai_core_share | 11 | 34 | 7 | 0.0356 | 0.7264 | 0.6908 | -0.0059 | 2.9976 | 20.414 |
| tier: machine | ai_word_share | 11 | 34 | 7 | 0.0041 | 0.0495 | 0.0454 | -0.0017 | 0.1954 | 12.100 |
| tier: official | ai_share | 171 | 1,022 | 111 | 0.8022 | 2.5275 | 1.7253 | 1.1126 | 2.3676 | 3.151 |
| tier: official | ai_core_share | 171 | 1,022 | 111 | 0.0927 | 1.6989 | 1.6062 | 1.1023 | 2.1760 | 18.329 |
| tier: official | ai_word_share | 171 | 1,022 | 111 | 0.0090 | 0.1336 | 0.1245 | 0.0841 | 0.1718 | 14.796 |
| tier: secondary | ai_share | 956 | 4,636 | 414 | 0.8565 | 2.0967 | 1.2402 | 0.9097 | 1.5426 | 2.448 |
| tier: secondary | ai_core_share | 956 | 4,636 | 414 | 0.1250 | 1.2846 | 1.1595 | 0.9488 | 1.3775 | 10.273 |
| tier: secondary | ai_word_share | 956 | 4,636 | 414 | 0.0099 | 0.0973 | 0.0874 | 0.0714 | 0.1039 | 9.799 |

**S&P 493 headline: 0.7416% → 2.1276%, +1.3861 points, 95% CI 1.1760 to 1.6222.** Reproduced by an independent recomputation from `call_measures.csv` with the same resampling scheme [ran: scratch script].

**The headline has had three values**, all rounding to nearly the same thing:

| Version | Calls | Pre % | Post % | Diff pp [95% CI] | What changed |
|---|---:|---:|---:|---|---|
| Nov 9, commit `1305342f` (the Nov 10 email) | 10,470 | 0.7415 | 2.1225 | 1.3810 [1.1684, 1.6185] | |
| Nov 10, commit `d5eaebd4` | 10,491 | 0.7411 | 2.1216 | 1.3804 [1.1697, 1.6163] | 21 recovered transcripts added |
| **Nov 11, commit `d3f73160` (current `main`)** | 10,491 | **0.7416** | **2.1276** | **1.3861 [1.1760, 1.6222]** | FactSet and vendor page headers/footers removed before parsing (§5.6); only the official tier moves (post 2.4846% → 2.5275%) |

**Exactly how the S&P 493 CI is computed** [sp493/analysis_full/summarize.py:31, 42-58]:

```python
SEED, REPS = 20261107, 1000
...
def firm_boot_diff(rows, measure):
    """95% CI of (post mean - pre mean) resampling firms."""
    by = collections.defaultdict(lambda: ([], []))
    for r in rows:
        by[r["ticker"]][int(r["post_chatgpt"])].append(float(r[measure]))
    firms = list(by)
    rng = random.Random(SEED)
    diffs = []
    for _ in range(REPS):
        pre, post = [], []
        for f in (rng.choice(firms) for _ in firms):
            pre += by[f][0]
            post += by[f][1]
        if pre and post:
            diffs.append(mean(post) - mean(pre))
    diffs.sort()
    return diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]
```

- **Method:** nonparametric cluster (firm) bootstrap, percentile interval.
- **Resampling unit:** the firm. Each draw picks as many firms as there are, with replacement; a drawn firm brings all its calls, pre and post.
- **Statistic:** mean of post call shares minus mean of pre call shares in the resample (calls pooled, not firm means).
- **Draws:** 1,000. **Seed:** 20261107 (Python `random.Random`). **Interval:** the 25th and 975th sorted values.
- **Level of clustering:** firm only. No clustering by quarter; no standard error is reported; `summarize.py` and `brief_numbers.py` give no CI for the pre mean, the post mean or the ratio (`meeting_figures.py` adds CIs for the pre and post levels of the core share; §8.2). There are no regression-based or analytic standard errors in any repo output.

**How the Mag 7 CI is computed.** The same idea in a different script [analysis_calls/10_old_vernacular.py:55-56, 246-277]: firm bootstrap, 1,000 resamples of the 6 firms, seed 20261029, percentile intervals for the pre mean, the post mean, the difference and the ratio. Results: pre 6.05 [2.29, 11.86], post 20.79 [14.21, 26.76], difference 14.74 [10.45, 17.78], ratio 3.44 [2.20, 7.10] [analysis_calls/out_vernacular/strict_vs_broad.csv, sample `mag7_all`, measure `strict`]. With six clusters these intervals are wide and rest on very few distinct resamples.

**Conflicts on the Mag 7 interval.** `analysis_calls/MEETING_SUMMARY.md` quotes "+14.7 pts, 95% bootstrap CI 11.4 to 17.8" and, without Nvidia, "3.5% to 18.0% (+14.5, CI 12.4 to 16.7)". No script in the repo produces those two intervals (UNVERIFIED); the only committed interval is the one above. `brief_numbers.py` computes no CI for the Mag 7 row (`ci=g != "Mag 7"`).

### 8.2 By firm (Mag 7), tech vs non-tech and by sector (S&P 493)

**Mag 7 by firm** (sentence-comparable calls; pre = 2021 Q4 – 2022 Q3) [ran: snippet on sp493/analysis_full/mag7_word_share.csv; AI-share columns match analysis_calls/out_extended/ai_share_pre_post.csv]:

| Firm | Calls pre / post | AI share pre % | AI share post % | Core pre % | Core post % | Word pre % | Word post % |
|---|---:|---:|---:|---:|---:|---:|---:|
| alphabet | 4 / 15 | 4.63 | 23.24 | 3.66 | 20.32 | 0.280 | 1.721 |
| apple | 4 / 9 | 0.11 | 5.11 | 0.06 | 4.73 | 0.006 | 0.507 |
| meta | 4 / 15 | 5.03 | 20.86 | 4.78 | 16.58 | 0.332 | 1.233 |
| microsoft | 4 / 15 | 2.83 | 22.70 | 2.20 | 18.90 | 0.193 | 1.437 |
| nvidia | 4 / 15 | 18.36 | 33.56 | 10.73 | 21.27 | 1.230 | 2.404 |
| tesla | 3 / 14 | 5.07 | 12.44 | 2.06 | 5.20 | 0.195 | 0.451 |

- Amazon has no sentence-comparable calls. Its word share (19 Whisper calls) is 0.018% pre (4 calls) and 1.115% post (15 calls) [mag7_word_share.csv].
- All six firms rise on all three measures. Nvidia starts highest (18.4%) and Apple lowest (0.1%).
- On the base 116-call build (extras excluded) only three firms have pre-ChatGPT calls: Alphabet, Meta, Microsoft, 3.97% (11 calls) → 22.26% (45 calls) [strict_vs_broad.csv, sample `mag7_approved_only_balanced`].

**S&P 493 tech vs non-tech** [sp493/analysis_full/brief_numbers.json → pre_post; tech = GICS Information Technology]

| Group | Measure | Calls pre / post | Firms | Pre % | Post % | Diff pp [95% CI] | Ratio |
|---|---|---|---:|---:|---:|---|---:|
| S&P 493 all | ai_share | 3,283 / 7,208 | 487 | 0.742 | 2.128 | 1.386 [1.176, 1.622] | 2.87 |
| S&P 493 all | ai_core_share | | | 0.134 | 1.336 | 1.202 [1.021, 1.390] | 9.96 |
| S&P 493 all | ai_word_share | | | 0.011 | 0.105 | 0.093 [0.079, 0.108] | 9.15 |
| **Tech** | ai_share | 483 / 1,066 | 72 | **1.293** | **6.573** | 5.280 [4.446, 6.210] | 5.08 |
| Tech | ai_core_share | | | 0.471 | 5.292 | 4.821 [4.100, 5.632] | 11.23 |
| Tech | ai_word_share | | | 0.039 | 0.424 | 0.385 [0.326, 0.451] | 10.83 |
| **Non-tech** | ai_share | 2,800 / 6,142 | 415 | **0.646** | **1.356** | 0.710 [0.591, 0.833] | 2.10 |
| Non-tech | ai_core_share | | | 0.076 | 0.650 | 0.574 [0.488, 0.663] | 8.56 |
| Non-tech | ai_word_share | | | 0.007 | 0.049 | 0.042 [0.036, 0.049] | 7.39 |
| Mag 7 (same file, for comparison; no CI) | ai_share | 23 / 83 | 6 | 6.046 | 20.788 | 14.741 | 3.44 |
| Mag 7 | ai_core_share | | | 3.996 | 15.318 | 11.322 | 3.83 |
| Mag 7 | ai_word_share | | | 0.380 | 1.359 | 0.978 | 3.57 |

**S&P 493 by GICS sector** [sp493/analysis_full/brief_numbers.json → by_sector; sorted by post-ChatGPT core share]:

| Sector | Firms | Calls pre / post | AI share pre → post % (diff [95% CI]) | Ratio | Core pre → post % (diff [95% CI]) | Core ratio |
|---|---:|---:|---:|---:|---:|---:|
| Information Technology | 72 | 483 / 1,066 | 1.293 → 6.573 (5.280 [4.446, 6.210]) | 5.08 | 0.471 → 5.292 (4.821 [4.100, 5.632]) | 11.23 |
| Communication Services | 17 | 98 / 235 | 0.645 → 2.023 (1.377 [0.797, 1.989]) | 3.13 | 0.129 → 1.327 (1.199 [0.687, 1.784]) | 10.33 |
| Financials | 75 | 516 / 1,123 | 1.418 → 2.779 (1.362 [1.011, 1.790]) | 1.96 | 0.166 → 1.149 (0.984 [0.787, 1.198]) | 6.94 |
| Real Estate | 30 | 210 / 448 | 0.372 → 1.169 (0.797 [0.349, 1.331]) | 3.14 | 0.042 → 0.757 (0.715 [0.363, 1.164]) | 18.07 |
| Consumer Discretionary | 44 | 306 / 662 | 0.600 → 1.391 (0.791 [0.434, 1.242]) | 2.32 | 0.066 → 0.743 (0.677 [0.361, 1.080]) | 11.30 |
| Industrials | 81 | 545 / 1,193 | 0.454 → 1.064 (0.609 [0.386, 0.870]) | 2.34 | 0.065 → 0.606 (0.541 [0.351, 0.749]) | 9.31 |
| Health Care | 60 | 400 / 880 | 0.661 → 1.182 (0.521 [0.293, 0.792]) | 1.79 | 0.090 → 0.517 (0.427 [0.264, 0.634]) | 5.77 |
| Energy | 21 | 146 / 313 | 0.209 → 0.583 (0.374 [0.191, 0.633]) | 2.79 | 0.026 → 0.378 (0.352 [0.206, 0.571]) | 14.37 |
| Consumer Staples | 33 | 217 / 493 | 0.616 → 0.847 (0.231 [0.069, 0.394]) | 1.38 | 0.026 → 0.238 (0.212 [0.122, 0.311]) | 9.16 |
| Utilities | 30 | 204 / 445 | 0.179 → 0.478 (0.299 [0.184, 0.456]) | 2.67 | 0.013 → 0.201 (0.188 [0.133, 0.253]) | 15.09 |
| Materials | 24 | 158 / 350 | 0.256 → 0.474 (0.218 [0.073, 0.344]) | 1.85 | 0.014 → 0.153 (0.140 [0.076, 0.217]) | 11.24 |

Every sector's CI for the change excludes zero on both measures. Core ratios run from 5.8× (Health Care) to 18.1× (Real Estate). Financials has the highest pre-ChatGPT all-terms share of any sector, above Information Technology; see the "NIM" and MetLife notes in §6.10 and §5.6 before interpreting that. (CIs for the pre and post *levels* by sector exist only in `fig_d_core_share_by_sector.csv` on the `sp493-full-coverage` branch, computed before the page-furniture fix.)

Sector means over the last four quarters (2025 Q3 – 2026 Q2), core share, from `sp493/figures/figure_numbers.json → fig01`: Information Technology 0.47% → 7.63%; Financials 0.17% → 2.60%; Communication Services 0.13% → 2.28%; Real Estate 0.04% → 1.38%; Consumer Discretionary 0.07% → 1.37%; Industrials 0.07% → 1.16%; Health Care 0.09% → 1.08%; Energy 0.03% → 0.59%; Consumer Staples 0.03% → 0.49%; Materials 0.01% → 0.29%; Utilities 0.01% → 0.27%.

### 8.3 Within source (S&P 493)

**Specification:** the same pre/post comparison run separately inside each source tier (rows "tier: …" of the table in §8.1). It is a stratified comparison, not a regression: no fixed effects, no interaction terms. A firm can appear in more than one tier.

| Tier | Calls pre / post | Firms | ai_share pre → post | Diff pp [95% CI] | ai_core_share pre → post | Diff pp [95% CI] |
|---|---|---:|---|---|---|---|
| Fool | 2,145 / 1,516 | 456 | 0.688 → 1.982 | 1.294 [0.949, 1.678] | 0.142 → 1.263 | 1.122 [0.821, 1.466] |
| Secondary (ROIC, MarketBeat, stockanalysis, other) | 956 / 4,636 | 414 | 0.856 → 2.097 | 1.240 [0.910, 1.543] | 0.125 → 1.285 | 1.160 [0.949, 1.378] |
| Official | 171 / 1,022 | 111 | 0.802 → 2.528 | 1.725 [1.113, 2.368] | 0.093 → 1.699 | 1.606 [1.102, 2.176] |
| Machine | 11 / 34 | 7 | 0.278 → 0.845 | 0.567 [−0.089, 2.689] | 0.036 → 0.726 | 0.691 [−0.006, 2.998] |

[summary_pre_post.csv; brief_numbers.json → within_source]

The rise is positive in all four tiers; the CI excludes zero in three. The machine tier (7 firms) does not exclude zero.

Repo figure for this point: `sp493/figures_nov13/07_same_rise_every_source.png` and `data/07_core_share_by_source.csv` (core share by quarter for Motley Fool, "Quartr-based sites" and official transcripts, tech and non-tech separately).

Finer split of the secondary tier (EXPLORATORY) [ran: scratch on call_measures.csv]: ROIC 0.5619 → 1.9064 (495 / 2,328 calls; CI of diff 0.996 to 1.728); MarketBeat 1.1776 → 2.2842 (411 / 2,105; CI 0.404 to 1.674); stockanalysis 1.3551 → 2.1276 (30 / 98); other 0.7991 → 2.5268 (20 / 105). MarketBeat's pre-ChatGPT mean is twice ROIC's; MarketBeat is the source with the caption-parser fault (§5.6).

**Mag 7:** no within-source analysis exists. The nearest thing is the "approved sources only" sample above (3 firms, official IR text on both sides): 3.97% → 22.26%.

### 8.4 Within firm

**S&P 493 specification** [sp493/analysis_full/brief_numbers.py:114-134]: for each firm with at least one pre and one post call, `Δ_firm = mean(post call shares) − mean(pre call shares)`. Reported: number of firms, share with Δ > 0, share with Δ < 0, median Δ, mean Δ. The "same source tier" variant keeps, for each firm, only calls from the tier that firm has most often on both sides. **This is a paired difference in firm means. There are no firm fixed-effects regressions, no coefficients and no standard errors in the repo.**

[brief_numbers.json → within_firm]

| Group | Variant | Firms | Share up | Share down | Median Δ pp | Mean Δ pp |
|---|---|---:|---:|---:|---:|---:|
| Tech | all sources, ai_share | 70 | 98.6% | 1.4% | 4.182 | 5.286 |
| Tech | same source tier, ai_share | 67 | 97.0% | 3.0% | 3.992 | 4.732 |
| Tech | all sources, core only | 70 | 98.6% | 1.4% | 3.782 | 4.825 |
| Non-tech | all sources, ai_share | 403 | 79.2% | 20.8% | 0.345 | 0.697 |
| Non-tech | same source tier, ai_share | 400 | 75.2% | 24.2% | 0.249 | 0.511 |
| Non-tech | all sources, core only | 403 | 89.6% | 6.9% | 0.231 | 0.566 |
| Mag 7 (from the by-firm table in §8.2) | ai_share, core, word | 6 | 100% | 0% | | |

473 S&P 493 firms have calls on both sides (70 tech, 403 non-tech). One in five non-tech firms shows a lower all-terms AI share after ChatGPT; on core terms 7% do.

The same facts as stated in the meeting figures [sp493/figures/figure_numbers.json → fig07; core share]: 90.9% of the 473 firms rose (98.6% of tech, 89.6% of non-tech); 210 firms had no core AI sentence in any pre-ChatGPT call and 196 of them have had one since; among firms with a non-zero pre level the median post ÷ pre ratio is 7.3; 43 firms did not rise (TALKING_POINTS.md: median pre level 0.05%; largest fall 0.22 points, Norfolk Southern).

**EXPLORATORY equivalents with standard errors, S&P 493** [ran: scratch script robust.py on call_measures.csv; not in the repo]:

| Specification | ai_share | ai_core_share | ai_word_share |
|---|---|---|---|
| Paired firm means, all 473 firms: mean Δ pp (SE) | 1.376 (0.115), t = 12.0 | 1.197 (0.100), t = 12.0 | 0.0927 (0.0080), t = 11.6 |
| Share of firms up / down / zero | 82.0% / 18.0% / 0% | 90.9% / 6.1% / 3.0% | 90.7% / 6.3% / 3.0% |
| OLS, share ~ post + firm fixed effects; SE clustered by firm; N = 10,491 calls, 487 firms (473 identify) | β = 1.376 (0.118) | β = 1.196 (0.102) | β = 0.0926 (0.0082) |
| Same + source-tier dummies (omitted: Fool) | β_post = 1.054 (0.104); official +0.828 (0.191); secondary +0.707 (0.151); machine +0.632 (0.587) | β_post = 0.958 (0.092); official +0.645 (0.161); secondary +0.514 (0.094); machine +0.704 (0.578) | not run |
| Same firm, same tier on both sides: Fool (189 firms) | 0.764 → 1.950, Δ 1.186 (0.175) | Δ 1.044 | |
| … secondary (278 firms) | 0.832 → 2.097, Δ 1.265 (0.167) | Δ 1.126 | |
| … official (51 firms) | 0.832 → 2.725, Δ 1.893 (0.412) | Δ 1.774 | |
| … machine (4 firms) | 0.411 → 1.566, Δ 1.155 (1.176) | Δ 1.340 | |

Note on the source-tier dummies: holding the firm fixed, official and secondary transcripts carry a higher measured AI share than Fool transcripts of the same firm by 0.7–0.8 points (all terms). Source and period are heavily confounded (Fool is mostly pre and ends in early 2025), so this coefficient mixes a source effect with the late-period rise that `post` alone cannot absorb. It is reported as a fact about the data, not as an estimate of a source effect.

### 8.5 Core-only and word-based shares; prepared vs Q&A

| Sample | Measure | Pre | Post | Diff pp [95% CI] | Post ÷ pre |
|---|---|---:|---:|---|---:|
| Mag 7 | Sentence share, core or weak | 6.05% | 20.79% | 14.74 [10.45, 17.78] | 3.44 |
| Mag 7 | Core-only sentence share | 4.00% | 15.32% | 11.32 [6.94, 14.83] | **3.83** |
| Mag 7 | Word share (106 comparable calls) | 0.380% | 1.359% | 0.978 | **3.57** |
| Mag 7 | Word share (all 133 calls, Amazon included) | 0.317% | 1.261% | 0.944 | 3.98 |
| S&P 493 | Sentence share, core or weak (`ai_share`) | 0.7416% | 2.1276% | 1.3861 [1.1760, 1.6222] | **2.869** |
| S&P 493 | Core-only sentence share (`ai_core_share`) | 0.1341% | 1.3363% | 1.2022 [1.0214, 1.3903] | **9.965** |
| S&P 493 | Word share (`ai_word_share`) | 0.0114% | 0.1045% | 0.0931 [0.0789, 0.1085] | **9.150** |

[S&P 493: summary_pre_post.csv. Mag 7: mag7_word_share.csv (ran: snippet), brief_numbers.json; CIs from strict_vs_broad.csv, which has no word-share row]

- "Word-based about 9×" = 9.150 and "core-only about 10×" = 9.965 are S&P 493 figures. S&P 493 non-tech core-only: 8.56×; tech: 11.23×. The ratios have no CIs in the S&P 493 outputs.
- **In the Mag 7 the three measures move together (3.4×, 3.8×, 3.6×). In the S&P 493 they do not (2.9× vs 10.0× and 9.2×).** The reason is the weak-only share: weak-only sentences are a third of pre-ChatGPT Mag 7 AI sentences and four-fifths of the S&P 493's (§6.10), so dropping them barely changes the Mag 7 base and cuts the S&P 493 base by a factor of five.
- The S&P 493 pre-ChatGPT core-only base is small: 0.134% of units is about 0.7 core sentences per call, and 16.6% of pre core units are the "NIM"-type named-product matches (§6.10).

Indexed quarterly series [sp493/analysis_full/word_vs_sentence.csv; index = quarterly mean ÷ mean of quarterly means through 2022 Q3]:

| | 2023 Q2 | 2024 Q4 | 2026 Q2 |
|---|---:|---:|---:|
| S&P 493 sentence share | 2.55 | 2.81 | 4.43 |
| S&P 493 word share | 8.74 | 8.63 | 15.35 |
| Mag 7 sentence share (comparable calls) | 2.59 | 4.04 | 3.81 |
| Mag 7 word share (all 133 calls) | 4.21 | 4.72 | 3.67 |
| Mag 7 word share excl. Amazon | 3.34 | 4.07 | 3.20 |

Both Mag 7 lines are lower in 2026 Q2 than in 2024 Q4; both S&P 493 lines are higher.

**Prepared remarks vs Q&A, S&P 493.** Two versions exist.

(a) Repo output, **core terms**, last four quarters vs pre-ChatGPT [sp493/figures/figure_numbers.json → fig06; `make_figures.py` fig06, from the local-only sentence file]:

| Group | Prepared, pre | Q&A, pre | Prepared, 2025 Q3 – 2026 Q2 | Q&A, 2025 Q3 – 2026 Q2 | Prepared ÷ Q&A, recent |
|---|---:|---:|---:|---:|---:|
| Tech | 0.94% | 0.26% | 12.61% | 5.20% | 2.43 |
| Non-tech | 0.12% | 0.06% | 1.88% | 1.12% | 1.69 |

In tech the prepared ÷ Q&A ratio fell from about 3.6 to 2.4. The Q&A section includes executives' answers as well as analysts' questions; splitting them needs speaker roles, which the S&P 493 measure does not keep (§5.2).

(b) EXPLORATORY, **all AI units (core or weak)**, whole periods [ran: scratch on call_measures.csv; share = AI units in the section ÷ units in the section; calls with zero units in the section dropped]:

| | Prepared remarks | Q&A |
|---|---:|---:|
| Pre-ChatGPT | 0.824% (3,283 calls) | 0.594% (3,208 calls) |
| Post-ChatGPT | 2.707% (7,200 calls) | 1.699% (6,939 calls) |
| Ratio | 3.29 | 2.86 |

Both rest on the Q&A split of §5.3 (344 calls with no Q&A units; 54% of calls split at a "first question" phrase). No section-share output exists for the Mag 7.

### 8.6 Weak-only share of AI sentences: exact numerators and denominators

| Sample | Period | Weak-only AI units | All AI units | Weak-only share |
|---|---|---:|---:|---:|
| Mag 7, all 133 calls | Pre | 252 | 713 | 35.3% |
| Mag 7, all 133 calls | Post | 2,536 | 9,669 | 26.2% |
| Mag 7, all 133 calls | Both | **2,788** | 10,382 | 26.9% |
| **S&P 493, all firms** | **Pre** | **8,900** | **11,216** | **79.4%** |
| S&P 493 non-tech | Pre | 6,911 | 8,075 | **85.6%** |
| S&P 493 tech | Pre | 1,989 | 3,141 | 63.3% |
| S&P 493, all firms | Post | 25,154 | 74,825 | 33.6% |
| S&P 493 non-tech | Post | 18,098 | 39,048 | 46.3% |
| S&P 493 tech | Post | 7,056 | 35,777 | 19.7% |

[Mag 7: earnings_calls_canonical_extended/earnings_call_sentences.csv, `is_uncertain`. S&P 493: brief_numbers.json → weak_terms (0.794, 0.856, 0.633, 0.336, 0.463, 0.197), sp493/figures/figure_numbers.json → fig09 (85.6 / 46.3 / 63.3 / 19.7) and call_measures.csv sums]

**The 79% figure is for all S&P 493 firms, not for non-tech.** The Nov 10 email's sentence ("79% of pre-ChatGPT non-tech AI sentences are weak-only") attaches the all-firm number to the non-tech group; the non-tech figure is 85.6%. "Mostly 'model'": bare "model" is in 5,869 of the 8,900 pre weak-only units (65.9%). Full trigger table, with the Mag 7 beside it, in §6.10.

### 8.7 Quarterly time series

**Table 8a. Mag 7 beside the S&P 493** (unweighted call means, %). Mag 7 columns: sentence-comparable calls only, from `sp493/analysis_full/mag7_word_share.csv` [ran: snippet; EXPLORATORY as a table, but each value is a mean of committed per-call shares]. S&P 493 columns: from `call_measures.csv`. (`sp493/figures_nov13/data/02_series.csv` holds the same three core series as plotted in `02_ripple.png`, computed before the page-furniture fix, so its tech values are about 0.02 points lower.)

| Quarter | Mag 7 calls | Mag 7: AI share | Mag 7: core | Mag 7: word | S&P 493 tech: AI share | S&P 493 tech: core | S&P 493 non-tech: AI share | S&P 493 non-tech: core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 |  |  |  |  | 1.262 | 0.521 | 0.576 | 0.101 |
| 2021 Q2 |  |  |  |  | 1.213 | 0.476 | 0.597 | 0.073 |
| 2021 Q3 |  |  |  |  | 1.247 | 0.434 | 0.572 | 0.065 |
| 2021 Q4 | 6 | 6.66 | 4.28 | 0.378 | 1.428 | 0.476 | 0.689 | 0.081 |
| 2022 Q1 | 5 | 6.38 | 3.93 | 0.431 | 1.373 | 0.492 | 0.784 | 0.070 |
| 2022 Q2 | 6 | 5.48 | 3.52 | 0.331 | 1.321 | 0.528 | 0.505 | 0.058 |
| 2022 Q3 | 6 | 5.72 | 4.25 | 0.390 | 1.144 | 0.361 | 0.803 | 0.082 |
| 2022 Q4 | 6 | 11.11 | 8.74 | 0.850 | 1.974 | 1.194 | 0.894 | 0.119 |
| 2023 Q1 | 4 | 18.32 | 15.48 | 1.497 | 4.009 | 3.180 | 0.996 | 0.261 |
| 2023 Q2 | 6 | 15.68 | 13.22 | 1.226 | 5.985 | 5.049 | 1.180 | 0.428 |
| 2023 Q3 | 5 | 19.14 | 16.31 | 1.460 | 4.952 | 3.993 | 0.813 | 0.317 |
| 2023 Q4 | 5 | 18.92 | 16.75 | 1.527 | 5.283 | 4.122 | 1.218 | 0.422 |
| 2024 Q1 | 5 | 22.67 | 16.86 | 1.503 | 6.240 | 5.215 | 1.268 | 0.480 |
| 2024 Q2 | 5 | 23.12 | 16.59 | 1.562 | 6.327 | 5.133 | 1.208 | 0.443 |
| 2024 Q3 | 6 | 21.36 | 15.55 | 1.506 | 5.936 | 4.728 | 0.998 | 0.440 |
| 2024 Q4 | 5 | 24.50 | 17.67 | 1.652 | 6.405 | 5.154 | 1.347 | 0.544 |
| 2025 Q1 | 6 | 21.73 | 16.09 | 1.377 | 6.087 | 4.878 | 0.941 | 0.386 |
| 2025 Q2 | 6 | 22.45 | 15.77 | 1.297 | 7.631 | 6.365 | 1.304 | 0.697 |
| 2025 Q3 | 6 | 22.66 | 16.55 | 1.427 | 8.805 | 7.195 | 1.879 | 1.004 |
| 2025 Q4 | 6 | 23.03 | 14.89 | 1.238 | 9.137 | 7.247 | 1.949 | 1.264 |
| 2026 Q1 | 6 | 23.94 | 15.90 | 1.286 | 10.023 | 8.064 | 2.241 | 1.547 |
| 2026 Q2 | 6 | 23.10 | 14.72 | 1.174 | 9.981 | 8.012 | 2.105 | 1.389 |

Mag 7 calendar-year means (same calls): AI share 6.66 (2021, one quarter), 7.21 (2022), 17.88 (2023), 22.84 (2024), 22.47 (2025), 23.52 (2026 H1); core 4.28, 5.16, 15.33, 16.61, 15.82, 15.31; word 0.378, 0.503, 1.414, 1.554, 1.335, 1.230 [ran: snippet].

**Table 8a-2. S&P 493 in full** (all firms, tech, non-tech; three measures; call counts) [ran: snippet on call_measures.csv; the "All" columns equal `summary_by_quarter.csv` rows with `source_tier = all` to four decimals]:

| Quarter | S&P 493 calls | All: AI share | All: core | All: word | Tech calls | Tech: AI share | Tech: core | Non-tech calls | Non-tech: AI share | Non-tech: core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 470 | 0.679 | 0.164 | 0.0147 | 70 | 1.262 | 0.521 | 400 | 0.576 | 0.101 |
| 2021 Q2 | 473 | 0.688 | 0.133 | 0.0114 | 70 | 1.213 | 0.476 | 403 | 0.597 | 0.073 |
| 2021 Q3 | 472 | 0.672 | 0.120 | 0.0104 | 70 | 1.247 | 0.434 | 402 | 0.572 | 0.065 |
| 2021 Q4 | 469 | 0.799 | 0.140 | 0.0119 | 70 | 1.428 | 0.476 | 399 | 0.689 | 0.081 |
| 2022 Q1 | 472 | 0.871 | 0.133 | 0.0106 | 70 | 1.373 | 0.492 | 402 | 0.784 | 0.070 |
| 2022 Q2 | 472 | 0.626 | 0.128 | 0.0110 | 70 | 1.321 | 0.528 | 402 | 0.505 | 0.058 |
| 2022 Q3 | 471 | 0.853 | 0.123 | 0.0100 | 69 | 1.144 | 0.361 | 402 | 0.803 | 0.082 |
| 2022 Q4 | 472 | 1.054 | 0.278 | 0.0255 | 70 | 1.974 | 1.194 | 402 | 0.894 | 0.119 |
| 2023 Q1 | 474 | 1.441 | 0.692 | 0.0658 | 70 | 4.009 | 3.180 | 404 | 0.996 | 0.261 |
| 2023 Q2 | 474 | 1.890 | 1.111 | 0.0999 | 70 | 5.985 | 5.049 | 404 | 1.180 | 0.428 |
| 2023 Q3 | 476 | 1.422 | 0.857 | 0.0740 | 70 | 4.952 | 3.993 | 406 | 0.813 | 0.317 |
| 2023 Q4 | 478 | 1.813 | 0.963 | 0.0761 | 70 | 5.283 | 4.122 | 408 | 1.218 | 0.422 |
| 2024 Q1 | 480 | 1.993 | 1.170 | 0.0927 | 70 | 6.240 | 5.215 | 410 | 1.268 | 0.480 |
| 2024 Q2 | 482 | 1.951 | 1.124 | 0.0892 | 70 | 6.327 | 5.133 | 412 | 1.208 | 0.443 |
| 2024 Q3 | 482 | 1.715 | 1.063 | 0.0802 | 70 | 5.936 | 4.728 | 412 | 0.998 | 0.440 |
| 2024 Q4 | 481 | 2.083 | 1.215 | 0.0987 | 70 | 6.405 | 5.154 | 411 | 1.347 | 0.544 |
| 2025 Q1 | 483 | 1.698 | 1.047 | 0.0834 | 71 | 6.087 | 4.878 | 412 | 0.941 | 0.386 |
| 2025 Q2 | 482 | 2.236 | 1.532 | 0.1167 | 71 | 7.631 | 6.365 | 411 | 1.304 | 0.697 |
| 2025 Q3 | 484 | 2.910 | 1.925 | 0.1452 | 72 | 8.805 | 7.195 | 412 | 1.879 | 1.004 |
| 2025 Q4 | 481 | 3.025 | 2.159 | 0.1598 | 72 | 9.137 | 7.247 | 409 | 1.949 | 1.264 |
| 2026 Q1 | 481 | 3.406 | 2.523 | 0.1851 | 72 | 10.023 | 8.064 | 409 | 2.241 | 1.547 |
| 2026 Q2 | 482 | 3.282 | 2.378 | 0.1755 | 72 | 9.981 | 8.012 | 410 | 2.105 | 1.389 |

S&P 493 calendar-year means of call shares (EXPLORATORY) [ran: scratch]: all firms ai_share 0.709 (2021), 0.851 (2022), 1.642 (2023), 1.935 (2024), 2.467 (2025), 3.344 (2026 H1); core 0.139, 0.165, 0.906, 1.143, 1.665, 2.450. Non-tech core: 0.080, 0.082, 0.357, 0.477, 0.837, 1.468. Tech core: 0.477, 0.645, 4.086, 5.058, 6.427, 8.038.

**What the tables show, stated as facts.**

- **Mag 7:** the series steps up between 2022 Q3 and 2023 Q1 (5.7% → 18.3% all terms; 4.3% → 15.5% core). From 2024 Q1 the all-terms share stays between 21.4% and 24.5%. The core share peaks at 17.7% in 2024 Q4 and is 14.7% in 2026 Q2; the word share peaks at 1.65% in 2024 Q4 and is 1.17% in 2026 Q2. The widening gap between all-terms and core after 2023 is weak-only matches (chip and platform names, "agent", "inference").
- **S&P 493:** the series steps up between 2022 Q4 and 2023 Q2, is roughly flat from 2023 Q2 to 2025 Q1 (all-firm ai_share between 1.42 and 2.08; core between 0.86 and 1.22), rises again from 2025 Q2 to 2026 Q1, and is lower in 2026 Q2 than in 2026 Q1 on every series.
- **Level gap:** in 2026 Q2 the core share is 14.7% for the Mag 7, 8.0% for S&P 493 tech and 1.4% for S&P 493 non-tech. The Mag 7 level in 2023 Q1 (15.5%) is above anything S&P 493 tech reaches by 2026.
- **Timing:** the Mag 7 reaches its plateau by early 2024. S&P 493 tech is still climbing in 2025–26 (core 5.2% in 2024 Q4 → 8.0% in 2026 Q2) and non-tech more than doubles over the same six quarters (0.54% → 1.39%).

S&P 493 paired by firm (EXPLORATORY, firm bootstrap) [ran: scratch]: 2026 Q2 minus 2026 Q1 = −0.116 pp for ai_share (95% CI −0.318 to +0.084, 480 firms) and −0.138 pp for core (−0.305 to +0.016); 2026 H1 minus 2025 H2 = +0.375 (0.103 to 0.621) and core +0.408 (0.281 to 0.545); 2025 H2 minus 2025 H1 = +0.991 (0.780 to 1.273) and core +0.742 (0.618 to 0.874). 2026 Q2 is the last quarter in the data. There are dips in 2023 Q3, 2024 Q3 and 2025 Q1; 2025 Q1 is the quarter in which Fool falls from 188 calls to 9 (Table 8b).

**Table 8b. S&P 493 AI share and core share by quarter and source tier** [sp493/analysis_full/summary_by_quarter.csv; %, calls in parentheses]

| Quarter | Fool: AI share (calls) | Fool: core | Secondary: AI share (calls) | Secondary: core | Official: AI share (calls) | Official: core | Machine: AI share (calls) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 0.676 (419) | 0.157 | 0.751 (34) | 0.256 | 0.606 (17) | 0.139 |  |
| 2021 Q2 | 0.689 (429) | 0.135 | 0.575 (32) | 0.108 | 0.961 (12) | 0.127 |  |
| 2021 Q3 | 0.672 (433) | 0.124 | 0.711 (26) | 0.101 | 0.597 (13) | 0.027 |  |
| 2021 Q4 | 0.747 (241) | 0.158 | 0.843 (197) | 0.125 | 0.980 (29) | 0.097 | 0.120 (2) |
| 2022 Q1 | 0.712 (220) | 0.154 | 1.057 (214) | 0.113 | 0.787 (34) | 0.129 | 0.437 (4) |
| 2022 Q2 | 0.620 (239) | 0.132 | 0.610 (202) | 0.131 | 0.813 (29) | 0.076 | 0.203 (2) |
| 2022 Q3 | 0.738 (172) | 0.138 | 0.949 (258) | 0.124 | 0.764 (38) | 0.059 | 0.224 (3) |
| 2022 Q4 | 1.078 (169) | 0.425 | 1.058 (260) | 0.178 | 0.984 (41) | 0.324 | 0.000 (2) |
| 2023 Q1 | 2.247 (110) | 1.559 | 1.177 (303) | 0.391 | 1.331 (59) | 0.644 | 0.270 (2) |
| 2023 Q2 | 2.029 (169) | 1.365 | 1.758 (253) | 0.913 | 2.200 (49) | 1.323 | 0.054 (3) |
| 2023 Q3 | 1.730 (170) | 1.113 | 1.101 (256) | 0.628 | 2.091 (48) | 1.205 | 0.323 (2) |
| 2023 Q4 | 1.920 (171) | 1.189 | 1.675 (258) | 0.755 | 2.249 (47) | 1.325 | 0.283 (2) |
| 2024 Q1 | 2.067 (167) | 1.392 | 1.802 (260) | 0.866 | 2.790 (51) | 2.032 | 0.355 (2) |
| 2024 Q2 | 2.217 (168) | 1.443 | 1.778 (260) | 0.863 | 2.071 (51) | 1.466 | 0.066 (3) |
| 2024 Q3 | 2.079 (187) | 1.316 | 1.397 (248) | 0.835 | 2.013 (45) | 1.314 | 0.439 (2) |
| 2024 Q4 | 2.409 (188) | 1.576 | 1.819 (244) | 0.913 | 2.234 (47) | 1.393 | 0.082 (2) |
| 2025 Q1 | 4.890 (9) | 3.463 | 1.586 (374) | 0.964 | 1.856 (97) | 1.147 | 0.919 (3) |
| 2025 Q2 |  |  | 2.142 (384) | 1.487 | 2.630 (97) | 1.728 | 0.000 (1) |
| 2025 Q3 |  |  | 2.892 (382) | 1.877 | 2.966 (100) | 2.079 | 3.394 (2) |
| 2025 Q4 |  |  | 2.997 (386) | 2.144 | 3.163 (94) | 2.240 | 0.593 (1) |
| 2026 Q1 |  |  | 3.353 (379) | 2.482 | 3.603 (99) | 2.652 | 3.619 (3) |
| 2026 Q2 |  |  | 3.290 (382) | 2.370 | 3.344 (96) | 2.471 | 0.970 (4) |

Reading notes: the secondary and official tiers, which exist in every quarter, both show the 2025–26 rise, so that rise is not produced by Fool dropping out. The firms inside each tier change over time (a firm's transcript comes from whichever source had it), so a tier column is not a fixed panel. In 2023–2024 Fool is consistently above secondary by 0.2–1.1 points on the all-terms share.

**S&P 493 balanced panel (EXPLORATORY):** restricting to the 455 firms measured in all 22 quarters gives almost the same series: ai_share 0.687 (2021 Q1), 0.858 (2022 Q3), 1.924 (2023 Q2), 2.146 (2024 Q4), 3.453 (2026 Q1), 3.353 (2026 Q2); pre/post 0.744 → 2.163 [ran: scratch].

**By sector by quarter:** `brief_numbers.json → by_quarter_sector` (22 quarters × 11 sectors × 2 measures).

### 8.8 Diffusion: share of firms that talk about AI (S&P 493)

Two thresholds are in use, both on **core** AI sentences. A firm has one call per quarter, so "share of firms" = share of measured calls that quarter.

- **≥ 1 core AI sentence** (`ai_core > 0`).
- **≥ 3 core AI sentences**, which the meeting material calls a **"real AI discussion"** (`sp493/analysis_full/make_figures.py`, figs 2 and 3) or "AI is a talking point" (`sp493/figures_nov13/make_figures.py`, `TH = 3`).

Repo outputs: `sp493/figures/fig02_real_ai_discussion.png`, `fig03_sector_heatmap.png`, `figure_numbers.json → fig02, fig03`; `sp493/figures_nov13/03_sector_diffusion.png`, `data/03_pct_firms_with_3plus_core_ai.csv`. The quarterly table below was recomputed from `call_measures.csv` [ran: scratch]; it reproduces the repo's quoted values (non-tech ≥3: 4.4% pre, 47.7% over 2026 H1; tech 27.3% → 95.8%; Financials 88.0% in 2026 Q2). The any-term column (`ai > 0`) is EXPLORATORY.

| Quarter | Firms | ≥1 core AI sentence % | ≥3 core AI sentences % | ≥1 AI sentence, core or weak % | Tech: ≥1 core % | Tech: ≥3 core % | Non-tech: ≥1 core % | Non-tech: ≥3 core % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 470 | 26.6 | 9.6 | 73.8 | 51.4 | 30.0 | 22.2 | 6.0 |
| 2021 Q2 | 473 | 24.9 | 6.6 | 77.6 | 54.3 | 22.9 | 19.9 | 3.7 |
| 2021 Q3 | 472 | 21.0 | 7.4 | 78.0 | 54.3 | 28.6 | 15.2 | 3.7 |
| 2021 Q4 | 469 | 24.9 | 8.7 | 80.4 | 58.6 | 27.1 | 19.0 | 5.5 |
| 2022 Q1 | 472 | 24.6 | 7.8 | 75.8 | 55.7 | 32.9 | 19.2 | 3.5 |
| 2022 Q2 | 472 | 23.5 | 6.6 | 75.6 | 52.9 | 27.1 | 18.4 | 3.0 |
| 2022 Q3 | 471 | 21.2 | 7.4 | 77.1 | 50.7 | 21.7 | 16.2 | 5.0 |
| 2022 Q4 | 472 | 27.8 | 12.7 | 77.8 | 62.9 | 47.1 | 21.6 | 6.7 |
| 2023 Q1 | 474 | 35.7 | 21.7 | 81.9 | 75.7 | 64.3 | 28.7 | 14.4 |
| 2023 Q2 | 474 | 47.9 | 30.0 | 81.9 | 92.9 | 87.1 | 40.1 | 20.0 |
| 2023 Q3 | 476 | 42.6 | 27.1 | 79.8 | 88.6 | 77.1 | 34.7 | 18.5 |
| 2023 Q4 | 478 | 49.8 | 29.7 | 85.4 | 87.1 | 82.9 | 43.4 | 20.6 |
| 2024 Q1 | 480 | 50.4 | 33.8 | 86.2 | 94.3 | 85.7 | 42.9 | 24.9 |
| 2024 Q2 | 482 | 53.1 | 33.8 | 83.0 | 92.9 | 88.6 | 46.4 | 24.5 |
| 2024 Q3 | 482 | 52.1 | 31.7 | 85.5 | 92.9 | 88.6 | 45.1 | 22.1 |
| 2024 Q4 | 481 | 60.5 | 38.7 | 89.8 | 94.3 | 90.0 | 54.7 | 29.9 |
| 2025 Q1 | 483 | 52.6 | 30.6 | 83.2 | 95.8 | 91.5 | 45.1 | 20.1 |
| 2025 Q2 | 482 | 66.0 | 46.1 | 89.0 | 100.0 | 95.8 | 60.1 | 37.5 |
| 2025 Q3 | 484 | 69.6 | 49.4 | 92.1 | 97.2 | 93.1 | 64.8 | 41.7 |
| 2025 Q4 | 481 | 73.8 | 56.5 | 91.1 | 95.8 | 93.1 | 69.9 | 50.1 |
| 2026 Q1 | 481 | 71.3 | 54.5 | 86.7 | 97.2 | 95.8 | 66.7 | 47.2 |
| 2026 Q2 | 482 | 72.6 | 55.4 | 90.0 | 97.2 | 95.8 | 68.3 | 48.3 |

Facts from the table and from `figure_numbers.json`:
- **Non-tech, ≥3 core sentences: 4.4% of pre-ChatGPT calls, 47.7% of 2026 calls** ("about 1 in 20" to "about 1 in 2" in TALKING_POINTS.md). Tech: 27.3% → 95.8%.
- Non-tech, ≥1 core sentence: 18.6% of pre-ChatGPT calls (15–22% by quarter) → 67.5% of 2026 calls.
- With weak terms included, three-quarters of calls already "mention AI" in 2021, so the any-term indicator has little room to move.
- The non-tech series has two steps: a jump in 2023, a plateau through 2024, a larger climb from 2025.
- The pre-ChatGPT core level includes the bank "NIM" matches (§6.10).

**By sector, share of the sector's firms with ≥ 3 core AI sentences that quarter (%)** [ran: scratch on call_measures.csv; equals `sp493/figures_nov13/data/03_pct_firms_with_3plus_core_ai.csv`]:

| Quarter | Comm Svcs | Cons Disc | Cons Staples | Energy | Financials | Health Care | Industrials | Info Tech | Materials | Real Estate | Utilities |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 7 | 7 | 0 | 5 | 12 | 10 | 4 | 30 | 0 | 3 | 0 |
| 2021 Q2 | 0 | 0 | 0 | 0 | 14 | 2 | 4 | 23 | 4 | 0 | 0 |
| 2021 Q3 | 7 | 5 | 3 | 0 | 8 | 5 | 1 | 29 | 0 | 3 | 0 |
| 2021 Q4 | 14 | 5 | 0 | 0 | 9 | 7 | 6 | 27 | 0 | 7 | 0 |
| 2022 Q1 | 7 | 5 | 0 | 0 | 9 | 2 | 4 | 33 | 0 | 0 | 0 |
| 2022 Q2 | 7 | 0 | 0 | 0 | 11 | 4 | 1 | 27 | 0 | 0 | 0 |
| 2022 Q3 | 0 | 0 | 0 | 0 | 19 | 7 | 3 | 22 | 0 | 0 | 0 |
| 2022 Q4 | 14 | 11 | 0 | 0 | 15 | 5 | 5 | 47 | 0 | 7 | 0 |
| 2023 Q1 | 43 | 16 | 6 | 0 | 31 | 12 | 10 | 64 | 5 | 13 | 0 |
| 2023 Q2 | 36 | 20 | 3 | 5 | 35 | 21 | 22 | 87 | 0 | 20 | 13 |
| 2023 Q3 | 33 | 25 | 3 | 5 | 28 | 17 | 23 | 77 | 5 | 21 | 3 |
| 2023 Q4 | 27 | 27 | 15 | 14 | 29 | 16 | 25 | 83 | 0 | 20 | 10 |
| 2024 Q1 | 38 | 23 | 9 | 33 | 32 | 21 | 29 | 86 | 13 | 33 | 13 |
| 2024 Q2 | 50 | 16 | 6 | 14 | 41 | 29 | 25 | 89 | 8 | 17 | 20 |
| 2024 Q3 | 44 | 20 | 3 | 19 | 35 | 25 | 19 | 89 | 8 | 23 | 17 |
| 2024 Q4 | 56 | 32 | 18 | 33 | 45 | 20 | 30 | 90 | 8 | 33 | 17 |
| 2025 Q1 | 44 | 25 | 0 | 19 | 33 | 14 | 21 | 92 | 12 | 13 | 13 |
| 2025 Q2 | 62 | 34 | 24 | 48 | 57 | 32 | 35 | 96 | 17 | 37 | 20 |
| 2025 Q3 | 76 | 36 | 30 | 43 | 68 | 32 | 40 | 93 | 17 | 47 | 14 |
| 2025 Q4 | 65 | 52 | 28 | 30 | 85 | 41 | 49 | 93 | 33 | 50 | 21 |
| 2026 Q1 | 88 | 43 | 19 | 29 | 85 | 53 | 42 | 96 | 4 | 50 | 10 |
| 2026 Q2 | 94 | 39 | 32 | 38 | 88 | 47 | 42 | 96 | 12 | 41 | 14 |

Sector means, pre-ChatGPT → last four quarters [figure_numbers.json → fig03]: Information Technology 27.3% → 94.4%; Financials 11.8% → 81.7%; Communication Services 6.1% → 80.6%; Real Estate 1.9% → 47.1%; Industrials 3.3% → 43.3%; Health Care 5.2% → 42.9%; Consumer Discretionary 2.9% → 42.6%; Energy 0.7% → 34.9%; Consumer Staples 0.5% → 27.6%; Materials 0.6% → 16.7%; Utilities 0.0% → 14.7%.

**Cumulative adoption (EXPLORATORY):** share of the 487 firms that have had at least one core AI sentence in any call up to and including the quarter: 25.7% (2021 Q1), 43.9% (2021 Q4), 54.2% (2022 Q3), 57.9% (2022 Q4), 69.0% (2023 Q2), 76.4% (2023 Q4), 86.9% (2024 Q4), 94.9% (2025 Q4), 96.9% (2026 Q2). 15 firms never have one: EG, IP, MET, MNST, MOS, ORLY, PHM, PKG, ROL, RSG, STZ, TECH, VICI, VRTX, VTRS. Four of these (EG, MET, ROL, RSG) are firms whose MarketBeat files lose most of their text in parsing, and TECH has 3 measured calls, so their "never" is partly a measurement artefact (§5.6).

**Mag 7:** no diffusion measure exists and none is meaningful with seven firms. Every Mag 7 firm has AI units in its pre-ChatGPT calls (Apple the fewest: 0.11% of sentences).

### 8.9 Topic mix: generative vs agents

Definitions and the difference in base are in §7.5. Sources: `sp493/figures_nov13/data/05_generative_vs_agents.csv` (repo output; **core AI units** for S&P 493 tech, S&P 493 non-tech and the Mag 7; figure `05_vocabulary_relay.png`). The "S&P 493" column is the unit-weighted combination of the tech and non-tech rows. The "Mag 7 all AI units" columns reproduce the Mag 7 study's own method (`analysis_calls/04_network.py`: all AI units, core or weak, all 7 firms) [ran: scratch on earnings_calls_canonical_extended/earnings_call_sentences.csv].

| Quarter | S&P 493 core AI units | S&P 493: generative % | S&P 493: agents % | Tech: generative % | Tech: agents % | Non-tech: generative % | Non-tech: agents % | Mag 7 core units | Mag 7 core: generative % | Mag 7 core: agents % | Mag 7 all AI units | Mag 7 all AI units: generative % | Mag 7 all AI units: agents % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 408 | 4.9 | 0.2 | 6.3 | 0.5 | 3.6 | 0.0 |  |  |  |  |  |  |
| 2021 Q2 | 318 | 5.3 | 0.3 | 6.0 | 0.6 | 4.7 | 0.0 |  |  |  |  |  |  |
| 2021 Q3 | 285 | 1.4 | 0.0 | 2.6 | 0.0 | 0.0 | 0.0 |  |  |  |  |  |  |
| 2021 Q4 | 374 | 6.4 | 0.0 | 2.3 | 0.0 | 9.9 | 0.0 | 126 | 0.0 | 1.6 | 196 | 0.0 | 1.5 |
| 2022 Q1 | 327 | 3.1 | 0.0 | 4.0 | 0.0 | 2.0 | 0.0 | 100 | 0.0 | 0.0 | 175 | 0.0 | 0.6 |
| 2022 Q2 | 309 | 1.9 | 0.0 | 2.2 | 0.0 | 1.5 | 0.0 | 110 | 0.0 | 0.0 | 171 | 0.0 | 0.0 |
| 2022 Q3 | 306 | 1.6 | 0.7 | 0.8 | 0.8 | 2.2 | 0.6 | 125 | 4.0 | 0.0 | 171 | 2.9 | 0.6 |
| 2022 Q4 | 710 | 8.2 | 0.0 | 9.8 | 0.0 | 5.3 | 0.0 | 254 | 11.0 | 0.4 | 325 | 8.6 | 0.6 |
| 2023 Q1 | 1,730 | 15.6 | 0.3 | 17.6 | 0.2 | 11.6 | 0.5 | 348 | 21.0 | 1.7 | 429 | 17.0 | 1.4 |
| 2023 Q2 | 2,742 | 19.9 | 0.2 | 20.2 | 0.2 | 19.1 | 0.3 | 449 | 23.2 | 2.9 | 529 | 19.7 | 2.6 |
| 2023 Q3 | 2,100 | 21.2 | 0.4 | 19.9 | 0.3 | 23.9 | 0.6 | 468 | 17.9 | 1.1 | 555 | 15.3 | 0.9 |
| 2023 Q4 | 2,394 | 18.4 | 0.2 | 16.7 | 0.2 | 21.1 | 0.3 | 477 | 20.6 | 1.1 | 541 | 18.1 | 0.9 |
| 2024 Q1 | 2,884 | 14.4 | 0.2 | 13.5 | 0.2 | 16.1 | 0.2 | 469 | 16.6 | 1.1 | 631 | 12.4 | 1.1 |
| 2024 Q2 | 2,759 | 15.1 | 0.4 | 14.2 | 0.3 | 16.7 | 0.5 | 497 | 19.7 | 2.4 | 677 | 14.5 | 1.9 |
| 2024 Q3 | 2,576 | 13.1 | 2.2 | 11.9 | 3.0 | 15.4 | 0.8 | 529 | 8.9 | 5.3 | 726 | 6.5 | 4.7 |
| 2024 Q4 | 3,003 | 10.6 | 6.1 | 8.3 | 8.4 | 13.9 | 2.6 | 536 | 9.0 | 6.3 | 731 | 6.6 | 6.0 |
| 2025 Q1 | 2,607 | 7.8 | 9.1 | 6.7 | 10.5 | 9.9 | 6.0 | 509 | 3.1 | 7.7 | 705 | 2.4 | 7.8 |
| 2025 Q2 | 3,714 | 6.5 | 10.8 | 4.4 | 13.1 | 9.8 | 7.4 | 490 | 5.9 | 9.6 | 713 | 4.1 | 10.1 |
| 2025 Q3 | 4,770 | 4.7 | 9.6 | 3.5 | 9.9 | 6.1 | 9.3 | 529 | 5.1 | 9.3 | 731 | 3.7 | 9.6 |
| 2025 Q4 | 5,460 | 3.8 | 11.3 | 3.7 | 12.4 | 3.9 | 10.2 | 509 | 1.2 | 9.8 | 776 | 0.8 | 11.1 |
| 2026 Q1 | 6,213 | 1.7 | 11.8 | 1.8 | 13.8 | 1.6 | 9.9 | 557 | 1.4 | 15.1 | 811 | 1.0 | 16.0 |
| 2026 Q2 | 5,875 | 1.2 | 10.8 | 0.9 | 12.4 | 1.4 | 9.2 | 512 | 1.8 | 11.3 | 789 | 1.1 | 12.7 |

Facts:

- **Generative wording** peaks in 2023 in both samples: Mag 7 19.7% of all AI units in 2023 Q2; S&P 493 21.2% of core AI units in 2023 Q3. By 2026 Q2 it is 1.1% (Mag 7) and 1.2% (S&P 493).
- **Agent wording** is near zero until mid-2024 in both. In the S&P 493 it reaches 2.2% in 2024 Q3, 6.1% in 2024 Q4 and 10.8% by 2025 Q2, then stays between 9.6% and 11.8%. In the Mag 7 (all AI units) it reaches 4.7% in 2024 Q3, 6.0% in 2024 Q4, 10.1% in 2025 Q2 and peaks at 16.0% in 2026 Q1.
- **Crossover** (agents above generative): 2025 Q1 in the Mag 7; 2025 Q1 in the S&P 493 overall; 2024 Q4 in S&P 493 tech (8.45% vs 8.34%); 2025 Q3 in S&P 493 non-tech.
- The two samples move in the same quarters. There is no visible lag of the S&P 493 behind the Mag 7 in this vocabulary shift at quarterly resolution.
- S&P 493 coverage: the topic counts cover 51,864 core AI units; they were counted before the page-furniture fix and without the 18 calls whose text was not on the counting machine. The stored counts live in `meeting_figures.py`, which is on the `sp493-full-coverage` branch, not on `main`.
- **A second repo version with different groupings** [sp493/figures/figure_numbers.json → fig05; from the sentence file; "Generative AI & LLMs" combined]: tech peaks at 27.0% in 2023 Q1 and is 7.2% over the last four quarters; non-tech peaks at 22.5% in 2023 Q3 and is 7.5%. Agents: under 1% in 2023, 13.0% (tech) and 10.1% (non-tech) over the last four quarters. Machine learning: 20.2% (tech, 2021 Q2 peak) and 28.2% (non-tech, 2021 Q3 peak) → about 2%.
- **Generic-only share** [same source]: the share of core AI sentences that say only "AI" without naming any technology or product rose in non-tech from 56.3% (2023) to 72.7% (last four quarters); tech is 71.1%.
- Mag 7 agent units by firm: Microsoft 155, Amazon 130, Nvidia 127, Alphabet 120, Meta 107, Apple 9, Tesla 0 [analysis_calls/out_extended/topic_first_appearance.csv].

**Eight topics, pre vs post** (share of the base's units that match; topics overlap). S&P 493 from `sp493/figures_nov13/data/04_sector_topic_shares.csv` summed over sectors (2,316 pre and 49,548 post core units); that file keeps 8 of the 19 topics. Mag 7 [ran: scratch on the canonical sentences; core 461 pre / 7,133 post; all AI units 713 / 9,669]:

| Topic | S&P 493 core units: pre % | S&P 493 core units: post % | Mag 7 core units: pre % | Mag 7 core units: post % | Mag 7 all AI units: pre % | Mag 7 all AI units: post % |
|---|---:|---:|---:|---:|---:|---:|
| Machine learning | 16.41 | 1.62 | 9.11 | 1.61 | 5.89 | 1.19 |
| Generative AI | 3.71 | 8.66 | 1.08 | 10.56 | 0.70 | 7.81 |
| LLMs / foundation models | 0.00 | 3.58 | 7.59 | 5.52 | 4.91 | 4.07 |
| AI agents | 0.17 | 6.78 | 0.43 | 6.11 | 0.70 | 6.65 |
| Training & inference compute | 3.71 | 3.04 | 8.03 | 7.35 | 8.27 | 8.30 |
| OpenAI / ChatGPT | 0.09 | 1.64 | 2.39 | 4.11 | 1.54 | 3.07 |
| NVIDIA GPUs | 1.42 | 1.28 | 5.64 | 4.28 | 11.78 | 8.97 |
| DeepSeek | 0.00 | 0.30 | 0.00 | 0.43 | 0.00 | 0.32 |

"Machine learning" is the one concept that falls in both samples. SPEAKER_NOTES.md records why three product topics were dropped for the S&P 493: "Anthropic/Claude" also matches people named Claude (15 pre-ChatGPT hits in Industrials), "Copilot" matches the aviation sense, and the AWS pattern matches "Nova" and "Alexa"; "agents" can match insurance or real-estate agents when the same sentence has a core term. The sector-by-topic map is `sp493/figures_nov13/04_sector_topic_map.png`.

### 8.10 Do third-party transcripts match the company's own text? (S&P 493)

`sp493/analysis_full/source_agreement.py` compares two versions of the same call word by word and compares what the filter finds in each [sp493/analysis_full/source_agreement_summary.csv; run Nov 9, before the recovery].

| Pair type | Pairs (firms) | Pre-ChatGPT pairs | Median word recall | 10th pct recall | Median word precision | Reference AI sentences also flagged in the other text | Mean ai_share: reference vs other | Mean abs. difference pp |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Official vs ROIC (ROIC page fetched for the test) | 78 (39) | 39 | 0.9395 | 0.837 | 0.9692 | 91.6% | 1.675 vs 1.677 | 0.237 |
| Official vs Fool Tier A | 26 (11) | 26 | 0.9353 | 0.848 | 0.9619 | 88.1% | 0.299 vs 0.277 | 0.053 |
| Fool Tier A vs "Quartr site" (two third-party versions) | 83 (31) | 83 | 0.9528 | 0.938 | 0.9534 | 99.3% | 1.009 vs 1.026 | 0.077 |
| Official vs "Quartr site" (ledger alternates) | 4 (1) | 0 | 0.9534 | 0.943 | 0.9277 | 100% | 0.119 vs 0.112 | 0.007 |
| Official vs Fool Tier B (LLM layout; excluded from the corpus) | 348 (100) | 0 | 0.9194 | 0.812 | 0.9526 | 95.6% | 3.211 vs 3.293 | 0.388 |
| Official (partial) vs "Quartr site" | 78 (8) | 10 | 0.9518 | 0.055 | 0.3053 | 87.8% | 2.531 vs 2.403 | 1.203 |

- **Word recall** = share of the reference text's words found, in order, in the other text (difflib matching blocks), after removing FactSet page headers and spoken fillers from both. **Word precision** = the reverse.
- For the official-vs-ROIC pairs, by period [ran: snippet on source_agreement_pairs.csv]: pre (39 pairs) mean ai_share 0.758% official vs 0.764% ROIC; post (39 pairs) 2.591% vs 2.589%. Core: pre 0.121 vs 0.075; post 1.711 vs 1.747.
- Third-party text is close to but not identical with the company's text (median 94–95% of words in order; in only 0–9% of pairs, depending on pair type, is recall ≥ 0.98). At call level the average AI share is nearly the same in both versions; individual calls differ by 0.24 points on average for official-vs-ROIC.
- **No official-vs-MarketBeat pairs were fetched** (MarketBeat blocks the fetcher). The 83 "Fool vs Quartr site" pairs are all pre-ChatGPT, and neither side is ground truth.

**Mag 7 equivalent.** The only like evidence is the test that set the Fool Tier A / Tier B rule: against official Mag 7 transcripts of the same calls, old-layout Fool pages matched 96.6% (Meta 2024 Q3) and 93.9% (Microsoft FY25 Q1) of words in order; new LLM-layout pages 89.4%, 89.1% and 86.8% (Alphabet 2025 Q2, 2026 Q1; Microsoft FY26 Q3) [sp493/SEARCH_AND_PULL_METHOD.md §3]. No test compares AI counts across two versions of a Mag 7 call, and none checks the YouTube captions or the Whisper text against official text.

### 8.11 Robustness checks, S&P 493 (EXPLORATORY; none of these is in the repo)

Same estimator and bootstrap as the headline, different subsets [ran: scratch script robust.py on call_measures.csv]:

| Subset | Calls | Firms | ai_share pre → post | Diff pp [95% CI] | Ratio | Core-only pre → post (ratio) |
|---|---:|---:|---|---|---:|---|
| All measured calls (headline) | 10,491 | 487 | 0.7416 → 2.1276 | 1.386 [1.176, 1.622] | 2.87 | 0.1341 → 1.3363 (9.96) |
| Excl. machine tier | 10,446 | 487 | 0.7431 → 2.1337 | 1.391 [1.177, 1.623] | 2.87 | 0.1344 → 1.3391 (9.96) |
| Excl. prepared-remarks-only | 10,475 | 487 | 0.7416 → 2.1308 | 1.389 [1.178, 1.626] | 2.87 | 0.1341 → 1.3381 (9.98) |
| **Excl. the 94 calls that keep < 50% of their text** | 10,397 | 486 | **0.6683 → 2.0359** | 1.368 [1.173, 1.594] | 3.05 | 0.1349 → 1.3503 (10.01) |
| Excl. all 251 MarketBeat calls read by the caption parser | 10,240 | 486 | 0.6697 → 2.0602 | 1.390 [1.192, 1.620] | 3.08 | 0.1352 → 1.3700 (10.13) |
| Excl. calls with no Q&A units (344) | 10,147 | 485 | 0.6472 → 2.0183 | 1.371 [1.152, 1.585] | 3.12 | 0.1330 → 1.3447 (10.11) |
| Quarter rule for post (calendar quarter ≥ 2022 Q4, as in the Mag 7) | 10,491 | 487 | 0.7410 → 2.1310 | 1.390 [1.176, 1.629] | 2.88 | 0.1343 → 1.3389 (9.97) |
| Excl. calendar 2022 Q4 | 10,019 | 487 | 0.7416 → 2.2029 | 1.461 [1.245, 1.697] | 2.97 | 0.1341 → 1.4104 (10.52) |
| Balanced panel (455 firms with all 22 quarters) | 10,010 | 455 | 0.7439 → 2.1627 | 1.419 [1.207, 1.650] | 2.91 | 0.1374 → 1.3718 (9.98) |
| Firms with calls on both sides | 10,372 | 473 | 0.7416 → 2.1272 | 1.386 [1.171, 1.607] | 2.87 | 0.1342 → 1.3377 (9.97) |
| Excl. Financials | 8,852 | 412 | 0.6155 → 2.0074 | 1.392 [1.160, 1.647] | 3.26 | 0.1282 → 1.3708 (10.69) |

The difference (+1.37 to +1.46 points) is stable across all of these. **The levels are not:** dropping the 94 text-losing calls lowers the pre-ChatGPT mean from 0.74% to 0.67% and the post mean from 2.13% to 2.04%. The reason is mechanical: calls reduced to 1 unit or a handful of units get extreme shares (MetLife 2022 Q1 is 1 unit, 1 "AI" unit: a share of 100%). The core-only and word measures are almost unaffected. Applying the Mag 7's quarter rule to the S&P 493 changes the headline in the fourth decimal.

**Mag 7 robustness in the repo** [analysis_calls/out_vernacular/strict_vs_broad.csv]: all 6 firms through 2024 Q4 only (`mag7_to_2024Q4`, 23 pre / 47 post): 6.05% → 19.23%; approved sources only (3 firms): 3.97% → 22.26%; core-only: 4.00% → 15.32%. `analysis_calls/MEETING_SUMMARY.md` quotes a without-Nvidia figure (3.5% → 18.0%) that no script reproduces (UNVERIFIED).

### 8.12 Regressions, event studies, diffusion-network code

- **S&P 493: no regression, event-study, difference-in-differences or survival/hazard model exists.** The inferential objects are the firm-bootstrap CIs of the pre/post difference (`summarize.py`, `brief_numbers.py`). The timing comparisons of §8.14 are descriptive constructions with no uncertainty attached.
- **Mag 7:** `analysis_calls/04_network.py` draws a firm-to-topic map (a bipartite picture, not a diffusion model). The Mag 7 scripts that test word shares against product-release dates are outside this brief's scope (§11).
- **Classifier:** `sp493/classifier/` (logistic regression on sentence embeddings, grouped nested CV). Code and tests only; `results/` is empty.

### 8.13 Every figure file (within scope)

| File | Sample | Made by | What it plots |
|---|---|---|---|
| `figures_calls_extended/fig1_headline_ai_talk.png` | Mag 7 | `analysis_calls/01_timeseries.py` | Per-call AI share for firms with comparable calls before and after ChatGPT, plus the cross-firm quarterly mean; annotated "6%" and "21%" |
| `figures_calls_extended/fig1b_ai_talk_by_company.png` | Mag 7 | same | One panel per firm, AI share by quarter; hollow markers for non-sentence units |
| `figures_calls_extended/fig2_ai_share_heatmap.png` | Mag 7 | same | Firm × calendar-quarter heatmap of AI share |
| `figures_calls_extended/fig4a_topic_storyline.png` | Mag 7 | `analysis_calls/04_network.py` | Quarterly share of AI units mentioning machine learning, generative AI, LLMs, AI agents, training & inference compute |
| `figures_calls_extended/fig4b_topic_heatmap.png` | Mag 7 | same | Topic × quarter heatmap for all 19 topics |
| `figures_calls_extended/fig3_company_topic_map.png` | Mag 7 | same | Firm-to-topic links in three periods |
| `figures_calls_extended/fig12_old_vernacular.png` | S&P 493 half 1 (93-firm Fool panel) | `analysis_calls/10_old_vernacular.py` | Strict AI share vs BROAD and SPECIFIC older-vocabulary rates by quarter |
| `sp493/analysis_full/fig_word_vs_sentence.png` | **Both** | `sp493/analysis_full/summarize.py` | Two panels (S&P 493; Mag 7): sentence-based and word-based AI share by quarter, each indexed to its pre-ChatGPT mean. Footer still says "third-party text pending" (hard-coded; no longer true) |
| `sp493/figures/fig01_ai_wave_firm_by_firm.png` | S&P 493 | `sp493/analysis_full/make_figures.py` | 487 firms × 22 quarters, core share as colour, sorted by when each firm first reached 1% |
| `sp493/figures/fig02_real_ai_discussion.png` | S&P 493 | same | Share of calls with ≥3 core AI sentences (and ≥1), tech vs non-tech, by quarter |
| `sp493/figures/fig03_sector_heatmap.png` | S&P 493 | same | Sector × quarter heatmap of the share of calls with ≥3 core AI sentences |
| `sp493/figures/fig04_diffusion_lag.png` | **Both** | same | Core share for the Mag 7, S&P 493 tech and non-tech, each rescaled from its pre-ChatGPT mean (0%) to its last-four-quarter mean (100%); marks when each passed halfway |
| `sp493/figures/fig05_ai_vocabulary_waves.png` | S&P 493 | same | Share of core AI sentences naming machine learning, generative AI & LLMs, agents, compute; tech and non-tech |
| `sp493/figures/fig06_script_vs_qa.png` | S&P 493 | same | Core share in prepared remarks vs Q&A, tech and non-tech |
| `sp493/figures/fig07_every_firm_before_after.png` | S&P 493 | same | One dot per firm: core share before vs after ChatGPT |
| `sp493/figures/fig08_top_nontech_ai_talkers.png` | S&P 493 | same | The 15 non-tech firms with the highest core share over the last four quarters |
| `sp493/figures/fig09_model_problem.png` | S&P 493 | same | Weak-only share of flagged sentences, pre vs post, tech and non-tech |
| `sp493/figures_nov13/00_at_a_glance.png` | Both | `sp493/figures_nov13/make_figures.py` | Six headline tiles |
| `sp493/figures_nov13/01_two_waves.png` | S&P 493 | same | Firm × quarter grid ordered by onset quarter; onsets per quarter |
| `sp493/figures_nov13/02_ripple.png` | **Both** | same | Core share by quarter for the Mag 7, S&P 493 tech and non-tech on one log axis, with the horizontal lags between them |
| `sp493/figures_nov13/03_sector_diffusion.png` | S&P 493 | same | Share of each sector's firms with ≥3 core AI sentences, by quarter |
| `sp493/figures_nov13/04_sector_topic_map.png` | S&P 493 | same | Sector-to-topic links, before and after ChatGPT |
| `sp493/figures_nov13/05_vocabulary_relay.png` | **Both** | same | Generative vs agent share of core AI sentences for the Mag 7, S&P 493 tech and non-tech, with crossover quarters |
| `sp493/figures_nov13/06_who_talks_ai.png` | S&P 493 | same | One dot per firm by sector: core share over the last four quarters, with the Mag 7 mean as a reference |
| `sp493/figures_nov13/07_same_rise_every_source.png` | S&P 493 | same | Core share by quarter within Fool, Quartr-based and official transcripts |
| `sp493/coverage/figures/source_mix_by_quarter.png` | S&P 493 | `sp493/coverage/make_prof_summary.py` | Number of calls by transcript source per quarter (stacked) |
| `sp493/model/figures/architecture_model.png`, `architecture_pipeline.png` (+ `.svg`) | S&P 493 | not generated by a script in the repo | Diagrams of a planned classifier and its pipeline (§9.6) |
| `sp493/coverage/brief_nov13.html` | Both | `brief_numbers.py` | One-page brief with inline charts: Mag 7 / S&P 493 tech / non-tech series, sector split, within-firm, within-source, source agreement, sample status |

`figures_calls/` holds the same fig1–fig4b for the base 116-call Mag 7 build (3 firms in fig1). Mag 7 figures outside this brief's scope (fig5–fig11: tone, opportunity/risk, agent launches, release alignment) are listed in §11.

`02_ripple.png` and `fig04_diffusion_lag.png` are the two figures that put the Mag 7 and the S&P 493 on one axis. The five `fig_a`–`fig_e` figures of the earlier meeting vault are on the `sp493-full-coverage` branch only.

### 8.14 Timing: who moved first (repo outputs from the two meeting figure sets)

These are the repo's own answers to "is the S&P 493 following the Mag 7 with a lag". They are descriptive constructions on unvalidated keyword shares, with no confidence intervals.

**(a) Halfway points** [sp493/figures/figure_numbers.json → fig04; `sp493/analysis_full/make_figures.py:293`]. Each group's quarterly core share is rescaled so that its pre-ChatGPT mean is 0% and its mean over the last four quarters (2025 Q3 – 2026 Q2) is 100%; the halfway quarter is the first quarter above 50%.

| Group | Pre core % | Last-four-quarter core % | First quarter past halfway |
|---|---:|---:|---|
| Mag 7 | 3.993 | 15.515 | 2023 Q1 |
| S&P 493 tech | 0.470 | 7.630 | 2023 Q2 |
| S&P 493 non-tech | 0.076 | 1.301 | 2025 Q2 |

TALKING_POINTS.md reads this as "a lag of 9 quarters, about two years" between the Mag 7 and non-tech, and adds that because non-tech is still rising its 100% will move, so the lag is "if anything, a lower bound".

**(b) Level lags ("ripple")** [sp493/figures_nov13/data/02_lags.json; `figures_nov13/make_figures.py:404`]. Asks when the group ahead was at the level the group behind has now (mean of the last four quarters), by interpolating the leader's quarterly series.

| Follower, level over the last four quarters | Leader was at that level | Lag |
|---|---|---:|
| S&P 493 non-tech, 1.295% | S&P 493 tech, at quarter index 7.08 (2022 Q4) | 3.10 years |
| S&P 493 tech, 7.605% | Mag 7, at quarter index 6.81 (between 2022 Q3 and 2022 Q4) | 3.17 years |

SPEAKER_NOTES.md: "Tech today (7.6%) is where the Mag 7 were at ChatGPT's launch, and non-tech today (1.3%) is where tech was. Both gaps are about 3 years", to be said "as a question, not a forecast". It also states "The Mag 7 plateaued at ~16% in 2023".

**The two constructions give different lags (about 2 years vs about 3 years) because they measure different things**: (a) compares when each group covered half of its own rise; (b) compares absolute levels. Both use the Mag 7's 106 sentence-comparable calls, whose window starts 2021 Q4.

**(c) Two waves of onset** [sp493/figures_nov13/data/01_firm_onsets.csv, 01_onsets_by_quarter.csv; `onset_quarter()` at `figures_nov13/make_figures.py:240`]. A firm's onset is the first quarter from which it has ≥3 core AI sentences on at least half of its calls from then on.

| Onset bucket | Firms | Tech | Non-tech |
|---|---:|---:|---:|
| Before ChatGPT (onset ≤ 2022 Q3) | 72 | 39 | 33 |
| Wave 1 (2022 Q4 – 2023 Q2) | 62 | 22 | 40 |
| Between (2023 Q3 – 2024 Q3) | 53 | 3 | 50 |
| Wave 2 (2024 Q4 – 2026 Q2) | 134 | 5 | 129 |
| Not yet | 166 | 3 | 163 |
| **Total** | **487** | 72 | 415 |

Onsets in the last two quarters rest on one or two calls (SPEAKER_NOTES.md caveat 4). The notes observe that wave 2 lines up in time with the switch to agent vocabulary and call that "timing, not proof of a cause".

**(d) Firms reaching 1% core share** [figure_numbers.json → fig01]: 52 firms reached a 1% core share in some quarter before ChatGPT; 327 have by now. 211 firms had no core AI sentence in any pre-ChatGPT call; 176 of those have one in the last four quarters. (TALKING_POINTS.md says 324 and 210/196; the 210/196 pair is the fig07 count over firms with calls on both sides.)

**(e) Who talks about AI most outside tech** [figure_numbers.json → fig08; core share, mean of the last four quarters]: FactSet 10.09%, Verisk 9.92%, IQVIA 8.89%, C.H. Robinson 8.86%, Booking 8.58%, Airbnb 8.34%, Moody's 7.76%, News Corp 7.42%, Expedia 7.22%, Veeva 7.22%, FIS 6.89%, Equifax 6.50%, S&P Global 6.45%, Equinix 6.39%, Willis Towers Watson 6.25%. All were below 0.4% before ChatGPT. Highest tech firms [figures_nov13/data/06_firm_core_share_last4q.csv]: Cognizant 28.5%, Adobe 18.1%, ServiceNow 17.2%, Workday 16.6%. TALKING_POINTS.md asks that this be worded "talks about AI the most", never "AI washes".

**Consistency notes on the two figure sets.**
- `sp493/figures/` (`make_figures.py`) was built after the page-furniture fix and matches the current `call_measures.csv`. It needs `sentences.csv.gz` (local only) for figs 5, 6 and 9, so it cannot be re-run on the audit machine.
- `sp493/figures_nov13/` was built before the fix: its "at a glance" tile says core share 0.47% → 5.28% for tech and 0.08% → 0.65% for non-tech (current: 0.471% → 5.292%, 0.076% → 0.650%), and "10,491 of 10,535 eligible" (the ledger says 10,536). Its script imports `sp493/analysis_full/meeting_figures.py`, which exists on the `sp493-full-coverage` and `graphs-nov13` branches but not on `main`, so **it does not run on `main` as checked out**.
- The Mag 7 series in both is the core share of the 106 sentence-comparable calls from `brief_numbers.json` (ultimately `mag7_word_share.csv`).

---

## 9. Validation

**Status in one paragraph, both samples.** Nothing has been human-coded in either. **Mag 7:** a 150-row review sheet exists and is blank; the only human check is a 40-sentence spot check from September (§9.8). **S&P 493:** the sample is drawn (900 units, 326 firms) and its key is committed; it was drawn on Nov 9 from the 10,470-call corpus and **has not been rebuilt** after the 21 recovered transcripts and the Nov 11 page-furniture fix, so its cell populations no longer match the current corpus exactly (5,402,637 units then; 5,407,402 now) and its `source_unit_id` indexes for FactSet-layout official calls may have shifted. The file coders would see (`sample.csv`) is git-ignored and is **not on this machine**; neither is `sentences.csv.gz`, which it is built from. **No unit has been coded by anyone.** No label file, adjudication file or `validation_results.csv` exists. Scoring code (kappa, weighted precision/recall/specificity, Rogan–Gladen) is written and unit-tested on synthetic labels. Precision and recall of the filter on the S&P 493 are therefore unmeasured today.

**File names.** No file named `AI_validation_sample_900.csv` or `AI_coding_guide.txt` exists in the repo [ran: find]. The rewritten coding guide refers to the coder sheet as "the sample file (AI_validation_sample_900.csv)", so that is the name under which `sp493/validation/sample.csv` was sent out. The repo files are `sample.csv` (coder sheet, local only, not on this machine), `sp493/validation/sample_key.csv` (hidden key, committed) and `sp493/validation/CODING_GUIDE.md`.

### 9.1 How the 900 were drawn

Script: `sp493/validation/build_sample.py` (`python sp493/validation/build_sample.py --total 900 --seed 20261107`). Input: `sp493/analysis_full/sentences.csv.gz` (every classified unit).

**Strata (cells) = period × source tier × filter tier = 2 × 4 × 4 = 32 cells.**
- Period: `pre` / `post` (the `post_chatgpt` flag, i.e. call date ≥ 2022-11-30).
- Source tier: `official`, `machine`, `fool`, `secondary`.
- Filter tier [build_sample.py:41-44]:

```python
def filter_tier(u):
    if u["kind"] == "ai":
        return "weak" if u["uncertain"] == "1" else "core"
    return "borderline" if u["kind"] in ("auto", "infra") else "none"
```

**Budget by filter tier** [build_sample.py:33]: `BUDGET_SHARE = {"core": 0.20, "weak": 0.30, "borderline": 0.15, "none": 0.35}` → 180 core, 270 weak, 135 borderline, 315 none.

**Allocation within a tier:** the tier's budget is spread evenly over its non-empty period × source cells, never above what a cell can supply [build_sample.py:51-71].

**Firm cap:** at most `CELL_FIRM_CAP = 3` units from one firm in one cell. A cell's capacity is Σ over firms of min(units, 3), which is why the machine cells (7 firms) get fewer units and the remainder moves to other cells.

**Short units:** units under `MIN_WORDS = 6` words are left out of the `none` tier ("they cannot carry AI content") and counted separately: 1,004,473 units, 19% of the corpus. They are in no stratum and are never sampled.

**Selection is deterministic:** within a cell, units are ordered by `SHA-256(f"{seed}:{unit_id}")` and taken in that order subject to the firm cap [build_sample.py:47-48]. The final list is shuffled with `random.Random(seed)` and given opaque ids `V0001`…`V0900`.

**Is it firm-stratified?** Not as a stratum. Firm enters only through the per-cell cap of 3. The emails' "stratified by period, source, firm and filter tier" should read "stratified by period, source and filter tier, with a per-firm cap".

**Table 9a. Cell sizes: sampled units / population units** [sp493/validation/strata_population.csv]

| Period | Source | core | weak | borderline | none | Sampled | Short units excluded from `none` |
|---|---|---|---|---|---|---:|---:|
| pre | official | 29 / 89 | 42 / 591 | 18 / 1,083 | 47 / 72,993 | 136 | 16,906 |
| pre | machine | 2 / 2 | 9 / 12 | 13 / 45 | 15 / 3,777 | 39 | 861 |
| pre | fool | 29 / 1,597 | 42 / 6,030 | 18 / 12,594 | 47 / 890,655 | 136 | 214,672 |
| pre | secondary | 28 / 628 | 41 / 2,266 | 18 / 5,260 | 47 / 394,123 | 134 | 89,681 |
| post | official | 28 / 8,976 | 41 / 4,207 | 17 / 7,585 | 47 / 410,079 | 133 | 93,783 |
| post | machine | 8 / 127 | 13 / 20 | 17 / 352 | 18 / 13,338 | 56 | 3,315 |
| post | fool | 28 / 10,151 | 41 / 5,719 | 17 / 9,983 | 47 / 627,728 | 133 | 154,937 |
| post | secondary | 28 / 30,233 | 41 / 15,149 | 17 / 34,404 | 47 / 1,828,368 | 133 | 430,318 |
| **Total** | | **180 / 51,803** | **270 / 33,994** | **135 / 71,306** | **315 / 4,241,061** | **900 / 4,398,164** | **1,004,473** |

Population + short units = 4,398,164 + 1,004,473 = 5,402,637 = the corpus total of the Nov 9 run (10,470 calls). The current corpus has 5,407,402 units in 10,491 calls, so the weights are slightly out of date.

Marginals of the sample [sp493/validation/sample_key.csv]: period pre 445 / post 455; source official 269, fool 269, secondary 267, machine 95; year 2021 204, 2022 271, 2023 121, 2024 125, 2025 115, 2026 64.

**Sampling weights.** `weight = cell_population / cell_sample` (column `weight` in `sample_key.csv`), i.e. the number of population units each sampled unit stands for [build_sample.py, key-writing block]. Range by filter tier: core 1.0–1,079.75; weak 1.33–369.49; borderline 3.46–2,023.8; none 251.8–38,901.4. The `none` units from `post/secondary` each stand for 38,901 units. `score.py` does not use the `weight` column directly; it re-weights cell means by `cell_population`, which is equivalent.

**Seed:** 20261107.

### 9.2 Why 900 and 326 firms; distribution across firms

- **Why 900:** it is the script's default `--total`, inside Prof. Schloetzer's requested range of 800–1,000 units [README_TANUSH.md §1; TASK.md B6]. No power calculation or precision target is recorded anywhere in the repo.
- **Why 326 firms:** not a design parameter. It is the number of distinct firms that the hash ordering and the 3-per-firm-per-cell cap happened to produce [ran: snippet on sample_key.csv].
- **Units per firm:** mean 2.76, median 2, max 22. 129 firms have 1 unit, 81 have 2, 41 have 3, 27 have 4, 13 have 5, 14 have 6, 9 have 7, and 12 firms have 8 or more.
- **The heaviest firms are the machine-transcript and official-pre firms:** AEP 22, ZBRA 22, NSC 20, DELL 18, FOXA 17, IBM 12, HPE 10, PWR 10. The 95 machine-tier units come from 7 firms.
- **By sector:** Information Technology 240, Industrials 147, Financials 138, Health Care 71, Consumer Discretionary 69, Utilities 55, Consumer Staples 42, Communication Services 42, Real Estate 38, Materials 37, Energy 21. Sector is not a stratum; IT is over-represented (27% of the sample vs 15% of measured calls) because core and weak units concentrate there.
- **What triggered the sampled flagged units** [ran: snippet on `matched_terms`]: of the 270 weak units, 172 carry "model (bare)", 35 "autonomous driving", 35 "agent", 18 "algorithm"; of the 180 core units, 118 carry "AI", 23 a named AI product, 22 "machine learning", 14 "artificial intelligence".

### 9.3 Blinding and context window

- **Context window:** the unit plus **one unit before and one unit after** from the same call (`previous_unit`, `text`, `next_unit`). Neighbours are taken by unit index (`idx ± 1`), so they can belong to a different speaker turn or section [build_sample.py, neighbours block].
- **Coders see:** an opaque id (`V0001`…), the ticker, and the three text fields.
- **Coders do not see:** the filter tier, the matched terms, the quarter or date, the source, the period. The real unit id is hidden because it names the quarter. The mapping is in `sample_key.csv` (`source_unit_id`).
- **Limits of the blinding:** the ticker is shown, and the text itself can reveal the period (e.g. a sentence naming ChatGPT). Row order is shuffled across strata.
- **Protocol:** two coders code all units independently first; "Afterward, we'll go through any sentences where the two of you differ" [CODING_GUIDE.md]. `score.py` reads an `adjudicated_about_ai` column if present; the classifier's data contract requires adjudications in a separate file [sp493/classifier/SCHEMA.md]. The guide no longer names where adjudications go.
- Planned coders: Prof. Schloetzer and an undergraduate [README_TANUSH.md §1].

### 9.4 The coding guide, in full

`sp493/validation/CODING_GUIDE.md` as on `main` (112 lines; rewritten on 2026-11-10, commit `d5eaebd4`, "warmer coding guide"), verbatim:

````markdown
# Coding guide: is this sentence about AI?

Thank you so much for helping with this. We really appreciate your time.

This guide explains what we're hoping to learn and how to mark each sentence. Most sentences take
about 20 seconds, and there's no need to do them all in one sitting.

## Why we're asking

Our keyword filter flags sentences in earnings calls that seem to be about AI. Your judgment shows
us how often the filter gets it right, and how much AI talk it misses, before and after ChatGPT.
There are no trick questions. Many sentences will have nothing to do with AI, and that's on
purpose: most were picked at random.

## What's in the spreadsheet

Each row of the sample file (AI_validation_sample_900.csv) has:

- the company's ticker
- the sentence to look at (`text`)
- the sentence just before it (`previous_unit`) and just after it (`next_unit`), for context

We've left out the date and the reason each sentence was picked, so your read is a fresh one.

## What to fill in

Each of you gets your own set of columns: one person fills in the `coder1_` columns and the other
the `coder2_` columns. It helps our agreement check if you each work through the sheet on your own
first. We'd love to hear about the tricky ones afterward.

- **about_ai:** `1` if the sentence is about artificial intelligence, `0` if it isn't, and
  `unclear` if you really can't tell.
- **tone (optional):** for AI sentences only, `positive`, `neutral` or `negative`. Please feel free
  to skip this if you're short on time.
- **notes:** anything you'd like us to know, in a few words.

## Sentences that count as about AI

A sentence counts when it talks about AI technology, or about the company's products, spending,
plans, risks or results that involve it. For example:

- **AI technology by name:** AI, artificial intelligence, machine learning, deep learning, neural
  networks, generative AI, large language models, chatbots, AI agents ("agentic"), computer vision,
  natural language processing, or models that learn from data.
- **AI products and partners:** ChatGPT, Copilot, Gemini, Watson, Einstein, or AI features in the
  company's own products.
- **Infrastructure that's clearly for AI:** "data centers to support AI demand," "GPUs for
  training."
- **Older wording that clearly means AI:** "machine-learning-based fraud detection," "predictive
  analytics that learns from claims data."
- **An analyst's question** about any of these.

## Sentences that usually don't

- **"Model" in its everyday business sense:** business model, operating model, financial or
  pricing model, a car or product model.
- **Automation, robotics, software or analytics with no sign of AI:** "we automated our billing,"
  "our analytics team," "digital transformation."
- **Data centers, computing or chips** with nothing tying them to AI.
- **"Agent" meaning a person:** insurance, real-estate or transfer agents.
- **"Inference" or "tokens" in their everyday sense:** "the inference we draw," "loyalty tokens."
- **Standard legal safe-harbor language,** even when it mentions technology risks in general.

## A few tips for tricky sentences

- **It's the sentence that matters, not the company.** A bank talking about AI counts; a chip maker
  talking about pricing doesn't.
- **The neighboring sentences help with words like "it" or "this."** If `text` says "it's growing
  fast" right after a sentence about the company's AI assistant, that's a `1`. A sentence doesn't
  count just because its neighbor mentions AI, though.
- **A quick mention still counts.** "We're seeing demand across cloud, AI and 5G" is a `1`.
- **Go by meaning rather than keywords.** "The model year 2025 lineup" is a `0`.
- **Please go only by what's on the page,** rather than what you know about the company or what it
  did later.
- **`unclear` is there for the genuinely hard ones.** A short note on why is really helpful.

## Tone (optional, AI sentences only)

- **positive:** opportunity, benefit, growth or excitement. "AI is driving meaningful efficiency
  gains in our claims process."
- **negative:** risk, cost, concern, a limitation, or pulling back. "We're being careful about AI
  spending until returns are clearer."
- **neutral:** a factual description, or a question with no stance. "We launched an AI assistant
  for agents in the third quarter."

## Some examples

These are made up, just to show how we'd mark them.

1. "Generative AI is now embedded in our customer-service platform." **1, positive.** AI by name,
   described as a benefit.
2. "We continue to refine our operating model across regions." **0.** Here "model" means how the
   business is run.
3. "Can you talk about how you're using machine learning in underwriting?" **1, neutral.** An
   analyst asking about AI.
4. "Our agents wrote a record number of policies this quarter." **0.** These agents are people.
5. "Demand for data center capacity remains strong," right after a sentence about AI training
   workloads. **1, positive.** The context ties the capacity to AI.
6. The same sentence with no AI nearby. **0.** Nothing links it to AI.
7. "We automated invoice matching, saving 2,000 hours." **0.** Automation without any sign of AI.
8. "The new copilot drafts responses for our service reps." **1, neutral.** An AI product.
9. "Higher costs for AI tools weighed on margins this quarter." **1, negative.** AI as a cost.
10. "That model has served us well for twenty years," right after a sentence about pricing.
    **0.** A pricing model.

## When you're finished

Please save your copy with your initials in the file name (for example
`sample_labels_JS.csv`) and email it back to us. Leaving the other columns as they are helps us
match your answers up. Afterward, we'll go through any sentences where the two of you differ.

If anything is unclear along the way, we're always happy to help. Thank you again!
````

What changed from the Nov 9 version: tone and layout (bullets instead of tables, a "Why we're asking" section), the estimate of 20 seconds per sentence instead of 30, and the file name. The definitions of what counts and what does not, the six rules for hard cases and the ten worked examples are the same in substance.

Points where the guide and the filter define "AI" differently (facts, relevant to interpreting precision and recall):
- The guide counts "Watson", "Einstein" and "predictive models that learn from data" as AI; the filter's lists have none of these.
- The guide counts infrastructure "explicitly for AI"; the filter puts infrastructure words in the borderline (non-AI) bucket unless an AI term is in the same sentence.
- The guide codes a sentence 1 when context shows "it" refers to an AI system; the filter never uses context.
- The guide excludes safe-harbor boilerplate; the filter counts it if it has a term.

### 9.5 Columns

`sp493/validation/sample.csv` (what coders see; written by `build_sample.py`; not on this machine) — 11 columns:

| Column | Content |
|---|---|
| `unit_id` | Opaque id `V0001`–`V0900` |
| `ticker` | Firm |
| `previous_unit`, `text`, `next_unit` | The unit to code with one unit of context either side |
| `coder1_about_ai`, `coder1_tone`, `coder1_notes` | Blank, for coder 1 |
| `coder2_about_ai`, `coder2_tone`, `coder2_notes` | Blank, for coder 2 |

`sp493/validation/sample_key.csv` (hidden key; committed; 900 rows, 12 columns):

| Column | Type | Content |
|---|---|---|
| `unit_id` | str | `V0001`–`V0900` |
| `source_unit_id` | str | `<TICKER>_<YYYY>Q<q>_<unit index>`, joins to `sentences.csv.gz` |
| `ticker` | str | |
| `calendar_year`, `calendar_quarter` | int | |
| `period` | str | `pre` / `post` |
| `source_tier` | str | `official` / `machine` / `fool` / `secondary` |
| `filter_tier` | str | `core` / `weak` / `borderline` / `none` |
| `matched_terms` | str | The filter's matched term names, `;`-separated (blank for borderline and none) |
| `cell_population` | int | Units in the cell in the full corpus |
| `cell_sample` | int | Units sampled from the cell |
| `weight` | float | `cell_population / cell_sample` |

**Reproducibility check done for this brief.** Because neither `sentences.csv.gz` nor `sample.csv` is on this machine, the measure was re-run into a scratch folder and `build_sample.py` was run on that output with the default seed (writing only to the scratch folder). The regenerated `sample_key.csv` is identical to the committed one (same 900 units, same `V` codes) and `strata_population.csv` is identical. So `sample.csv` can be rebuilt exactly from the transcripts. In the regenerated sheet: 900 rows; 2 rows have a blank `previous_unit` (the unit is the first of its call); sampled sentences have a mean of 24.4 words (median 22, min 5, max 94). [ran: scratch scripts]

### 9.6 Scoring code, and the planned classifier: what is ready

**`sp493/validation/score.py` — written, tested (`tests/test_validation_score.py`, 2 tests, pass), never run on real labels.**

Usage: `python sp493/validation/score.py LABELS.csv [LABELS2.csv ...] [--key sample_key.csv] [--out validation_results.csv]`.

Inputs: one or more copies of `sample.csv` with `coder1_about_ai` / `coder2_about_ai` (and optionally `adjudicated_about_ai`) filled, merged on `unit_id`; plus `sample_key.csv`. Accepted label spellings: `1/yes/y/true/ai`, `0/no/n/false`, `unclear/?/u`.

Output: `sp493/validation/validation_results.csv` with columns `group, measure, estimate, ci_lo, ci_hi, labeled_units`, for groups `agreement`, `overall`, `period=…`, `source=…`, and `period=…, source=…`.

Function signatures [sp493/validation/score.py]:

```python
def norm(v)                         # line 33: normalise a label cell to "1" / "0" / "unclear" / None
def load_labels(paths)              # line 44: {unit_id: {coder1_about_ai, coder2_about_ai, adjudicated_about_ai}}
def cohen_kappa(pairs, cats)        # line 55: Cohen's kappa for a list of (coder1, coder2) pairs over categories `cats`
def gold_labels(labels)             # line 65: -> (gold {unit_id: 0/1}, n unresolved disagreements, n unclear)
def estimate(cells)                 # line 83: cells = {(period, source, filter_tier): (population, [gold 0/1 ...])} -> dict of estimates
def boot(cells, rng)                # line 109: resample labelled units with replacement within each cell
def score(key_rows, gold)           # line 113: -> list of result rows for every group, with bootstrap CIs
def main()                          # line 144
```

What each piece computes:

| Quantity | Definition in the code |
|---|---|
| **Inter-coder agreement** | `kappa_3cat` (Cohen's κ over 1 / 0 / unclear, all double-coded units), `kappa_binary` (κ over units where neither coder said unclear), `percent_agreement`. **Krippendorff's α is not implemented.** No CI on κ |
| **Gold label** | `adjudicated_about_ai` if filled; otherwise the coders' label when they agree (or the single coder's label if only one coded). Unresolved disagreements and `unclear` gold labels are dropped and counted |
| **Flagged by the filter** | filter tier `core` or `weak` (`POS = {"core", "weak"}`). Borderline and none are "not flagged" |
| **Stratified estimator** | For each cell with labels, *p_cell* = share of labelled units that are truly AI; population quantities are Σ *N_cell* × *p_cell* |
| `observed_share` | Σ *N* over flagged cells ÷ Σ *N* |
| `true_share` | Σ *N·p* ÷ Σ *N* (the stratified estimate of the true AI share) |
| `precision_any`, `precision_core`, `precision_weak` | Σ *N·p* over flagged (core / weak) cells ÷ Σ *N* over those cells |
| `recall_any` | Σ *N·p* over flagged cells ÷ Σ *N·p* over all cells |
| `specificity` | Σ *N·(1−p)* over unflagged cells ÷ Σ *N·(1−p)* over all cells |
| `corrected_share` (**Rogan–Gladen**) | `(observed_share + specificity − 1) / (recall_any + specificity − 1)`, clipped to [0, 1]; `None` if `recall + specificity − 1 ≤ 0` |
| **CIs** | Percentile bootstrap, 1,000 draws, seed 20261107, resampling labelled units **within each cell** (not by firm) |
| **Groups** | overall; by period; by source tier; by period × source tier. Not by sector and not by tech/non-tech |

```python
    sens, spec = out["recall_any"], out["specificity"]
    if sens is not None and spec is not None and sens + spec - 1 > 0:
        out["corrected_share"] = min(1.0, max(0.0, (out["observed_share"] + spec - 1) / (sens + spec - 1)))
```
[sp493/validation/score.py:101-103]

Facts about this estimator the writer should have before describing it:
- All shares here are **unit-level, pooled over the cell populations**, which exclude the 1,004,473 short unflagged units. They are not the call-mean shares of the headline (0.74% → 2.12%). No code applies a correction to the call-level or quarterly series.
- With recall and specificity estimated from the same stratified sample, the Rogan–Gladen `corrected_share` is algebraically the same quantity as `true_share` (substituting the definitions gives Σ *N·p* ÷ Σ *N*). The unit test asserts exactly this (`tests/test_validation_score.py:52-53`: both equal 300/1300, with the comment "Rogan-Gladen recovers the true share"). So within a group it adds no information beyond the stratified estimate; it becomes a distinct tool only if sensitivity and specificity from the sample are applied to other observed shares (by quarter, by sector), which no code does yet for the keyword measure.
- Recall depends almost entirely on the `none` cells: 315 sampled units stand for 4.24 million. With a true AI rate among unflagged units that is likely well under 1%, most `none` cells will contain zero positives, and one positive in a `post/secondary` `none` cell is weighted as 38,901 units.
- `precision_weak` for the pre period rests on 134 units (42 + 9 + 42 + 41).

**A second, separate implementation** is in `sp493/classifier/` (not yet run; blocked on labels): `prepare_labels.py` (requires adjudication), `train_evaluate.py` (grouped nested cross-validation by firm; reports precision, recall, specificity, F1, κ, AUC for the classifier **and the keyword filter**, sample- and population-weighted, with firm-bootstrap CIs, by period, source, **GICS sector** and filter tier; exact McNemar test), `score_full_corpus.py` (call-level shares and pre/post change with a Rogan–Gladen correction using out-of-fold sensitivity and specificity). Outputs would go to `sp493/classifier/results/`, which is empty. [sp493/classifier/README.md, METHODS.md]

**A third piece, new on `main`: a tokenizer for a planned model** (`sp493/model/`, commits `5f78f8a1`, `d3f73160`, `11dedcd5`).
- `tokenizer.py`: a byte-pair-encoding tokenizer trained from scratch on the S&P 493 sentences (`sentences.csv.gz`, 5,407,402 sentences): 16,000 tokens, cased, every digit its own token, and ten AI acronyms always kept as single tokens (`PROTECTED = ["AI", "AIs", "A.I.", "GenAI", "OpenAI", "ChatGPT", "LLM", "LLMs", "AGI", "NLP"]`). Deterministic training.
- `out/tokenizer.json`, `out/tokenizer_report.md`: the trained vocabulary and a report (mean 21.1 tokens per sentence; a previous + target + next window has a median of 64 tokens and 3.32% exceed 128; `[UNK]` is 0.0018% of tokens; 698 sentences contain characters outside the range, 331 of them from broken encodings).
- `check_tokenizer.py`: round-trip and determinism checks over the full corpus. `tests/test_tokenizer.py`, `tests/test_check_tokenizer.py`.
- `figures/architecture_model.png`, `architecture_pipeline.png`: diagrams of the intended model. The tokenizer docstring mentions a "small model" and a "specificity head: quantified vs vague"; TALKING_POINTS.md says the generic-AI observation "is exactly what the specificity part of the classifier is meant to measure".
- **No model code, training script, weights or result exists.** The tokenizer is not used by any number in this brief. How this planned model relates to the embedding-plus-logistic-regression classifier in `sp493/classifier/` is not stated anywhere in the repo.

### 9.7 Unflagged units and recall

Yes: unflagged units are in the sample. 315 `none` units (35%) and 135 `borderline` units (15%) are not flagged by the filter, so recall and specificity can be estimated. Two limits: units under 6 words with no match are excluded from the frame (treated as not AI by construction), and see the note on sparse positives above.

### 9.8 Mag 7: the earlier 150-unit precision check and other checks

It exists as a file and has **no results**. `earnings_calls_canonical/manual_review_sample.csv`: 150 AI rows from the Mag 7 base build (seed 20261006; 79 core, 71 weak-only), all judgment columns blank in all 150 rows [§10.6].

Other earlier checks, all Mag 7 or pre-full-corpus:

| Check | Sample | Coded by | Result |
|---|---|---|---|
| Legacy precision spot check | 40 random AI sentences from the 105-call Mag 7 corpus, seed 20260930 | "read by hand"; reader not named; no per-row judgments stored | 33 of 40 (82.5%) clearly AI, 4 arguable, 3 not AI. Core-term matches 28 / 28. Weak-only 12: 5 clear, 4 arguable, 3 not AI [earnings_calls_ai_only/FILTER_METHOD.md] |
| Legacy recall spot check | 8 Mag 7 transcripts, 12 core terms counted in source vs output | code | all hits recovered except 2 in an ad headline |
| Gate 4 manual review sample | 150 AI rows | nobody | blank |
| Old-vernacular coder sheet | 400 unflagged units (half-1 Fool calls + Mag 7) with context | nobody | blank [analysis_calls/out_vernacular/coder_sheet_old_vernacular.csv] |
| Blinded SEC passage annotation | 255 SEC passages | two LLM coders + LLM adjudicator | not a check of this filter; no human labels (§11.3) |

So the only human-read evidence on the filter's precision anywhere in the project is the 40-sentence Mag 7 spot check, in which 7 of 12 weak-only sentences were not clearly about AI.

---

## 10. Mag 7 reference detail

The Mag 7 results that have an S&P 493 counterpart are in §1–§9. This section keeps the supporting detail: the three builds and the 17 extra calls, file-level sources, exact topic and older-vocabulary lists, data dictionary, interface facts and document conflicts. By request it leaves out the Mag 7-only analyses (tone, opportunity/risk classifier, agent launches, model-release alignment); §11 lists where those live. It was produced by a separate read-only pass over the Mag 7 files on 2026-11-10; the Mag 7 files have not changed since (`git diff 1305342f..11dedcd5` touches none of them). Source tags: `[file]` = read from that file; `[ran: …]` = printed by a scratch script run on the named file (repo venv: Python 3.13.14, nltk 3.10.2). Sub-section numbers are 10.1–10.10.

**Four things to know first**

1. **There are two Mag 7 builds.** The "base" build has 116 calls; the "extended" build has 133. Every headline number (6% → 21%, 2,788 weak-only units, 10,382 AI units) belongs to the extended build, which includes the 17 calls from the unapproved folder.
2. **"Working Draft Iteration 1" is not in the repo** (§10.2). Its numbers can be checked against the outputs here, but its text cannot.
3. **The Mag 7 filter has no measured precision or recall.** The 150-row review sheet is blank; the only human check is a 40-sentence spot check (§10.6).
4. **`METHODS_FACTS.md` has two error classes:** the per-firm columns of its topic table do not match the data, and many of its `analysis_calls/*.py` line citations are offset (§10.10, C1 and C2). Its other numbers that were re-run reproduce.

**Mapping to the draft's figures (the draft itself is not in the repo, so this mapping is by content):** the generative-AI vs agents topic shift is `figures_calls_extended/fig4a_topic_storyline.png` (numbers in §10.4, "Generative AI vs agents"); agent talk vs agent releases is `fig7_agents_vs_openclaw_hermes.png` and `fig8_agent_launch_timeline.png` (§10.4, "Agent talk vs agent product releases"). The 6% → 21% figure is `fig1_headline_ai_talk.png`.

**Are the Mag 7 in the S&P 493 pipeline?** Partly, and more than on Nov 10: the meeting figures on `main` now plot Mag 7 series beside the S&P 493 (§8.14). The ledger and `call_measures.csv` contain no Mag 7 rows. `sp493/analysis_full/summarize.py` separately runs the same filter over the 133 Mag 7 raw files and writes `sp493/analysis_full/mag7_word_share.csv`, which feeds the Mag 7 line of the Nov 13 brief (§10.9).

### 10.1 Where the Mag 7 corpus lives

#### Folders and counts

| Folder | Contents | Files |
|---|---|---|
| `earnings_calls/<company>/<company>_<period>.md` | Raw transcripts, tracked corpus | 116: alphabet 18, amazon 15, apple 15, meta 19, microsoft 19, nvidia 15, tesla 15 [ran: `ls` per folder] |
| `earnings_calls_pre2022_extra/<company>/` | The 17 "extra" pre-ChatGPT calls, kept outside the tracked corpus | 17: alphabet 1, amazon 4, apple 4, nvidia 4, tesla 4; none for meta or microsoft [ran: `ls`] |
| `earnings_calls_ai_only/` | Legacy filter output (`*_ai.md`), original corpus only | 105: 15 per company [ran: `ls`; `_stats.json` has 105 entries] |
| `earnings_calls_canonical/` | Canonical CSVs, base build | 116 calls [`build_validation.json`] |
| `earnings_calls_canonical_extended/` | Canonical CSVs, extended build | 133 calls [`build_validation.json`] |

How the three call counts relate:

- **105** = the original corpus, 15 calls × 7 firms, first post-ChatGPT call onward. `earnings_calls/INDEX.md` is titled "Mag 7, Q4 2022 → Q2 2026".
- **116** = 105 + 11 official IR transcripts acquired on 2026-10-06 ("Gate 2"): Alphabet 2022 Q1–Q3, Meta 2021 Q4 – 2022 Q3, Microsoft FY22 Q2 – FY23 Q1 [`earnings_calls/ACQUISITION_LOG.md`; `earnings_call_scope.py:243-245`].
- **133** = 116 + the 17 extras = 7 firms × 19 calendar quarters (Q4 2021 – Q2 2026) [`earnings_call_scope.py:32-34`; `EARNINGS_CALL_SCOPE.md` §2].

#### The "backfill" / "extended" set

- The extended build is made by copying the 17 extras into a scratch copy of `earnings_calls/` and running `python build_earnings_call_canonical.py --out <dir>`. The extras are not merged into `earnings_calls/` in the repo [`earnings_calls_pre2022_extra/README.md`].
- Analysis scripts are pointed at it with env vars `CANON_DIR`, `OUT_DIR`, `FIG_DIR` (and `CALLS_DIR` for 02b and 09) [`analysis_calls/common.py:7-9`].
- Extended outputs: `analysis_calls/out_extended/`, `figures_calls_extended/`. Base (116-call) outputs: `analysis_calls/out/`, `figures_calls/`.
- The 17 extras contribute 7,611 units and 498 AI units [ran: scratch `c.py` on `earnings_calls_canonical_extended/earnings_call_call_units.csv`].

#### Periods per company

| Firm | Base 116: first → last label (calls) | Extended 133: first → last label (calls) |
|---|---|---|
| alphabet | 2022_Q1 → 2026_Q2 (18) | 2021_Q4 → 2026_Q2 (19) |
| amazon | 2022_Q4 → 2026_Q2 (15) | 2021_Q4 → 2026_Q2 (19) |
| apple | FY23_Q1 → FY26_Q3 (15) | FY22_Q1 → FY26_Q3 (19) |
| meta | 2021_Q4 → 2026_Q2 (19) | same (19) |
| microsoft | FY22_Q2 → FY26_Q4 (19) | same (19) |
| nvidia | FY23_Q4 → FY27_Q2 (15) | FY22_Q4 → FY27_Q2 (19) |
| tesla | 2022_Q4 → 2026_Q2 (15) | 2021_Q4 → 2026_Q2 (19) |

[ran: `c.py` on both `earnings_call_call_units.csv` files]

Pre-ChatGPT calls (calendar quarter before 2022 Q4): 11 in the base build, 28 in the extended build. Post: 105 in both [ran: `c.py`].

#### Fiscal vs calendar naming

- File names keep the label as given: fiscal `FYyy_Qn` for Microsoft, Apple and Nvidia; calendar `YYYY_Qn` for the others. `calendar_year` and `calendar_quarter` are added fields used only for pooling [`EARNINGS_CALL_SCOPE.md` §3].
- The mapping is in `earnings_call_scope.py:41-62`:

```python
    if company in FISCAL:
        m = re.fullmatch(r"FY(\d\d)_Q([1-4])", period_label)
        fy, q = 2000 + int(m[1]), int(m[2])
        if company == "microsoft":
            return {1: (fy - 1, 3), 2: (fy - 1, 4), 3: (fy, 1), 4: (fy, 2)}[q]
        if company == "apple":
            return {1: (fy - 1, 4), 2: (fy, 1), 3: (fy, 2), 4: (fy, 3)}[q]
        return (fy - 1, q)
    m = re.fullmatch(r"(\d{4})_Q([1-4])", period_label)
    return int(m[1]), int(m[2])
```

- Nvidia's fiscal quarters run about one month behind the calendar quarter they are assigned to. Example: FY23 Q4 (Nov 2022 – Jan 2023) is calendar 2022 Q4 [`EARNINGS_CALL_SCOPE.md` §3].
- "Post-ChatGPT" is defined by reported calendar quarter, not call date: `FIRST_POST_QUARTER = (2022, 4)` [`analysis_calls/common.py:14`].

#### Source of each transcript (extended build, 133 calls)

`source_type` is assigned by string tests on each file's metadata header [`earnings_call_scope.py:132-148`].

| source_type | Calls | Firms |
|---|---:|---|
| official_ir_transcript_pdf | 37 | Alphabet 18, Meta 19 |
| official_ir_transcript_html | 15 | Microsoft 15 |
| official_ir_transcript_docx | 4 | Microsoft 4 (FY22 Q2 – FY23 Q1) |
| official_ir_pdf_factset_callstreet | 6 | Nvidia FY26 Q1 – FY27 Q2 |
| unknown | 1 | alphabet_2021_Q4 (see below) |
| machine_transcript_whisper_of_official_ir_audio | 19 | Amazon 19 |
| third_party_transcript_motley_fool | 29 | Apple 6, Nvidia 12, Tesla 11 |
| youtube_auto_captions | 22 | Apple 13, Tesla 8, Nvidia 1 |

[ran: `c.py` crosstab on extended `earnings_call_call_units.csv`]

- In the base 116 the mix is: official PDF 37, HTML 15, DOCX 4, FactSet 6, Whisper 15, Motley Fool 18 (Apple 2, Nvidia 8, Tesla 8), YouTube captions 21 (Apple 13, Tesla 7, Nvidia 1) [ran: `c.py`].
- `alphabet_2021_Q4` is typed `unknown` only because its header reads "official Alphabet transcript PDF (removed from abc.xyz; retrieved from an Internet Archive capture dated 2024-07-16)", which does not contain the substring "official transcript" tested at `earnings_call_scope.py:146` [file header; code].
- The YouTube captions are of third-party uploads for Apple (Benzinga, Shacknews, EARNMOAR), of Tesla's own channel for Tesla except 2026 Q2 (Benzinga), and of Yahoo Finance for Nvidia FY24 Q4 [ran: grep of `**Source:**` header lines].
- Amazon is Amazon IR audio transcribed locally with `faster-whisper small.en`, with no speaker labels [file headers; `earnings_calls/INDEX.md`].

#### The "17 pre-2023 non-company-source calls" claim

The count of 17 is correct. `EARNINGS_CALL_SCOPE.md` §10 calls them "The 17 pre-2023 calls from non-company sources". By file header, they are not all third-party text:

| # | Call(s) | Calendar | Source per file header | unit_type |
|---|---|---|---|---|
| 1 | alphabet_2021_Q4 | 2021 Q4 | Official Alphabet PDF via Internet Archive | sentence |
| 2–5 | amazon_2021_Q4, 2022_Q1, 2022_Q2, 2022_Q3 | 2021 Q4 – 2022 Q3 | Amazon IR audio (q4cdn), faster-whisper small.en | whisper_unit |
| 6–9 | apple_FY22_Q1 … FY22_Q4 | 2021 Q4 – 2022 Q3 | Motley Fool | sentence |
| 10–13 | nvidia_FY22_Q4, FY23_Q1, FY23_Q2, FY23_Q3 | 2021 Q4 – 2022 Q3 | Motley Fool | sentence |
| 14, 16, 17 | tesla_2021_Q4, 2022_Q2, 2022_Q3 | 2021 Q4, 2022 Q2, 2022 Q3 | Motley Fool | sentence |
| 15 | tesla_2022_Q1 | 2022 Q1 | YouTube auto-captions of Tesla's own upload | caption_segment |

[ran: header dump of all 17 files; unit types from `c.py`]

- Breakdown: 11 Motley Fool, 4 Whisper of official audio, 1 archived official PDF, 1 YouTube captions.
- All 17 are calendar Q4 2021 – Q3 2022. They are exactly the 17 pre-launch calls whose `source_type` does not start with "official" [ran: `c.py`].
- The other 11 pre-launch calls (Alphabet 2022 Q1–Q3, Meta ×4, Microsoft ×4) are official IR text.
- 12 of the 17 are sentence-comparable and enter the headline before/after number; the 4 Amazon calls and tesla_2022_Q1 do not [ran: `c.py`].
- In the extended CSV the 17 extras show `acquisition_status = already_present` and `source_file = earnings_calls/...`, an artifact of the scratch-copy build [ran: `c.py`].

Approval status is recorded inconsistently:

- `EARNINGS_CALL_SCOPE.md` §10 says "Approved 2026-10-10 (Advik)".
- `earnings_calls_pre2022_extra/README.md` says they "have not been approved".
- `analysis_calls/10_old_vernacular.py:10` says "NOT approved by Advik".
- `sp493/analysis_full/summarize.py:115` labels them "pre2022_extra (unapproved source)".

---

### 10.2 "Working Draft Iteration 1" / Dyer, Lang & Stice-Lawrence

**Not found.** I searched tracked and untracked files (excluding `.venv`, `.git`) for "Working Draft", "Iteration 1" and "Dyer" [ran: `git grep -il` and `grep -rIl`].

- "Working Draft" appears once, in `archive/sec_pipeline/INTRO_REFERENCE.md:356`: `"Working Draft" ambiguity (NotebookLM-sourced) | External to this repo | **Open** — flagged by the user as unresolved; not found in this repo`.
- "Dyer" appears only as people's names inside S&P 493 transcripts (e.g. "Corey Dyer", "Russ Dyer", "Jodi Dyer") under `sp493/`.
- "Iteration 1" has no relevant hit.
- There are no `.docx`, `.doc`, `.tex`, `.rtf` or `.odt` files, and no PDFs outside `cache/` and `.venv` [ran: `find`].
- The only draft-named files are `sp493/DATA_SECTION_DRAFT.md`, `sp493/coverage/prof_update_draft.md` and `sp493/coverage/ir_request_drafts.md`, all in the S&P 493 area.

---

### 10.3 The Mag 7 filter (`filter_earnings_calls.py`, 1,184 lines)

#### Git history

`git log --follow --format='%h %ad %s' --date=short -- filter_earnings_calls.py` returns three commits, all on 2026-09-30 by kash2nasty:

```
c1dd6c68 2026-09-30 first batch of transcripts filtered        (19:47:47 -0400)
fb184fe2 2026-09-30 Filter earnings calls to AI sentences for all 7 companies   (19:45:10)
4b47e6a1 2026-09-30 first earning call filters                 (19:40:57)
```

- The file is unchanged since then.
- Commit `a33883b7` (2026-09-30 19:48:22, "Treat x.ai/Character.ai as AI; fill in FILTER_METHOD validation") touched only `FILTER_METHOD.md` and `_validation.json` [ran: `git show --stat`].
- SHA-256 of the file on disk begins `3a9b355c5877` (LF line endings) [ran: `d.py`]. The same hash is recorded in `sp493/ENVIRONMENT.txt` and in the extended build's `extraction_version`.
- The base build's `extraction_version` shows `77253990a036`, which is the hash of the same file with CRLF line endings [ran: hash of CRLF-converted bytes]. Same code, different checkout line endings.

#### Unit of analysis

- The unit is one parsed transcript "unit", split within a speaker turn [`filter_earnings_calls.py:910-912`].
- The canonical build names four unit types [`build_earnings_call_canonical.py:246-251`]:
  - `sentence`: Punkt sentence from a text transcript.
  - `caption_sentence`: Punkt sentence from punctuated YouTube captions.
  - `whisper_unit`: sentence-like piece of a Whisper transcript.
  - `caption_segment`: one ~30-second caption line from unpunctuated captions (fewer than 1 of `.?!` per 100 words).
- A call is "comparable to sentences" if all its units are `sentence` or all are `caption_sentence` [`build_earnings_call_canonical.py:502`].
- "Passages" exist only as annotation context (anchor ± 1 unit of the same speaker turn) and are never counted [`build_earnings_call_canonical.py:60-65`; `earnings_calls_canonical/README.md`].

#### Sentence splitter (`filter_earnings_calls.py:47, 67-82`)

The library is nltk `PunktTokenizer("english")` plus a custom abbreviation list:

```python
ABBREVIATIONS = {
    "u.s", "u.k", "inc", "vs", "mr", "mrs", "ms", "dr", "no", "e.g", "i.e",
    "approx", "a.i", "corp", "co", "ltd", "jr", "sr", "st", "dept", "fig",
    "est", "cf", "al", "p.m", "a.m", "jan", "feb", "mar", "apr", "jun", "jul",
    "aug", "sep", "sept", "oct", "nov", "dec",
}

_punkt = PunktTokenizer("english")
_punkt._params.abbrev_types.update(ABBREVIATIONS)

def split_sentences(text, unit_mode="punkt"):
    if unit_mode == "lines":
        return [s.strip() for s in text.split("\n") if s.strip()]
    return [s.strip() for s in _punkt.tokenize(text) if s.strip()]
```

Caption and Whisper handling is in `parse_captions` (lines 740-807):

- Unpunctuated captions: `mode = "lines"`, one unit per caption segment (lines 781-784).
- Whisper: a new group starts where the previous segment has no final punctuation and the next starts with a capital; each group is then Punkt-split (lines 785-799).
- Punctuated captions: joined and Punkt-split (lines 800-802).

#### Speaker and section parsers

All are custom regex rules with no external library. The format is chosen by `detect_format` (lines 814-828): company `meta` → meta, `microsoft` → msft, `alphabet` → alphabet; otherwise "callstreet" in the body → factset; "Motley Fool" in the metadata or "Prepared Remarks:" in the body → fool; `[mm:ss]` lines → captions.

| Format | Function (lines) | Speaker rule | Q&A start rule |
|---|---|---|---|
| meta | `parse_meta` (372-436); `META_HEADER`, `META_INLINE` (365-369) | "Name, Title" header lines; inline "Name:" | First Operator turn after management has spoken |
| msft | `parse_msft` (449-475); `MSFT_LABEL`, `INTRO_TITLE` (443-446) | ALL-CAPS "NAME:" labels | Transition phrase, `QA_MARKERS["msft"]` (314-315) |
| factset | `parse_factset` (490-533) | Dotted rule, then name line, then title line | "QUESTION AND ANSWER SECTION" header |
| fool | `parse_fool` (545-609); `FOOL_SPEAKER` (540-541) | "Name -- Title" lines plus the "Call participants:" roster | "Questions & Answers:" header, else `QA_MARKERS["fool"]` |
| alphabet | `parse_alphabet` (667-717); `ALPHA_LABEL` (660-662); `find_inline_pages` (642-655) | Inline "Name, Title:" or "Name (Firm):" | First Operator turn after management |
| captions | `parse_captions` (740-807) | None: every unit is `Speaker not labeled` | Company marker in `QA_MARKERS` (313-327) |

- Shared helpers: `join_lines` (246-259), `split_metadata` (262-267), `SpeakerBook` (287-303), `OPERATOR_INTRO` (306-309), `split_qa` (330-348).
- The canonical build adds two speaker corrections on top (`build_earnings_call_canonical.py:195-239`): `NAME, Firm:` labels left inside Microsoft and Alphabet turns start a new turn, and bare names take the unique labelled variant from the same transcript.

#### Term lists and tier logic

The full keyword lists and the tier-assignment code are quoted verbatim in §6 of this brief. They are the same for the Mag 7 and the S&P 493 (one module, `filter_earnings_calls.py`). Two Mag 7-specific points: `WEAK_OFF = {"tesla": {"model (bare)"}, "apple": {"model (bare)"}}` switches the bare-"model" weak term off for the Tesla and Apple folders only, and the filter itself has no topic sub-dictionaries (the topic dictionary lives in `analysis_calls/04_network.py`, §10.4).

---

### 10.4 Key Mag 7 numbers

#### Corpus totals

| Measure | Base 116 | Extended 133 |
|---|---:|---:|
| Total parsed units (denominator) | 54,350 | 61,961 |
| AI units | 9,884 | 10,382 |
| AI units with a core term | 7,318 | 7,594 |
| **Weak-only AI units (`is_uncertain = 1`)** | 2,566 | **2,788** |
| AI units, prepared / Q&A | 4,981 / 4,903 | 5,165 / 5,217 |
| Borderline automation / infrastructure | 456 / 1,957 | 488 / 2,234 |
| Context-dependent / safe-harbor / long flags | 585 / 0 / 1 | 623 / 0 / 1 |
| Pooled AI share (Σ AI / Σ units) | 18.19% | 16.76% |
| Sentence-comparable calls / units / AI units | 94 / 47,008 / 8,800 | 106 / 53,115 / 9,280 |
| Non-comparable calls | 22 (15 Whisper + 7 caption-segment) | 27 (19 + 8) |

[ran: `c.py` on both `earnings_call_call_units.csv` and `earnings_call_sentences.csv`; matches both `build_validation.json` files]

- The legacy 105-call filter output: 9,669 AI of 48,555 units (19.9%), 2,536 uncertain [ran: sum of `earnings_calls_ai_only/_stats.json`; `earnings_calls_ai_only/INDEX.md` totals row].
- Extended, by firm (units / AI units): alphabet 9,456 / 1,840; amazon 7,925 / 979; apple 7,076 / 321; meta 9,123 / 1,570; microsoft 9,328 / 1,750; nvidia 9,461 / 2,877; tesla 9,592 / 1,045 [ran: `c.py`].

#### "2,788 weak-only units"

This is the count of AI units in the extended build matched only by weak terms, 26.9% of the 10,382 AI units [ran: `c.py`, sum of `is_uncertain`; also sum of `ai_uncertain` in the call-units file].

- By weak trigger (a unit can carry several): autonomous driving 732, AI accelerator name 690, model (bare) 622, agent 305, inference 248, AI platform name 145, tokens 101, Alexa 44, recommendation system 32, algorithm 29, Meta ads-model name 29, model architecture/performance 27 [ran: `c.py`].
- By firm: nvidia 1,071, tesla 618, meta 310, microsoft 295, alphabet 240, amazon 236, apple 18 [ran: `c.py`].
- Pre-launch: 252 of 713 AI units are weak-only. Post-launch: 2,536 of 9,669 [ran: `c.py`].
- 17 AI units are triggered by the machine-transcript lowercase "ai" rule [ran: `c.py`].

#### The AI share "6% → 21%"

- **What it measures:** per call, `share = ai_units / total_units × 100` [`analysis_calls/01_timeseries.py:38`]. The numerator is AI units (core or weak). The denominator is all parsed units in the call, including operator lines, borderline units and non-AI units.
- **Sample:** extended build, sentence-comparable calls only, firms with at least 3 comparable calls both before and after (`balanced_firms`, `01_timeseries.py:47-52`). That gives 6 firms (Alphabet, Apple, Meta, Microsoft, Nvidia, Tesla), 23 pre-launch and 83 post-launch calls. Amazon is excluded because all its calls are Whisper units [ran: `c.py`].
- **Pre/post:** pre = calendar 2021 Q4 – 2022 Q3; post = calendar 2022 Q4 – 2026 Q2.
- **12 of the 23 pre calls are from the 17 extras** [ran: `c.py`].

Three aggregations give nearly the same value:

| Aggregation | Pre | Post | Where it appears |
|---|---:|---:|---|
| A. Mean over quarters of the cross-firm quarterly mean | 6.06 | 20.78 | `fig1_headline_ai_talk.png` annotations "6%" / "21%" (`01_timeseries.py:58-59, 77-79`) |
| B. Mean of per-call shares | 6.05 | 20.79 | `analysis_calls/MEETING_SUMMARY.md` ("6.0% … 20.8%"); `out_vernacular/strict_vs_broad.csv` (`mag7_all`, `strict`: 6.05 → 20.79) |
| D. Pooled Σ AI / Σ units | 695 / 11,452 = 6.07 | 8,585 / 41,663 = 20.61 | not plotted |

[ran: `c.py`]

- `strict_vs_broad.csv` (sample `mag7_all`, measure `strict`) adds a firm-bootstrap interval, 1,000 resamples of firms, seed 20261029: pre 6.05 [2.29, 11.86], post 20.79 [14.21, 26.76], difference 14.74 pp [10.45, 17.78], ratio 3.44 [2.20, 7.10] [`strict_vs_broad.csv`; `10_old_vernacular.py:55-56, 246-277`].
- `MEETING_SUMMARY.md` quotes "+14.7 pts, 95% bootstrap CI 11.4 to 17.8" and, without Nvidia, "3.5% to 18.0% (+14.5, CI 12.4 to 16.7)". `METHODS_FACTS.md` (D1) states no script in the repo produces those CIs. UNVERIFIED: I did not re-derive them.
- Per firm, comparable calls, pre → post mean share (n pre / n post) [`analysis_calls/out_extended/ai_share_pre_post.csv`; reproduced in `c.py`]:
  - Alphabet 4.63 → 23.24 (4 / 15)
  - Apple 0.11 → 5.11 (4 / 9)
  - Meta 5.03 → 20.86 (4 / 15)
  - Microsoft 2.83 → 22.69 (4 / 15)
  - Nvidia 18.36 → 33.56 (4 / 15)
  - Tesla 5.07 → 12.44 (3 / 14)
  - Amazon: none
- On the base 116 build the same headline code selects only 3 firms (Alphabet, Meta, Microsoft): 3.97% (11 calls) → 22.26% (45 calls) [ran: `c.py`; matches `strict_vs_broad.csv` `mag7_approved_only_balanced`].
- Core-term-only version (weak-only dropped), `mag7_all`: 4.00% → 15.32%, ratio 3.83 [`strict_vs_broad.csv`].

#### Generative AI vs agents: the topic shift

Script: `analysis_calls/04_network.py`. Figures: `fig4a_topic_storyline.png`, `fig4b_topic_heatmap.png`, `fig3_company_topic_map.png`. Table: `out_extended/topic_first_appearance.csv`.

Topic dictionary, verbatim (`04_network.py:35-55`), applied case-insensitively to `text_verbatim` of AI units only (`load`, lines 79-85):

```python
TOPICS = [
    ("generative AI", "concept", r"generative|gen[- ]?AI|genai"),
    ("AI agents", "concept", r"agentic|AI agents?|\bagents\b"),
    ("LLMs / foundation models", "concept", r"large language model|\bLLMs?\b|language models?|foundation models?|frontier models?"),
    ("machine learning", "concept", r"machine learning|deep learning|neural net"),
    ("AGI / superintelligence", "concept", r"\bAGI\b|superintelligence|general intelligence"),
    ("training & inference compute", "concept", r"\binference\b|AI training|training (?:and|&) inference|training clusters?|compute"),
    ("AI chatbots / assistants", "concept", r"chatbots?|AI assistants?|virtual assistants?"),
    ("Copilot", "product", r"copilot"),
    ("Gemini", "product", r"gemini"),
    ("OpenAI / ChatGPT", "product", r"open ?AI|chat ?GPT|\bGPT[- ]?\d"),
    ("Llama / Meta AI", "product", r"llama|meta AI"),
    ("Apple Intelligence / Siri", "product", r"apple intelligence|siri"),
    ("AWS AI stack (Bedrock, Trainium, Nova...)", "product", r"bedrock|trainium|inferentia|sagemaker|\bnova\b|amazon q\b|alexa"),
    ("NVIDIA stack (Blackwell, Hopper, CUDA...)", "product", r"blackwell|hopper|\bH100|\bH200|\bCUDA|nvlink|\bGPUs?\b|\bRubin"),
    ("Tesla autonomy (FSD, Optimus, robotaxi...)", "product", r"\bFSD\b|full self[- ]driving|optimus|robotaxi|\bdojo\b|cybercab|autopilot"),
    ("xAI / Grok", "product", r"\bxAI\b|grok"),
    ("Anthropic / Claude", "product", r"anthropic|\bclaude\b"),
    ("DeepSeek", "product", r"deepseek"),
    ("Google AI Overviews / AI Mode", "product", r"AI overviews?|AI mode\b"),
]
```

- **Share definition:** per quarter, AI units matching the topic ÷ all AI units that quarter × 100, pooling all 7 firms and all unit types including Whisper and caption segments (`shares_by_quarter`, lines 199-202). Topics are not exclusive.
- Of the 10,382 AI units, 4,809 match no topic, 4,710 match one, 863 match two or more [ran: `f.py`].

Pre/post topic shares, extended build (pre n = 713 AI units, post n = 9,669) [ran: `d.py`]:

| Topic | Pre | Post | Total units |
|---|---|---|---:|
| Generative AI | 5 / 713 = 0.70% | 755 / 9,669 = 7.81% | 760 |
| AI agents | 5 / 713 = 0.70% | 643 / 9,669 = 6.65% | 648 |
| Machine learning | 42 / 713 = 5.89% | 115 / 9,669 = 1.19% | 157 |
| LLMs / foundation models | 35 / 713 = 4.91% | 394 / 9,669 = 4.07% | 429 |
| Training & inference compute | 59 / 713 = 8.27% | 803 / 9,669 = 8.30% | 862 |

Quarterly shares, % of that quarter's AI units, extended build [ran: `d.py`]:

| Quarter | Gen AI | Agents | Quarter | Gen AI | Agents |
|---|---:|---:|---|---:|---:|
| 2021 Q4 | 0.0 | 1.5 | 2024 Q2 | 14.5 | 1.9 |
| 2022 Q1 | 0.0 | 0.6 | 2024 Q3 | 6.5 | 4.7 |
| 2022 Q2 | 0.0 | 0.0 | 2024 Q4 | 6.6 | 6.0 |
| 2022 Q3 | 2.9 | 0.6 | 2025 Q1 | 2.4 | 7.8 |
| 2022 Q4 | 8.6 | 0.6 | 2025 Q2 | 4.1 | 10.1 |
| 2023 Q1 | 17.0 | 1.4 | 2025 Q3 | 3.7 | 9.6 |
| 2023 Q2 | 19.7 | 2.6 | 2025 Q4 | 0.8 | 11.1 |
| 2023 Q3 | 15.3 | 0.9 | 2026 Q1 | 1.0 | 16.0 |
| 2023 Q4 | 18.1 | 0.9 | 2026 Q2 | 1.1 | 12.7 |
| 2024 Q1 | 12.4 | 1.1 | | | |

- Generative AI peaks at 19.7% in 2023 Q2 (104 units); agents peak at 16.0% in 2026 Q1 (130 units). The agent share first exceeds the generative-AI share in 2025 Q1.
- The 5 pre-launch generative-AI units are all Nvidia, calendar 2022 Q3 [`topic_first_appearance.csv`: `2022Q3, nvidia:5`].
- Agent units by firm: microsoft 155, amazon 130, nvidia 127, alphabet 120, meta 107, apple 9, tesla 0 [ran: `d.py`; identical to `topic_first_appearance.csv`].
- Comparable-units-only robustness: generative AI 0.72% → 6.34%; agents 0.58% → 5.98%; machine learning 5.76% → 0.94% [ran: `d.py`].
- Fig 3 top topic per firm, 2024 – 2026 Q2: Microsoft Copilot 29.7%, Alphabet Gemini 22.2%, Meta Llama/Meta AI 21.3%, Amazon AWS AI stack 17.9%, Apple Apple Intelligence/Siri 48.3%, Nvidia NVIDIA stack 35.1%, Tesla autonomy 36.5%. Pre-launch: Nvidia NVIDIA stack 22.6%, Tesla autonomy 68.7%, Meta machine learning 14.6%, Microsoft OpenAI/ChatGPT 16.7%, Alphabet machine learning 4.3% [ran: `f.py`].
- Calendar 2022 Q4 is in none of Fig 3's three panels (`PERIODS`, `04_network.py:65-67`).

#### Old-vernacular analysis (`analysis_calls/10_old_vernacular.py`)

- **Question:** did pre-ChatGPT calls describe AI in words the filter does not catch?
- **Data:** the primary dataset is S&P 493 half 1 (Motley Fool). Mag 7 is secondary: the 106 sentence-comparable calls of the extended build, 6 firms, 23 pre / 83 post.
- **Definitions:** units come from `filter_earnings_calls.process_file`. "Unflagged" = not classified AI. Pre = calendar quarter ≤ 2022 Q3 [`10_old_vernacular.py:1-31, 127-178`].
- **`fig12_old_vernacular.png` plots the S&P 493 balanced panel, not the Mag 7** (`quarterly`, `fig12`, lines 433-524).

Legacy vocabulary, verbatim (`10_old_vernacular.py:65-111`), case-insensitive unless `(?-i:…)`:

```python
CLINICAL = (r"decline|impairment|function\w*|disorders?|dysfunction|deficits?|symptoms?|outcomes?|endpoints?|scales?|scores?|"
            r"assessments?|tests?|testing|health|behavio\w+|therapy|performance|abilit\w*|loss|status|benefits?|effects?|"
            r"domains?|measures?")
SPECIFIC = [
    ("predictive analytics", r"\bpredictive analytic(?:s|al)?\b"),
    ("predictive model(s/ing)", r"\bpredictive model(?:s|ing|ling|ers?)?\b"),
    ("predictive maintenance", r"\bpredictive maintenance\b"),
    ("advanced analytics", r"\badvanced analytic(?:s|al)?\b"),
    ("data science / data scientist", r"\bdata scien(?:ce|ces|tists?)\b"),
    ("cognitive (non-clinical) [narrowed]", rf"\bcognitive\b(?!\s+(?:{CLINICAL})\b)"),
    ("intelligent automation/assistant/agent/search/ops", r"\bintelligent\s+(?:process\s+)?(?:automation|assistants?|agents?|"
     r"document processing|search|operations)\b"),
    ("robotic process automation / RPA", r"\brobotic process automation\b|(?-i:\bRPA\b)"),
    ("speech/voice/image/facial/pattern recognition", r"\b(?:speech|voice|image|facial|face|pattern|handwriting|object)\s+recognition\b"),
    ("object detection", r"\bobject detection\b"),
    ("machine vision", r"\bmachine vision\b"),
    ("virtual/digital/voice assistant", r"\b(?:virtual|digital|voice)\s+assistants?\b"),
    ("conversational interface/commerce/platform", r"\bconversational\s+(?:interfaces?|commerce|platforms?|experiences?|"
     r"intelligence|capabilit\w+|banking|agents?|assistants?|bots?|UI)\b"),
    ("self-learning", r"\bself[- ]learning\b"),
    ("learning algorithm(s)", r"\blearning algorithms?\b"),
    ("natural language (not NLP) [added]", r"\bnatural language\b(?!\s+processing)"),
    ("ML (bare, upper case) [added]", r"(?-i:\bML\b)"),
    ("AIOps / MLOps [added]", r"\bAIOps\b|\bMLOps\b"),
    ("recommender system/engine [added]", r"\brecommender\w*"),
    ("anomaly detection [added]", r"\banomaly detection\b"),
    ("digital labor/worker [added]", r"\bdigital (?:labou?r|workers?|workforce)\b"),
    ("named pre-2022 AI brand: Einstein/Watson/Kensho [added]", r"(?-i:\bEinstein\b|(?<!Towers )\bWatson\b|\bKensho\b)"),
]
BROAD = [
    ("analytics", r"\banalytics\b"),
    ("algorithm(s)/algorithmic", r"\balgorithm\w*"),
    ("automation/automate(d)", r"\bautomat\w*"),
    ("big data", r"\bbig data\b"),
    ("digital transformation", r"\bdigital transformations?\b"),
    ("data-driven", r"\bdata[- ]driven\b"),
    ("personalize/personalization", r"\bpersonali[sz](?:e|ed|es|ing|ation|ations)\b"),
    ("bot(s)", r"\bbots?\b"),
    ("predictive (other uses) [added]", r"\bpredictive\b(?!\s+(?:analytic|model|maintenance))"),
    ("intelligent (other uses) [added]", r"\bintelligent\b(?!\s+(?:cloud|edge)\b)"),
]
# Diagnostics only: shown in term_trends.csv, never added to any share (these are what the refinements removed).
EXCLUDED = [
    ("cognitive (clinical: decline, impairment, ...)", rf"\bcognitive\s+(?:{CLINICAL})\b"),
    ("Intelligent Cloud / intelligent edge (segment names)", r"\bintelligent\s+(?:cloud|edge)\b"),
    ("robot/robotic(s) (filter's borderline bucket)", r"\brobot\w*"),
]
```

The script's own comment (lines 63-64) says the `[added]` and `[narrowed]` refinements were made after reading pre-ChatGPT hits, "so they lean toward finding old-vernacular AI talk".

**Mag 7 strict vs broad** (`out_vernacular/strict_vs_broad.csv`, sample `mag7_all`: 6 firms, 23 pre / 83 post calls; mean of per-call shares; firm-bootstrap 95% CI) [file, printed by scratch `a.py`]:

| Definition | Pre % [CI] | Post % [CI] | Diff pp [CI] | Ratio [CI] |
|---|---|---|---|---|
| core_only (weak-only dropped) | 4.00 [1.65, 7.33] | 15.32 [9.83, 19.78] | 11.32 [6.94, 14.83] | 3.83 [2.37, 7.91] |
| strict (filter's AI units) | 6.05 [2.29, 11.86] | 20.79 [14.21, 26.76] | 14.74 [10.45, 17.78] | 3.44 [2.20, 7.10] |
| strict + SPECIFIC | 6.14 [2.34, 12.07] | 20.88 [14.27, 26.90] | 14.73 [10.44, 17.76] | 3.40 [2.17, 7.00] |
| strict + SPECIFIC + BROAD | 6.95 [3.02, 12.61] | 21.24 [14.51, 27.10] | 14.29 [10.39, 16.99] | 3.06 [2.11, 5.19] |

- Pooled counts for `strict`: pre 695 / 11,455 units; post 8,587 / 41,672 units.
- Two other Mag 7 samples are in the file:
  - `mag7_to_2024Q4` (23 pre / 47 post): strict 6.05 → 19.23.
  - `mag7_approved_only_balanced` (3 firms, 11 pre / 45 post, extras excluded): strict 3.97 [2.83, 5.03] → 22.26 [20.86, 23.24], ratio 5.61; strict + SPECIFIC + BROAD 5.33 → 22.89.
- `strict_vs_broad_by_section.csv` is S&P 493 only.

**Mag 7 legacy-term frequencies** (`out_vernacular/term_trends.csv`, sample `mag7_all`; rate = unflagged units containing the term per 1,000 unflagged units; denominators 10,760 pre and 33,085 post) [file, printed by `a.py`]:

| Term | Units pre / post (any) | Unflagged pre / post | Rate per 1,000 pre → post | Ratio [CI] |
|---|---|---|---|---|
| Any SPECIFIC term | 41 / 103 | 11 / 38 | 1.02 → 1.15 | 1.12 [0.85, 3.03] |
| Any BROAD term | 126 / 369 | 91 / 151 | 8.46 → 4.56 | 0.54 [0.36, 1.02] |
| recommender system/engine | 18 / 36 | 5 / 14 | 0.46 → 0.42 | 0.91 |
| natural language (not NLP) | 6 / 20 | 2 / 6 | 0.19 → 0.18 | 0.98 |
| ML (bare) | 8 / 7 | 2 / 2 | 0.19 → 0.06 | 0.33 |
| conversational … | 2 / 10 | 1 / 5 | 0.09 → 0.15 | 1.63 |
| cognitive (non-clinical) | 2 / 5 | 1 / 2 | 0.09 → 0.06 | 0.65 |
| data science | 1 / 10 | 0 / 3 | 0.00 → 0.09 | – |
| speech/image/… recognition | 0 / 5 | 0 / 3 | 0.00 → 0.09 | – |
| automation/automate(d) | 56 / 138 | 41 / 58 | 3.81 → 1.75 | 0.46 [0.21, 0.98] |
| personalize/personalization | 20 / 92 | 19 / 36 | 1.77 → 1.09 | 0.62 [0.26, 1.09] |
| analytics | 25 / 56 | 16 / 31 | 1.49 → 0.94 | 0.63 |
| digital transformation | 9 / 2 | 9 / 2 | 0.84 → 0.06 | 0.07 |
| bot(s) | 5 / 8 | 4 / 8 | 0.37 → 0.24 | 0.65 |
| intelligent (other uses) | 7 / 44 | 4 / 16 | 0.37 → 0.48 | 1.30 |
| big data | 2 / 1 | 2 / 1 | 0.19 → 0.03 | 0.16 |

- Every other SPECIFIC term has 0–2 Mag 7 units in total. Predictive analytics, object detection, machine vision, self-learning, learning algorithm, anomaly detection and Einstein/Watson/Kensho have zero.
- Every individual SPECIFIC term is labelled "too rare" by the script's rule (≥ 10 unflagged pre and ≥ 10 post, `10_old_vernacular.py:362-376`).
- The script's "SUBSTITUTION" label (unflagged use falls and AI co-mention rises) is assigned in the Mag 7 to: any BROAD term, automation, personalization, and the discovered words applications, data, engine, enterprise, helping, powered, digital, platform, security, solutions and strategy.
- `out_vernacular/SUMMARY.md` states: "Keyword evidence says older vocabulary adds little and does not explain the jump"; "Mag 7 … strict 6.05% → 20.79%, ratio 3.4; strict + broad 6.95% → 21.24%, ratio 3.1. Twelve of the 23 'before' calls are from sources not yet approved"; "With approved sources only (3 firms), the strict share goes from 3.97% to 22.26%."
- Human check: `coder_sheet_old_vernacular.csv` has 400 rows. Mag 7 rows: pre SPECIFIC 11, pre BROAD 25, pre NO_TERM 10, post SPECIFIC 10, post BROAD 10. **`coder_id` and `q_is_about_ai` are empty in all 400 rows** [ran: `a.py`].

---

### 10.5 Tone

Left out of this brief by request (the S&P 493 has no tone analysis). Pointers in §11.

---

### 10.6 Earlier precision checks on the Mag 7 filter

| Check | What was sampled | Who or what coded it | Result |
|---|---|---|---|
| Legacy precision spot-check, `FILTER_METHOD.md` "Validation" §3 | 40 random AI sentences, seed 20260930, from the 105-call corpus (the sample is stored in `_validation.json`, `precision_sample`, n = 40) | "read by hand" per the doc; the reader is not named and no per-row judgments are stored | 33 of 40 (82.5%) clearly about AI, 4 arguable, 3 (7.5%) not about AI. Core-term matches 28 / 28. Weak-only 12: 5 clear, 4 arguable, 3 not AI |
| Legacy recall spot-check, same doc §2 | 8 transcripts; raw counts of 12 core terms in the source vs inside AI output | Code (`validate()`, `filter_earnings_calls.py:1036-1095`) | All hits recovered except 2 in a Motley Fool ad headline; one bug found and fixed (x.ai / Character.ai) |
| Gate 4 manual review sample, `earnings_calls_canonical/manual_review_sample.csv` | 150 AI rows of the 116-call build, seed 20261006; 28 strata (company × section × core/uncertain, 5 each) plus 10 caption-segment rows; realised core 79 / uncertain 71 | **Nobody.** All 8 judgment columns are empty in all 150 rows | No result [ran: `k.py`; `gate4_validation.json` → `B5_manual_review_sample.judgment_columns_blank: true`] |
| Gate 4 mechanical validation, `gate4_validation.json`, `GATE4_VALIDATION_REPORT.md` | All 116 calls | Code only ("validation_type: mechanical checks run by code; NOT human validation") | 0 verbatim failures in 9,884 AI rows; 1 failure in 54,350 units (a non-AI Meta 2022 Q3 unit); 0 duplicate IDs; 176 AI speaker corrections |
| Filter-vs-teammate-filter overlap, `gate4_validation.json` → `B3_filter_comparison` | The 105 calls present in both | Code; agreement between two unvalidated filters | 93.4% of canonical core-term units (6,665 / 7,133) overlap a teammate passage; 96.7% of teammate passages (3,226 / 3,335) contain a canonical unit; weak-only units 26.6% (674 / 2,536) |
| Old-vernacular coder sheet, `out_vernacular/coder_sheet_old_vernacular.csv` | 400 units, 66 from the Mag 7; samples unflagged units only | Nobody; blank | No result |

- The stored `_validation.json` is stale against `FILTER_METHOD.md`: it records 45,293 units checked, 8 verbatim failures (all Tesla), Amazon coverage 8 files, uncertain 2,419, 4 false-positive "ai" tokens. The doc says 48,555 checked, 0 failures, 2,536 uncertain, 0 false positives [ran: `f.py`].
- `GATE4_VALIDATION_REPORT.md` says the legacy results "must not be quoted as describing this corpus".
- `EARNINGS_CALL_SCOPE.md` §8 says "The sentence filter has not been fully validated … it must not be described as validated".
- No precision sample covers the 17 extras. No sample of non-flagged units for recall exists for the Mag 7 apart from the blank vernacular sheet.

---

### 10.7 Figures

**`figures_calls/`: base 116-call build, 7 files dated 2026-10-08.** In this folder Fig 1 uses only 3 firms, and Nvidia, Apple, Tesla and Amazon have no pre-launch calls.

**`figures_calls_extended/`: 133-call build, 14 files.** The descriptions below apply to both folders for fig1–fig5.

| File | Script (function) | What it plots |
|---|---|---|
| `fig1_headline_ai_talk.png` | `01_timeseries.py` (`fig_headline`) | Per-call AI share (% of units) for firms with comparable calls before and after ChatGPT, plus the cross-firm quarterly mean; annotated pre and post means (6% / 21% in extended) |
| `fig1b_ai_talk_by_company.png` | `01_timeseries.py` (`fig_by_company`) | Small multiples, one panel per firm, AI share by quarter; hollow markers for non-sentence units; "now ~X%" is the mean of the last 5 quarters |
| `fig2_ai_share_heatmap.png` | `01_timeseries.py` (`fig_heatmap`) | Firm × calendar-quarter heatmap of AI share; `*` marks non-comparable units, "n/a" a missing call |
| `fig3_company_topic_map.png` | `04_network.py` (`fig_company_topic_map`) | Firm-to-topic links in three periods (pre-launch, 2023, 2024 – 2026 Q2); a link needs ≥ 3 units and ≥ 4% of the firm's AI units |
| `fig4a_topic_storyline.png` | `04_network.py` (`fig_storyline`) | Quarterly share of AI units mentioning machine learning, generative AI, LLMs/foundation models, AI agents, training & inference compute |
| `fig4b_topic_heatmap.png` | `04_network.py` (`fig_topic_heatmap`) | Topic × quarter heatmap of topic share for all 19 topics |
| `fig12_old_vernacular.png` (extended only) | `10_old_vernacular.py` (`fig12`) | **S&P 493 half-1 balanced panel, not Mag 7:** strict AI share vs BROAD and SPECIFIC older-vocabulary rates by quarter |

- fig7–fig11 are dated 2026-10-28; fig12 2026-11-04; fig1–fig6 2026-10-08 [ran: `ls -la`].
- `obsidian_vault/` (31 files: 7 company notes, 19 topic notes, 3 period notes, a start page, `graph.json`) is written by `06_obsidian_vault.py` from the same topic data as fig3. Its numbers are from the extended build: the Nvidia note shows 358 pre-launch AI sentences.

---

### 10.8 Data dictionary

All dtypes are as pandas reads them (`str` = text) [ran: `b.py`]. The extended files have the same columns as the base files. Field meanings are in `earnings_calls_canonical/data_dictionary.md`.

#### `earnings_call_sentences.csv`: one row per AI unit (the measurement unit)

Rows: 9,884 (base), 10,382 (extended). 37 columns.

- str: `sentence_id`, `call_id`, `company`, `ticker`, `period_label`, `fiscal_or_calendar_label`, `call_date`, `call_date_source`, `source_file`, `source_url`, `source_type`, `parser_format`, `unit_type`, `section`, `section_method`, `speaker`, `speaker_role`, `speaker_status`, `speaker_status_reason`, `speaker_correction_rule`, `text_verbatim`, `trigger_terms`, `core_terms`, `weak_terms`, `call_parse_flags`, `in_committed_filter_output`, `extraction_version`
- int64: `calendar_year`, `calendar_quarter`, `turn_order_in_call`, `sentence_order_in_call`, `sentence_order_in_section`, `word_count`, `is_uncertain`, `is_safe_harbor`, `is_context_dependent`, `is_long`

Only AI units are stored as rows; non-AI units exist only as counts.

#### `earnings_call_call_units.csv`: one row per call (denominators and counts)

Rows: 116 (base), 133 (extended). 38 columns.

- str: `call_id`, `company`, `ticker`, `period_label`, `fiscal_or_calendar_label`, `call_date`, `call_date_source`, `source_file`, `source_sha256`, `source_url`, `source_type`, `acquisition_status`, `parser_format`, `unit_type`, `section_method`, `call_parse_flags`, `committed_filter_output`, `committed_drift`, `extraction_version`
- int64: `calendar_year`, `calendar_quarter`, `units_comparable_to_sentences`, `total_units`, `total_units_prepared`, `total_units_qa`, `ai_units`, `ai_units_prepared`, `ai_units_qa`, `ai_uncertain`, `ai_context_dependent`, `ai_safe_harbor`, `ai_long`, `borderline_automation`, `borderline_infrastructure`, `units_speaker_corrected`, `units_text_changed_by_correction`, `ai_units_speaker_unresolved`, `ai_units_speaker_unverified`

#### `earnings_call_labeling_passages.csv`: one context passage per AI unit (annotation input only)

Rows: 9,884 (base), 10,382 (extended). 34 columns.

- str: `passage_id`, `anchor_sentence_id`, `context_rule_version`, `context_sentence_ids`, `context_unit_kinds`, `text`, `context_before_text`, `anchor_text`, `context_after_text`, `context_speaker_continuity`, `call_id`, `company`, `ticker`, `period_label`, `call_date`, `source_file`, `source_type`, `unit_type`, `section`, `anchor_speaker`, `anchor_speaker_role`, `anchor_speaker_status`, `trigger_terms`, `passage_role`, `extraction_version`
- int64: `n_units`, `context_word_count`, `calendar_year`, `calendar_quarter`, `anchor_sentence_order_in_call`, `is_uncertain`, `is_safe_harbor`, `is_context_dependent`, `is_long`

#### `earnings_call_borderline_review.csv`: automation/robotics or infrastructure units with no AI term

Rows: 2,413 (base: 456 + 1,957), 2,722 (extended: 488 + 2,234). 21 columns.

- str: `borderline_id`, `unit_id`, `call_id`, `company`, `ticker`, `period_label`, `source_file`, `source_type`, `unit_type`, `section`, `speaker`, `speaker_role`, `speaker_status`, `borderline_type`, `matched_terms`, `text_verbatim`, `review_route`, `extraction_version`
- int64: `calendar_year`, `calendar_quarter`, `sentence_order_in_call`

#### Other files in `earnings_calls_canonical/` (base only)

| File | Rows × cols | Note |
|---|---|---|
| `manual_review_sample.csv` | 150 × 34 | The 8 judgment columns read as float64 because they are all empty |
| `speaker_attribution_audit.csv` | 4,103 × 18 | One row per changed or unresolved speaker assignment |
| `filter_comparison.csv` | 133 × 14 | Canonical vs teammate filter, per company-period |

#### `analysis_calls/out_extended/*.csv`

| File | Rows | Columns (dtype) |
|---|---:|---|
| `ai_share_pre_post.csv` | 7 | company (str); pre_calls, post_calls (int64); pre_mean_pct, post_mean_pct (float64) |
| `topic_first_appearance.csv` | 19 | topic, kind, first_quarter_with_3plus_mentions, companies_that_quarter (str); total_mentions, alphabet, amazon, apple, meta, microsoft, nvidia, tesla (int64) |
| `ec_sentence_tone.csv` | 10,382 | sentence_id (str); p_positive, p_negative, p_neutral (float64) |
| `ec_nonai_baseline_tone.csv` | 5,000 | company, period, section, source_type, text (str); year, quarter (int64); p_positive, p_negative, p_neutral (float64) |
| `tenk_item1a_ai_tone.csv` | 682 | ticker, filing_date, text (str); p_positive, p_negative, p_neutral (float64) |
| `tenk_item1a_nonai_baseline_tone.csv` | 2,500 | same columns as above |
| `tone_summary.csv` | 9 | source, period (str); n (int64); mean_tone, share_negative_gt_0.5, share_positive_gt_0.5 (float64) |
| `ec_passage_labels.csv` | 10,382 | anchor_sentence_id (str); p_ai_opportunity, p_ai_risk (float64); ai_opportunity, ai_risk (int64) |
| `tenk_item1a_ai_labels.csv` | 682 | ticker, filing_date, text (str); p_ai_opportunity, p_ai_risk (float64); ai_opportunity, ai_risk (int64) |
| `agent_launches_vs_change.csv` | 13 | q (float64); launches_before_these_calls (int64); change_in_agent_share_pts (float64) |
| `agent_word_correlations.csv` | 511 | word (str); r_levels, r_changes, first_q_share, last_q_share (float64); total_docs (int64); passes_perm_95 (bool) |
| `agent_cooccurring_words.csv` | 25 | word (str); log_odds (float64); in_agent_sentences, in_other_ai_sentences (int64) |
| `model_first_mention_vs_release.csv` | 23 | family, release, release_date, release_quarter_calls, first_quarter_3plus_mentions (str); verified (bool); lag_quarters (float64); total_mentions (int64) |

- Also in `out_extended/`: `ft_metrics.json`.
- `analysis_calls/out/` (base build) holds the same first nine files with 9,884-row tone and label files, and none of the agent or release files.

#### Related files

| File | Rows × cols | What it is |
|---|---|---|
| `earnings_calls/coverage_manifest.csv` | 133 × 19 | One row per expected call |
| `earnings_calls/call_summary.csv` | 105 × 11 | Teammate filter's per-call summary |
| `earnings_calls/ai_passages.csv` | 3,335 × 11 | Teammate filter's passages |
| `sp493/analysis_full/mag7_word_share.csv` | 133 × 15 | See §10.9 |

---

### 10.9 Mag 7 pipeline vs the S&P 493 measure (`sp493/analysis_full/run_measure.py`)

#### Same filter module and dictionary

- `run_measure.py:39` does `import filter_earnings_calls as fec`. It is the same root-level module.
- Every unit is classified by `fec.classify(sent, machine=machine, company=folder)` (line 213) and split by `fec.split_sentences` (line 212). The term lists are the same `CORE_TERMS` / `WEAK_TERMS`.
- The run stops if the filter file's SHA-256 differs from the one in `sp493/ENVIRONMENT.txt` (`check_filter_hash`, lines 62-67). The recorded hash is `3a9b355c5877…`, the same file the Mag 7 extended build used.

#### Differences in how units are produced

1. **Parsers.** `run_measure.py` uses the filter's own parser only when `detect_format` returns `fool`, `factset` or `captions` (`FEC_LAYOUTS`, lines 46, 193-199). Every other layout goes through its own `generic_turns()` reader (lines 123-166). That reader drops page furniture and label-like lines, labels every turn `Speaker not labeled`, and splits Q&A at a header or at `QA_MARKERS` "fool" and "nvidia" phrases. The Mag 7 canonical build uses the filter's `meta`, `msft` and `alphabet` parsers plus the canonical speaker corrections.
2. **Per-company weak-term switch.** `WEAK_OFF` keys are `tesla` and `apple`. `run_measure.py` passes the transcript's folder name as `company` (line 285). In the S&P 493 the folders are lower-case tickers (e.g. `dlr`, `yum`), so bare "model" is never switched off there.
3. **Pre/post definition.** `run_measure.py` uses `call_date >= "2022-11-30"` when a date exists, else calendar quarter ≥ 2022 Q4 (`post_chatgpt`, lines 248-252). The Mag 7 scripts use reported calendar quarter only (`common.FIRST_POST_QUARTER`).
4. **Extra measure.** `run_measure.py` computes a word-based share: words inside `CORE_TERMS` matches ÷ all words (`ai_word_count`, lines 169-179). The Mag 7 canonical pipeline has no word-based measure.
5. **Outputs and comparability.** `run_measure.py` writes `call_measures.csv` with `ai`, `ai_core`, `ai_weak_only` and per-section counts. It has no `unit_type` or `units_comparable_to_sentences` field.
6. **nltk version.** `sp493/ENVIRONMENT.txt` records nltk 3.10.2. Both Mag 7 `build_validation.json` files record nltk 3.10.0.

#### `sp493/analysis_full/mag7_word_share.csv`

- **Produced by** `sp493/analysis_full/summarize.py`, function `mag7()` (lines 94-120), not by `run_measure.py`.
- **How:** it loops over the rows of `earnings_calls_canonical_extended/earnings_call_call_units.csv`, finds each raw file in `earnings_calls/` or `earnings_calls_pre2022_extra/`, and runs `fec.process_file(p, company)`. That is the Mag 7 parsers, without the canonical speaker corrections. It then counts words and AI words with `run_measure.WORD` and `run_measure.ai_word_count`.
- **Contents:** 133 rows; columns `call_id, company, calendar_year, calendar_quarter, unit_type, units_comparable_to_sentences, units, ai_units, ai_core_units, words, ai_words, ai_share, ai_core_share, ai_word_share, source`. `source` is "approved" (116) or "pre2022_extra (unapproved source)" (17).
- **Totals:** 61,973 units; 10,384 AI units; 7,595 core; 1,137,593 words; 12,062 AI words [ran: `h.py`].
- **Means over the 106 comparable calls** (23 pre / 83 post): sentence share 6.05% → 20.79%; core share 4.00% → 15.32%; word share 0.380% → 1.359%. Over all 133 calls the word share is 0.317% → 1.261% [ran: `h.py`].
- **Its unit totals differ from the canonical extended CSV** (61,973 vs 61,961 units; 10,384 vs 10,382 AI units). The difference is in 10 Microsoft and Alphabet calls, 1–2 units each (e.g. `microsoft_FY25_Q1` 526 vs 524) [ran: `h.py`].
- I reproduced the same pattern by running the unchanged filter on the 116 raw files under nltk 3.10.2: 54,362 units / 9,886 AI, against the committed 54,350 / 9,884 built under nltk 3.10.0. A differing unit is "…OpenAI's newest model family "o1."" [ran: `i.py`].
- UNVERIFIED: that the nltk version is the cause. I could not run nltk 3.10.0 here. `gate4_validation.json` records that the uncorrected filter gave 54,350 units under the committed environment.

#### Could the Mag 7 transcripts be fed through `run_measure.py` as-is?

Interface facts only:

- `main()` reads its file list from `sp493/coverage/full_transcript_coverage.csv` (rows with `eligibility_status == "eligible"` and `coverage_status` in `new_complete` / `existing_complete`), taking the path from `canonical_file` or `encoding_repaired_file`.
- That ledger has 10,846 rows and **0 rows for GOOGL, GOOG, AMZN, AAPL, META, MSFT, NVDA or TSLA**. `call_measures.csv` (10,488 rows on Nov 10; 10,509 now) has none either [ran: `h.py`]. As written, `main()` does not process any Mag 7 file.
- `main()` requires these ledger columns per row: `ticker`, `security`, `calendar_year`, `calendar_quarter`, `fiscal_period_label`, `call_date`, `transcript_quality`, `source_publisher`, `source_url`, `canonical_file`, `encoding_repaired_file`, `eligibility_status`, `coverage_status`.
- The per-file function `measure(path, folder)` (lines 182-236) accepts a path and a folder name. Its file-format requirements match the Mag 7 files: UTF-8 (or cp1252) text with a metadata block above a line that is exactly `---` (`fec.split_metadata` raises `ValueError` otherwise). All 133 Mag 7 files have that structure, since `process_file` parses them.
- Routing by folder name inside `measure()`:
  - `meta`, `microsoft`, `alphabet` → `detect_format` returns `meta` / `msft` / `alphabet`, which are not in `FEC_LAYOUTS`, so these files go through `generic_turns()`, not the Mag 7 parsers.
  - `nvidia`, `tesla`, `apple`, `amazon` → content-based detection (`factset` / `fool` / `captions`), so these go through the filter's parsers.
  - `WEAK_OFF` applies when the folder is `tesla` or `apple`.
- `measure()` returns counts and a `parser` name but no `unit_type` or comparability flag. Caption-segment and Whisper calls are not distinguished in its output.

---

### 10.10 Conflicts between docs and what the code and outputs show

| # | Conflict | Doc value | What the code / data gives |
|---|---|---|---|
| C1 | `METHODS_FACTS.md` table "topic_first_appearance.csv (recomputed, identical rows)", lines 769-789: per-firm and first-quarter columns | e.g. AI agents: GOOGL 115, AMZN 69, AAPL 0, META 106, MSFT 216, NVDA 75, TSLA 67, first quarter "microsoft 3". Copilot: MSFT 535 only. Machine learning: 49 / 11 / 4 / 46 / 9 / 34 / 4 | The committed `out_extended/topic_first_appearance.csv` gives AI agents 120 / 130 / 9 / 107 / 155 / 127 / 0 ("nvidia:2; microsoft:1"); Copilot alphabet 1, microsoft 512, nvidia 22; machine learning 8 / 26 / 13 / 19 / 2 / 52 / 37. A fresh run of `first_appearance()` equals the committed CSV exactly [ran: `f.py`], and Tesla's raw transcripts contain 0 lines matching the agent pattern [ran: `grep`]. Row totals (648, 535, 157) agree in both. **The code produces the CSV values.** The pooled topic percentages elsewhere in `METHODS_FACTS.md` reproduce |
| C2 | `METHODS_FACTS.md` line citations for analysis scripts | e.g. `01_timeseries.py:94` for the share formula; `05_tone_figures.py:203-204` for tone; `02b_baseline_tone.py:96` for the seed | Actual lines are `01_timeseries.py:38`, `05_tone_figures.py:58-59`, `02b_baseline_tone.py:23`. These files are unchanged since commit `c80f6a64` [ran: `git diff --stat`]. Citations to `filter_earnings_calls.py`, `earnings_call_scope.py`, `04_network.py:35-55` and `02_finbert_tone.py:20` are correct |
| C3 | Approval status of the 17 extras | `EARNINGS_CALL_SCOPE.md` §10: "Approved 2026-10-10 (Advik)" | `earnings_calls_pre2022_extra/README.md`: "have not been approved"; `10_old_vernacular.py:10`: "NOT approved by Advik"; `summarize.py:115`: "unapproved source"; `out_vernacular/SUMMARY.md`: "sources not yet approved" |
| C4 | `EARNINGS_CALL_SCOPE.md` §10 wording "17 pre-2023 calls from non-company sources" | implies third-party text | By file header: 11 Motley Fool, 4 Whisper of Amazon's own IR audio, 1 official Alphabet PDF via Internet Archive, 1 YouTube captions of Tesla's own upload |
| C5 | `earnings_calls/INDEX.md` | Title "Q4 2022 → Q2 2026"; "15/15" files for every firm | The folder holds 116 files (Alphabet 18, Meta 19, Microsoft 19) starting Q4 2021 for Meta |
| C6 | `FILTER_METHOD.md` §1 corpus table | Apple "15 … YouTube auto-captions"; Tesla "9 Motley Fool; 6 YouTube"; unpunctuated list includes Apple FY23 Q1 | Current base files: Apple 13 captions + 2 Motley Fool (FY23 Q1, FY24 Q4); Tesla 8 Fool + 7 captions [ran: `c.py`; file headers]. `build_validation.json` reports drift for exactly `apple_FY23_Q1` and `apple_FY24_Q4` |
| C7 | `FILTER_METHOD.md` Validation vs `_validation.json` | Doc: 48,555 units checked, 0 verbatim failures, 2,536 uncertain, 574 context-dependent, 0 false-positive "ai" tokens | JSON on disk: 45,293 checked, 8 failures, 2,419 uncertain, 531 context-dependent, 4 false positives, Amazon 8 files [ran: `f.py`]. `_stats.json` agrees with the doc (48,555 / 9,669 / 2,536). The current filter on the current 105 raw files gives 49,005 units, 9,669 AI [`gate4_validation.json` → `B4_legacy`] |
| C8 | `FILTER_METHOD.md` §3 abbreviation list | Omits `dept`, `fig`, `est`, `cf`, `al` | The code list includes them (`filter_earnings_calls.py:68-73`) |
| C9 | `earnings_calls_canonical/README.md` and Gate 4 report describe "the" dataset as 116 calls / 9,884 AI rows / 54,350 units | 116-call numbers | The headline results (6% → 21%, 2,788, 10,382) come from the 133-call extended build. No Gate 4 run, review sample or filter comparison exists for the extended build |
| C10 | `EARNINGS_CALL_SCOPE.md` §9 | "all 15 Amazon calls" Whisper; "7 Tesla calls" captions; "17 of the 28 … calls are not in the corpus"; §3 "The Nvidia rule needs approval" | Extended build: 19 Amazon Whisper calls, 8 Tesla caption calls, all 133 present. §10 of the same file records approval of the Nvidia rule |
| C11 | `earnings_calls/ACQUISITION_LOG.md` | "Corrupted: 0" | `ACQUISITION_LOG_GATE4_ERRATUM.md`: inline speaker labels are misplaced in `meta_2022_Q2.md` and `meta_2022_Q3.md`. The text is complete; 69 AI rows are quarantined as `unverified_raw_label_misplacement` |
| C12 | `analysis_calls/common.py:20-21` comment | `RE_AI` "mirror[s] the 'core' idea of the canonical filter" | `RE_AI` is a much shorter list (no named products beyond Copilot, Gemini, OpenAI/ChatGPT/GPT, Apple Intelligence; no weak terms). It defines "AI" for 10-K sentences and for excluding AI from the tone baselines |
| C13 | Stale docstrings | `04_network.py:11`: "17 early calls are missing"; `obsidian_vault/00 Start here.md`: "17 of 133 calls are missing" and a reference to `figures_calls/fig3_ai_knowledge_graph.png` | The vault's numbers are from the 133-call build, and the figure file is named `fig3_company_topic_map.png` |
| C14 | Pre/post boundary is not the same across analyses | AI share and topics: post = calendar quarter ≥ 2022 Q4 (`common.py:14`) | Tone figure: `year >= 2023`; tone summary: `year <= 2022` vs `>= 2023` (`05_tone_figures.py:65-67, 124`), so calendar 2022 Q4 calls sit in the early tone bucket. sp493 `run_measure.py`: call date ≥ 2022-11-30 |
| C15 | Unit totals differ by environment | Canonical extended: 61,961 units / 10,382 AI. Comparable subset: 695 / 11,452 pre and 8,585 / 41,663 post | `mag7_word_share.csv`: 61,973 / 10,384. `strict_vs_broad.csv`: 695 / 11,455 pre and 8,587 / 41,672 post. Both come from the uncorrected filter under a later nltk (§10.9). The mean per-call shares (6.05, 20.79) are identical to two decimals |
| C16 | Topic and agent figures pool non-comparable units | `EARNINGS_CALL_SCOPE.md` §4: caption-segment and Whisper counts "must be reported separately or excluded, never pooled silently" | `04_network.py:199-202` and scripts 07–09 use all AI units including Whisper and caption segments. Only Fig 3's caption mentions it |
| C17 | `MEETING_SUMMARY.md` bootstrap CIs | "95% bootstrap CI 11.4 to 17.8"; without Nvidia "12.4 to 16.7" | No script in the repo computes them (per `METHODS_FACTS.md` D1; I found none in `analysis_calls/`). The only committed interval for the same difference is the firm bootstrap in `strict_vs_broad.csv`: 14.74 pp [10.45, 17.78] |
| C18 | `MEETING_SUMMARY.md` "Latest quarters: Nvidia ~34% …" | reads as the latest quarter | The code computes the mean over calls with `q >= max(q) − 1`, i.e. the last 5 quarters, all unit types (`01_timeseries.py:112`) |
| C19 | `tests/test_pipeline.py` | Listed as relevant to the Mag 7 study | It imports only the archived SEC-filing pipeline (`archive/sec_pipeline/`). It contains no test of `filter_earnings_calls.py` or the canonical build [file, lines 1-17] |

#### Not verified

- The bootstrap CIs quoted in `MEETING_SUMMARY.md` (no code).
- Which raw-call set produced `model_first_mention_vs_release.csv` (the `CALLS_DIR` value at run time is not recorded).
- The 10-K sample facts in `METHODS_FACTS.md` III.7 (72 filings, filing-year coverage). I confirmed only the row counts 682 and 604 and the tone means.
- Who read the 40-sentence legacy precision sample (the doc says only "read by hand").
- The FinBERT model revision and device behind the committed tone outputs (not pinned or logged).
- The cause of the 12-unit difference between nltk environments.

---

## 11. What is left out of this brief, and where it lives

By request this brief covers the study only as far as the S&P 493 has reached. The following exist in the repo and are not described here.

| Left out | Why | Where it is |
|---|---|---|
| **Mag 7 tone analysis** (off-the-shelf FinBERT `ProsusAI/finbert` on AI units; AI-vs-other tone gap by venue: prepared remarks, Q&A, 10-K Item 1A) | No tone analysis has been run on the S&P 493 | `analysis_calls/02_finbert_tone.py`, `02b_baseline_tone.py`, `05_tone_figures.py`; `analysis_calls/out_extended/ec_sentence_tone.csv`, `tone_summary.csv`; `figures_calls_extended/fig5_tone_calls_vs_10k.png` |
| **Mag 7 opportunity / risk classifier** (FinBERT fine-tuned on LLM-labelled SEC passages; exploratory) | No counterpart for the S&P 493 | `analysis_calls/03_finetune_predict.py`; `out_extended/ft_metrics.json`, `ec_passage_labels.csv`; `fig6_exploratory_opportunity_vs_risk.png` |
| **Mag 7 agent talk vs agent launches; model mentions vs release dates** (permutation tests; no word passes the 95% threshold) | No counterpart for the S&P 493 | `analysis_calls/07_agents_vs_releases.py`, `08_agent_launches_and_words.py`, `09_release_alignment.py`; `fig7`–`fig11` |
| **Mag 7 Obsidian vault** | Presentation aid | `obsidian_vault/` (`analysis_calls/06_obsidian_vault.py`) |
| **The legacy SEC-filing study** (10-K Item 1A panel of 282 firm-years for 25 firms, 8-K vs 10-K tone, permutation tests, `risk_type` codebook, 8,990-passage set, LLM annotation) | Superseded first phase; not wired to either earnings-call sample (no `sp493/` script imports it). No 10-K text exists for 474 of the 493 firms | `archive/sec_pipeline/`, `archive/scripts/`, `export/`, `derived/` (local only), `blind_annotation/`, `ANNOTATION_CODEBOOK.md`, `label_schema.py`; summary in `archive/sec_pipeline/RESULTS_PACKET.md` |
| **S&P 493 meeting vault and `meeting_figures.py`** | Not on `main` | branch `sp493-full-coverage` (`sp493/obsidian_meeting/`, `sp493/analysis_full/meeting_figures.py`) |

The first version of this brief (2026-11-10) documented the tone, release-alignment and legacy SEC material in full; that text is recoverable from the earlier file if it is wanted.

---

## 12. External data available

**There is no financial outcome data for the S&P 493 firms or for the Mag 7 as an earnings-call sample anywhere in the repo.** No revenue growth, margins, capex, employment, returns, prices or market capitalisation. The only firm-level financial numbers are annual revenue and total assets for the 25 firms of the legacy SEC study (which include the seven Mag 7 firms and 18 S&P 493 firms). Nothing changed on this point between Nov 10 and current `main`.

How this was checked: the header of all 129 CSV files outside `.venv`/`.git` was scanned for financial column names (there are no Excel, Parquet, Stata or pickle files), and code and docs were grepped for Compustat, CRSP, WRDS, yfinance, gvkey, permno, XBRL, companyfacts and market cap [ran: snippet, grep]. No code references Compustat, CRSP, WRDS, yfinance, gvkey or permno.

| Item | What it is | Coverage | Covers the 493? |
|---|---|---|---|
| `cache/company_facts/*.json` (50 files, git-ignored) | 25 SEC XBRL "companyfacts" files (440–936 us-gaap/dei concepts per firm, e.g. Revenues, Assets, NetIncomeLoss, OperatingIncomeLoss) + 25 submissions files | 25 legacy firms; period-ends from 1998–2012 (varies) to mid-2026 | Only the 18 legacy firms in the universe |
| `export/risk_factor_composition_panel.csv` columns `revenue_usd`, `revenue_tag`, `assets_usd`, `sic`, `sic_description` | Annual revenue and total assets from the companyfacts cache [archive/scripts/risk_factor_composition.py:518-604] | 162 of 282 rows filled; 25 firms; FY2014–2026 | 116 rows for the 18 overlapping firms |
| `archive/sec_pipeline/schemas/financial_panel_template.csv` | Header-only template (revenue, net_income, operating_margin, employees, layoffs, restructuring_charges, rd_intensity, capital_intensity, …) | 0 data rows | No |
| `archive/sec_pipeline/merge_financial_panel.py`, `run_panel_experiments.py` | Merge and fixed-effect/placebo regression harness | Never run on real data (inputs do not exist) | No |
| `sp493/universe.csv` | ticker, security, CIK, GICS sector, GICS sub-industry, date added to index, fiscal year end | 493 firms | Yes, but no financial columns |
| `sp493/full_coverage/first_public_evidence.csv` | first public/listing date and evidence | 493 firms (474 "before 2021") | Yes, but not financial data |
| `cache/sp493_sources/sec/*.json` | EDGAR submissions records (filing index, SIC) | 493 firms | Yes, but no financial values |

The legacy panel script states: "Market capitalization is also not pulled: EDGAR company facts contains shares outstanding but no share price" [archive/scripts/risk_factor_composition.py:78-79]. `PROJECT_EXPLAINED_SIMPLE.md:229`: "The data needed to test layoffs and later employment outcomes are not yet merged". `sp493/SEARCH_AND_PULL_METHOD.md` §5: "A 'leading indicator' claim would need outcome data and its own design."

What the repo does give a future merge: a CIK for every firm (`universe.csv`), a call date for 10,395 of 10,509 complete calls in ISO form (ledger), fiscal year-end month, and the 493 cached EDGAR submissions files (which list each firm's filings but hold no values).

---

## 13. Reproducibility

### 13.1 Environment

| Item | Value | Source |
|---|---|---|
| Python recorded for the project | 3.14.6 | [sp493/ENVIRONMENT.txt, written 2026-10-28] |
| Python in `.venv` on the audit machine | **3.13.14** (conflict with the line above; the two laptops differ) | [ran: .venv/Scripts/python.exe --version] |
| nltk | 3.10.2 (recorded and installed). The Mag 7 canonical builds record nltk 3.10.0 (§10.9) | [ENVIRONMENT.txt; ran: nltk.__version__] |
| `requirements.txt` | 17 lower-bound pins (`requests>=2.31`, `beautifulsoup4>=4.12`, `pandas>=2.0`, `numpy>=1.24`, `scipy>=1.10`, `scikit-learn>=1.3`, `joblib>=1.3`, `sentence-transformers>=2.7`, `statsmodels>=0.14`, `lxml>=4.9`, `nltk>=3.8`, `matplotlib>=3.7`, `networkx>=3.0`, `anthropic>=0.40`, `torch>=2.0`, `transformers>=4.40`, `accelerate>=0.30`). Nothing is pinned exactly | [requirements.txt] |
| Lock file | **None** (no `*.lock`, `pyproject.toml`, `Pipfile`, `environment.yml`) | [ran: ls, git ls-files] |
| Installed in `.venv` | beautifulsoup4 4.15.0, faster-whisper 1.2.1, joblib 1.6.0, matplotlib 3.11.2, networkx 3.7, nltk 3.10.2, numpy 2.5.4, pandas 3.1.1, requests 2.34.2, scikit-learn 1.9.1, scipy 1.18.1, sentence-transformers 6.2.0, torch 2.15.0+cpu, transformers 5.22.2 | [ran: pip list] |
| In `requirements.txt` but not installed | statsmodels, lxml, anthropic, accelerate | [ran: pip list] |
| Used by code but not in `requirements.txt` | faster-whisper (`sp493/full_coverage/transcribe_audio.py`) | |
| pytest | not installed; tests run with `python -m unittest discover -s tests` (64 tests on `main`; 1 error on this Windows machine in the tokenizer tests, cause not traced; §4.4) | |
| Pinned by hash | `filter_earnings_calls.py` SHA-256 `3a9b355c5877e5a665d96bf2881364f95643978978a5438e87a16995e8508dd0`; `sp493/universe.csv` SHA-256 `c95f8a1af0bbd943d7dd725732081adb6decefb17962daa24f9aac1b06cf3c5f`. Both match the files on disk today. `run_measure.py` refuses to run if the filter hash differs. On Windows the filter must be checked out with LF line endings or the hash fails [sp493/FULL_COVERAGE_PROMPT.md] | [ran: sha256] |
| Models downloaded at run time (no revision pinned) | Whisper `small.en` via faster-whisper; NLTK `punkt`/`punkt_tab`; `ProsusAI/finbert` (Mag 7 tone and SEC study); `sentence-transformers/all-mpnet-base-v2` (classifier, not yet run) | [code] |
| Wikipedia revision | 1382178819 | [ENVIRONMENT.txt] |

### 13.2 Running the S&P 493 pipeline end to end

Not every step can be re-run from a fresh clone. Collection is not reproducible in the strict sense: web pages change, MarketBeat now blocks the fetcher, and the official-IR stage was done by LLM agents whose searches are logged but not replayable. What can be re-run is everything from the saved files onward.

```
# 0. environment
python -m venv .venv && .venv/Scripts/activate        # (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt                       # plus: pip install faster-whisper   (only for transcription)

# 1. get the local-only text (not in git): sp493/full_coverage/raw/secondary_verbatim/ (5,780 files),
#    raw_encoding_repaired/ (1,006), quarantine/ (67). See 13.5.

# 2. (already done; do NOT re-run without a reason) collection
python sp493/sp493_pull.py universe                   # built once; refuses to rebuild. Needs SEC_USER_AGENT
python sp493/sp493_pull.py selftest
python sp493/sp493_pull.py discover --half N          # N = 1, 2
python sp493/sp493_pull.py download --half N
python sp493/sp493_pull.py filter   --half N
python sp493/full_coverage/fool_2021q1q3.py discover  # then: download
#    multi-agent IR/secondary search: archive/sp493_full_coverage/search_workflow.js (Claude Code workflow; not a script)
python sp493/full_coverage/sweep_secondary.py [--source marketbeat]
python sp493/full_coverage/audit_secondary.py --host roic.ai          # and stockanalysis.com
python sp493/full_coverage/probe_audio.py
python sp493/full_coverage/transcribe_audio.py        # ~10 min per recording on CPU
python sp493/full_coverage/loews_prepared_remarks.py  # and the fix_*.py / recover_phase1.py / confirm_no_call_slots.py one-offs
python sp493/full_coverage/recover_phase5.py          # Nov 10: last pass over open slots (ROIC incl. former tickers, stockanalysis, MarketBeat)

# 3. rebuild and check the ledger (offline; needs the local-only folders)
python sp493/full_coverage/reconcile_results.py
python sp493/full_coverage/encoding_repair.py
python sp493/full_coverage/build_final_ledger.py
python sp493/full_coverage/verify_claims.py
python sp493/full_coverage/integrity_check.py
python sp493/full_coverage/mojibake_scan.py
python -m unittest discover -s tests

# 4. measure and summarise
python sp493/analysis_full/run_measure.py             # -> call_measures.csv, missing_files.csv, sentences.csv.gz (local only)
python sp493/analysis_full/summarize.py               # -> summary_by_quarter.csv, summary_pre_post.csv, mag7_word_share.csv, word_vs_sentence.csv, figure, COVERAGE.txt
python sp493/analysis_full/source_agreement.py --no-fetch
python sp493/analysis_full/brief_numbers.py           # -> brief_numbers.json, sp493/coverage/brief_nov13.html
python sp493/coverage/make_prof_summary.py            # -> summary_for_prof.md, figures/source_mix_by_quarter.png
python sp493/analysis_full/make_figures.py            # -> sp493/figures/fig01..fig09, figure_numbers.json (needs sentences.csv.gz; ~15 s)
python sp493/figures_nov13/make_figures.py            # -> sp493/figures_nov13/*.png, data/ (needs meeting_figures.py, which is NOT on main)

# 4b. Mag 7 (unchanged since October)
python filter_earnings_calls.py                       # legacy per-file AI extracts for the 105-call corpus
python build_earnings_call_canonical.py [--out DIR]   # canonical dataset; the 133-call build needs the 17 extras copied into a scratch earnings_calls/
CANON_DIR=... OUT_DIR=... FIG_DIR=... python analysis_calls/01_timeseries.py   # and 04_network.py, 10_old_vernacular.py

# 5. validation sample and scoring
python sp493/validation/build_sample.py --total 900 --seed 20261107    # -> sample.csv (local only), sample_key.csv, strata_population.csv
python sp493/validation/score.py LABELS1.csv LABELS2.csv               # after coding
# classifier robustness check: see sp493/classifier/README.md (blocked on labels)

# 6. tokenizer for the planned model (not used by any result)
python sp493/model/tokenizer.py                       # trains on sentences.csv.gz -> sp493/model/out/
python sp493/model/check_tokenizer.py [--retrain]
```

[sources: README_TANUSH.md §6; TASK.md; script docstrings]

Notes:
- `brief_numbers.py` line 216 uses `strftime("%b %-d, %Y")`, which is not valid on Windows; it would fail there when writing the HTML brief. Not run in this audit (it would overwrite outputs).
- `build_final_ledger.py` hard-codes `TODAY = "2026-11-04"`.
- Scripts in `sp493/full_coverage/` that use relative paths (`verify_claims.py`, `integrity_check.py`, `mojibake_scan.py`) must be run from the repo root.

**Runtime.** Step 4's `run_measure.py`: the scratch re-run for this audit over all 10,488 complete calls took 1,580 seconds (about 26 minutes) on this laptop, single process, while other scripts were also running [ran: scratch re-run]. `verify_claims.py`, `integrity_check.py`, `mojibake_scan.py`: seconds to about a minute each. Transcription: about 10 minutes per recording on CPU [README_TANUSH.md §6]. Fool download: "about 1.5 to 2 hours" per half [sp493/ADVIK_DATA.md]. The classifier's full-corpus embedding step is described as "many hours" [sp493/classifier/README.md].

**Reproduction check done in this audit.** `run_measure.measure()` was re-run over the whole ledger into a scratch folder (nothing in the repo was written). **This check was done on Nov 10 at commit `1305342f`, and has not been repeated on current `main`**, because 18 of the transcripts added since are not on the audit machine and `run_measure.py` has changed. At that commit, the re-run reproduced the committed `call_measures.csv` exactly: all 10,488 rows match on `units`, `ai`, `ai_core`, `ai_weak_only`, `words`, `ai_words`, `units_qa`, `parser`, `post_chatgpt` and `ai_share` (0 rows differ on any of them) [ran: scratch re-run under Python 3.13.14 / nltk 3.10.2]. Rebuilding the validation sample from the re-run's sentence file with the default seed reproduces the committed `sample_key.csv` and `strata_population.csv` exactly (identical files). `summarize.py`, `brief_numbers.py` and `source_agreement.py` were not re-run (they overwrite outputs); the headline means and bootstrap CI were recomputed independently from `call_measures.csv` and match to four decimals. **On current `main` (2026-11-14):** the headline means, the bootstrap CI and every table in §8 were recomputed from the committed `call_measures.csv` and match `summary_pre_post.csv`, `summary_by_quarter.csv` and `brief_numbers.json`; the 10,470 rows that existed on Nov 10 are unchanged except for official-tier calls affected by the page-furniture fix. The Mag 7 numbers were recomputed from `mag7_word_share.csv` and the canonical extended CSVs.

### 13.3 Random seeds

| File:line | Value | Used for |
|---|---|---|
| sp493/analysis_full/summarize.py:31 | 20261107, 1,000 draws | firm bootstrap in `summary_pre_post.csv` |
| sp493/analysis_full/brief_numbers.py:27 | 20261107, 1,000 draws | firm bootstrap in `brief_numbers.json` |
| sp493/analysis_full/source_agreement.py:56 | 20261109 | which firms' ROIC pages to fetch |
| sp493/validation/build_sample.py (CLI default) | 20261107 | sample order (SHA-256 of `seed:unit_id`) and shuffle |
| sp493/validation/score.py:29 | 20261107, 1,000 draws | bootstrap CIs |
| sp493/classifier/clf_common.py:38 | 20261109 | classifier CV, bootstrap, model `random_state` |
| sp493/coverage/readcheck_sample.md | 20261107 | read-check sample |
| filter_earnings_calls.py:60 | 20260930 (and +1) | Mag 7 filter review samples |
| earnings_calls_canonical/gate4_validate.py:44 | 20261006 | Mag 7 Gate 4 review sample |
| analysis_calls/10_old_vernacular.py:55 | 20261029 (and +1) | old-vernacular coder sheet and bootstrap |
| analysis_calls/02b_baseline_tone.py:23 | 3 | tone-baseline samples |
| analysis_calls/03_finetune_predict.py:26 | 7 | fine-tune |
| analysis_calls/08_…py:118, 09_…py:170 | 0 | permutation tests |
| archive/sec_pipeline/permutation_test.py:95 | 20260807 | sampled permutation (not exercised; all results exact) |
| archive/sec_pipeline/build_passage_dataset.py:611, finbert_multilabel.py:304 | 20260808 | SEC annotation sample; splits |
| blind_annotation/build_sample.py:16 | 20260901 | 255-passage blinded sample |

The dictionary filter itself has no randomness.

### 13.4 Environment variables and hard-coded paths (names only)

| Variable | Where | Purpose |
|---|---|---|
| `SEC_USER_AGENT` | sp493/sp493_pull.py:265; sp493/full_coverage/sec_first_filing.py:18; archive/sec_pipeline/config.py:21 | "Name email" for the SEC EDGAR User-Agent header; `sp493_pull.py universe` exits if unset |
| `CALLS_DIR`, `CANON_DIR`, `OUT_DIR`, `FIG_DIR` | analysis_calls/common.py:7-9; 02b_baseline_tone.py:30; 09_release_alignment.py:99 | point the Mag 7 analysis scripts at the base or extended build |
| `ANTHROPIC_API_KEY` | read by the Anthropic SDK in llm_annotate.py and blind_annotation/finish_remaining.py | legacy LLM annotation only |
| `SERPER_API_KEY`, `EXPORT_DIR`, `GDRIVE_CREDENTIALS_PATH`, `GDRIVE_TOKEN_PATH`, `GDRIVE_FOLDER_NAME` | archive/sec_pipeline/config.py | legacy SEC pipeline only |
| `REPO_ROOT` | blind_annotation/merge_labels.py:14 | legacy |
| `PYTHONPATH` | must include `archive/sec_pipeline` and the repo root to run legacy scripts | [archive/README.md] |

The S&P 493 measure, summaries and validation scripts need **no** API key or environment variable.

Credential files read by path (contents not read in this audit): `cache/sp493_sources/.site_login` (a site login used during agent collection; read by `integrity_check.py` only to confirm it does not leak into saved files) and `credentials.json` / `token.json` (Google Drive upload in the legacy pipeline). All are git-ignored.

Hard-coded absolute paths: `blind_annotation/build_sample.py:13` (`c:\Users\advik\Downloads\gtown_research`); `blind_annotation/workflow_script.js:10` (a session temp folder); the agent prompt inside `archive/sp493_full_coverage/search_workflow.js:24`. No S&P 493 analysis script has one; they resolve paths from `__file__`.

### 13.5 What depends on GitHub accounts and local-only files

- **`main` and `sp493-full-coverage` have diverged** (§0.1). Anyone reproducing the meeting figures needs both: `figures_nov13/make_figures.py` on `main` imports a file that exists only on the other branch.
- **The old GitHub account is gone.** TASK.md Notes, 2026-11-08: "akashyap-0's GitHub account is gone, so both old repos 404". The git history still shows merges "from akashyap-0/sp493-full-coverage" (PRs #4–#6). The current remote is `tanushappapogu-max/ai-washing-research` (branches `main`, `sp493-full-coverage`). No code fetches anything from GitHub, so nothing in the pipeline breaks; what was lost is the old remote, its PR pages and any links to it.
- **Third-party transcript text is not in git.** `sp493/full_coverage/raw/secondary_verbatim/`, `raw_encoding_repaired/`, `quarantine/` (and `manual_inbox/`) are excluded through `.git/info/exclude` on each laptop, which is itself not versioned. They exist on Advik's laptop. TASK.md describes a private repo `tanushappapogu-max/ai-washing-transcripts` meant to hold a snapshot (6,853 files, about 384 MB); its Notes then say that repo is "empty, for Advik to push the third-party text" and that the invite had not arrived. **Whether a second copy of the 5,590 secondary transcripts exists anywhere is UNVERIFIED.** A zip `gtown_transcripts_for_tanush.zip` is named as a backup; it is not in the repo.
- **The two laptops do not hold the same third-party files.** The 18 secondary transcripts recovered on Nov 10 (VMRK 13, ZBRA 2, CMI, WST, VST) are on the machine that collected them and not on the audit machine; `sentences.csv.gz`, which the figures and the tokenizer read, is on that machine only.
- Without those folders a fresh clone can measure only the Fool, official and machine transcripts (4,899 calls). `run_measure.py` lists the rest in `missing_files.csv`.
- Also local only: `cache/` (12,409 files: every downloaded original, including the audio), `sp493/analysis_full/sentences.csv.gz` and `sp493/validation/sample.csv` (**neither is on this machine**; both can be regenerated, see §9), `derived/`, `output/`.
- Docs disagree on whether the code repo is public: TASK.md says "This repo is public", then its Notes say both repos return 404 without a login ("so they are private").

---

## 14. Gaps, risks, and an honest read

This is the only section with opinions. Facts are cited to earlier sections.

### 14.1 Known bugs, TODOs, FIXMEs

**Grep result.** There are **no `TODO`, `FIXME`, `XXX`, `HACK` or "known bug" markers in any `.py` file** in the repo (outside `.venv`), including the files added on `main` since Nov 10 [ran: grep]. Status strings that describe real state:

| File:line | Text |
|---|---|
| sp493/classifier/clf_common.py:44 | `STATUS_LABEL = "robustness check; pending/conditional on adjudicated human validation"` |
| sp493/classifier/make_comparison_table.py:31 | `"pending: no adjudicated human labels yet; classifier not trained or validated"` |
| sp493/analysis_full/summarize.py:195 | figure footer "(third-party text pending)" — now false; hard-coded |

Open items recorded in documents:

| File | Open item |
|---|---|
| EARNINGS_CALL_SCOPE.md:3 | Mag 7 scope "frozen 2026-10-06, pending approval"; §1 still says S&P 500 expansion is out of scope |
| earnings_calls_canonical/GATE4_VALIDATION_REPORT.md:326 | "AI filter precision and recall are not validated. The review sample is not yet reviewed." |
| earnings_calls_pre2022_extra/README.md and four other places | approval of the 17 extra Mag 7 calls recorded inconsistently (§10.10 C3) |
| sp493/DATA_SECTION_DRAFT.md | "The MarketBeat audit is pending." |
| sp493/classifier/METHODS.md:3 | "Status: pending/conditional on adjudicated human validation. No results yet." |
| sp493/AUDIT_LOG.md §9 | Salesforce "Einstein" missing from the product list; weak terms noisy for non-tech firms; "Changing the filter is his call" |
| sp493/figures_nov13/SPEAKER_NOTES.md | topic patterns misfire across the S&P (Claude, Copilot, Nova, agents); onsets in the last two quarters rest on one or two calls; the 2025 Q1 dip is unexplained ("One guess is that tariff news crowded out AI talk. We have not tested that.") |
| TASK.md Notes | database access not checked; listen-check and read-check pending; IR emails drafted, not sent |
| sp493/SEARCH_AND_PULL_METHOD.md §5 | "A 'leading indicator' claim would need outcome data and its own design" |

**Bugs and defects found in this audit** (status as of `main` at `11dedcd5`):

| # | Where | Defect | Size | Status |
|---|---|---|---|---|
| B1 | `filter_earnings_calls.py` `detect_format` via `run_measure.py` | MarketBeat files whose first lines contain a `[mm:ss]`-prefixed line are read by the caption parser: text off the timestamp lines is dropped, the machine "ai" rule is applied | 251 calls, 19 firms; 94 keep < 50% of their text (§5.6) | **Open** |
| B2 | `run_measure.py` generic reader | 18 Bio-Techne ROIC files parse to zero units and leave the sample | 18 calls (§2.5) | **Open** |
| B3 | `filter_earnings_calls.py:128` (`NIMs?`) | "NIM" (net interest margin) counted as a named AI product, in the **core** tier | 358 pre and 1,083 post core units on the Nov 10 corpus, concentrated in banks (§6.10) | **Open** (the filter is frozen) |
| B4 | `filter_earnings_calls.py:167`; `run_measure.py` | `WEAK_OFF` keyed on Mag 7 folder names; never applies in the S&P 493 | bare "model" is a weak hit for every S&P 493 firm, not for Tesla or Apple | Open; a Mag 7 vs S&P 493 asymmetry |
| B5 | FactSet and vendor page furniture reaching the units | more than 6,000 units in 396 official calls plus 8,271 in 323 calls, by the authors' own audit | | **Fixed on `main`** (commit `d3f73160`, Nov 11; §5.2) |
| B6 | `sp493/figures_nov13/make_figures.py:83` | imports `sp493/analysis_full/meeting_figures.py`, which is not on `main` | the second figure set cannot be rebuilt from `main` | **Open** |
| B7 | `sp493/figures_nov13/` outputs | built before the page-furniture fix; "10,535 eligible" in the at-a-glance tile vs 10,536 in the ledger | small numeric drift (§8.14) | Open |
| B8 | `sp493/validation/sample_key.csv` | drawn from the Nov 9 corpus; not rebuilt after 21 calls were added and unit boundaries changed in official FactSet files | weights slightly stale; unit ids for affected calls may not resolve (§9) | **Open; matters if coding has started** |
| B9 | tests | 1 of 64 tests errors on the Windows audit machine (tokenizer subprocess) | cause not traced | Open |
| B10 | `sp493/analysis_full/brief_numbers.py` | `strftime("%b %-d, %Y")` is not portable to Windows | brief generation only | Open |
| B11 | ledger `call_date` | 114 complete rows have a blank or non-ISO date; pre/post falls back to the quarter rule | 96 measured calls (§2.3) | Open |
| B12 | ledger `source_publisher` | 164 free-text spellings; Quartr attribution recorded inconsistently | (§3.4) | Open |
| B13 | Mag 7 topic and agent figures | pool Whisper and caption-segment units, which the scope document says must not be pooled silently | (§10.10 C16) | Open |
| B14 | the two laptops | 18 recovered transcripts and `sentences.csv.gz` exist on one machine only; no confirmed second copy of the third-party text | (§13.5) | Open |

Closed since Nov 10: the 33 no-call quarters are now in the ledger (ECHO 2026 Q1 was left eligible); 21 transcripts were recovered; coverage is 10,509 of 10,536.

### 14.2 Threats to validity visible in the code

**1. Neither sample's measure has validated precision or recall. This is the main one.** Nobody has coded a single sentence. The only human-read evidence in the whole project is a 40-sentence Mag 7 spot check in which 7 of 12 weak-only sentences were not clearly AI (§9.8). The dictionary was written in seven minutes of commits for seven technology firms and then frozen (§6.9). For the Mag 7 that is a reasonable fit: two-thirds or more of flagged sentences have a core term, and the weak terms are chip and product names those firms actually use. For the S&P 493 it is not: every known false-positive class (bare "model", "agent", "autonomous", "algorithm", "NIM", "Foundry", "Cosmos", "DGX") follows from carrying a Mag 7 word list into banks, insurers and utilities. The S&P 493 all-terms headline, 0.74% → 2.13%, is 79% weak-only before ChatGPT. I would not put that level in an abstract. The authors have reached the same view: the Nov 13 meeting material leads with core terms and calls the weak tier "the 'model' problem".

**2. What survives regardless.** In the S&P 493 the core-only and word-based series tell one consistent story across every cut I tried: a tenfold rise from a near-zero base, present in every sector, in every source tier, in 90% of firms, in a balanced panel, with and without the broken files (§8.4, §8.11). In the Mag 7 all three measures agree on a rise of 3.4–3.8×. The direction and rough size do not depend on the weak terms, the parsing faults or the source mix. Even the core tier has contamination ("NIM" is 17% of pre-ChatGPT S&P 493 core units), but that inflates the base, so it makes the tenfold figure conservative.

**3. The Mag 7 vs S&P 493 comparison is the paper's natural frame and its weakest joint.** The level gap is so large (core share 15% vs 1.3%) that no measurement difference could close it. The *timing* claims are another matter. The two samples differ in window (4 vs 7 pre quarters), pre/post rule, parsers, the `WEAK_OFF` switch, unit types (Whisper and caption text in the Mag 7), and the Mag 7 headline rests on 6 firms with 12 of 23 pre-ChatGPT calls from a folder of disputed status (§10.1). The repo now contains two lag constructions that give "about two years" and "about three years" for what sounds like the same question (§8.14), neither with an interval, one of them resting on where non-tech's "100%" happens to be in mid-2026. A sentence like "the S&P 493 follows the Mag 7 with a two-to-three-year lag" would be reporting a modelling choice. What the data support plainly: the Mag 7 jumped in early 2023 and has been flat since 2024; S&P 493 non-tech moved little in 2023–24 and is rising steeply in 2025–26; the generative-to-agents vocabulary switch happened in the same quarters in both. That last fact cuts against a simple lag story and is the more interesting finding.

**4. Source confound.** In the S&P 493, Fool is 65% of pre-ChatGPT calls and disappears after 2025 Q1; ROIC and MarketBeat are 64% of post calls (§3.1). The repo's answer is the within-tier comparison, which holds. Three things weaken it: (a) a tier is not a fixed set of firms; (b) within a firm, official and secondary files carry a measured share 0.7–0.8 points above Fool files, which the data cannot separate from the 2025–26 rise (§8.4); (c) the claim that the non-Fool text shares one upstream provider is documented for a third of it and not at all for ROIC (§3.4). The meeting figure that makes this argument is labelled "Quartr-based sites", which states as fact what the repo has not established. The Mag 7 has the same confound in miniature: its pre-period for Apple, Nvidia and Tesla is Motley Fool text added later, and its post-period mixes official text, Fool, captions and Whisper.

**5. Sentence-splitting and parsing.** Ordinary splitting differences look small (§5.5). The problem is the tail: 94 S&P 493 calls lose more than half their text and a few become a single "sentence" with a share of 0% or 100%. They move the pre-ChatGPT level from 0.67% to 0.74% (§8.11). Because call shares are averaged unweighted, a one-unit call counts as much as a 600-unit call. The authors found and fixed a different parsing fault (page furniture) on Nov 11, which shows the process works; this one is larger per call and still open.

**6. Thresholds chosen after seeing the data.** "Real AI discussion" (≥3 core sentences), the onset rule (≥3 on at least half of later calls), the wave boundaries, the "last four quarters" window and the halfway construction were all introduced for the Nov 13 figures. None is unreasonable and none is pre-specified. A paper that leads with "4% → 48% of non-tech calls" should show that the picture holds at ≥1 and ≥5 and say that 3 is a presentational choice.

**7. Operator text and boilerplate in the denominator.** Counted in both samples (§5.2). Deflates every share by a roughly constant factor. Not first-order for the change.

**8. Fiscal mapping.** Sound in both samples. In the S&P 493, 99.7% of dated calls match the stated rule; the 28 exceptions are two firms with mid-month quarter ends (§2.2). The 16 late-2022 calls that sit in "2022 Q3" but count as post are a presentational wrinkle.

**9. Survivorship from a fixed 2026 constituent list.** 89 firms joined the index during the window and are followed back to 2021; firms that left are absent (§1.1). The S&P 493 sample is "the October 2026 S&P 500 ex-Mag 7, traced backward". For a diffusion claim this probably biases toward more AI talk, and it cannot be signed from the repo. GICS sectors are also as of 2026. The Mag 7 are themselves selected on 2023-era prominence.

**10. De-duplication choices.** Preferring official text over secondary means the 111 firms that publish transcripts are measured on a different kind of text than the rest, and more so post-ChatGPT (171 pre vs 1,022 post official calls). Preferring Fool Tier A among secondary sources locks most pre-period calls to Fool. Together they make source and period nearly collinear.

**11. Collection by LLM agents (S&P 493).** The audit trail is good and the failures that were caught show the checks work. But the 1,193 official files were never audited against their source PDFs, the 2,516 MarketBeat files were never audited at all, and the human read-check and listen-check are still "pending".

**12. Is talk rising, plateauing or declining?** Mag 7: plateau since 2024, with core and word shares drifting down from their 2024 Q4 peak. S&P 493: a jump in early 2023, a plateau through 2024, a second and larger rise through 2025 into 2026 Q1, and a small, statistically insignificant dip in 2026 Q2, the last quarter (§8.7). So the honest description is "the leaders have levelled off; the rest of the index is still rising, and the vocabulary has moved from generative to agentic in both". One quarter of S&P 493 data is not a plateau. All on unvalidated keyword counts.

**13. The "leading indicator" claim has nothing under it.** No outcome data for either sample (§12), no regression code, and the project's own method document says the claim needs its own design. The meeting notes are careful on this ("timing, not proof of a cause"; "talks about AI the most", never "AI washes"). The paper should hold the same line.

### 14.3 Analyses a referee would expect that are one script away with current data

1. **Fix the two open parsing faults and re-run** (route MarketBeat away from the caption parser; find why TECH yields zero units), then **rebuild the validation sample** on the corrected corpus before coders go further.
2. **Run the Mag 7 through `run_measure.measure()`** with the S&P 493 window logic and the date-based cutoff, so the comparison rows are like-for-like (§10.9 lists the interface facts). Report the Mag 7 with and without the 17 extras.
3. **Unit-weighted (pooled) shares alongside call means** (§7.8 gives the numbers), and winsorised call means.
4. **A dictionary sensitivity without "NIM" and with `WEAK_OFF` generalised**, with the frozen filter kept as the primary measure.
5. **Firm fixed-effects regression with firm-clustered SEs, with and without source-tier and quarter effects** (exploratory versions in §8.4); an event-study by quarter relative to 2022 Q4.
6. **Diffusion at thresholds 1, 3 and 5** in one table, and onset dates under each (§8.8, §8.14).
7. **Uncertainty for the lag statements**: bootstrap firms for the halfway quarters and the level lags; show sensitivity to the end window.
8. **A committed topic count on the corrected corpus** (the stored counts predate the fix and live on another branch), with the Mag 7 on the same core-unit base (§8.9).
9. **Old-vernacular analysis on the full S&P 493 corpus** (§6.7; the repo version covers a quarter of it).
10. **Source agreement using all 617 held pairs as a formal test**, plus an official-vs-MarketBeat sample once access allows.
11. **Merge the branches** so every figure can be rebuilt from one commit, and put the third-party text somewhere both laptops can read.

Not one script away: validation (needs two coders, then `score.py`); tone for the S&P 493 (the Mag 7 has it; extending it needs a model run over 86,000 AI units and a decision about what tone means here); the planned classifier (a tokenizer exists, nothing else); anything with financial outcomes.

### 14.4 Emailed numbers that could not be reproduced as stated

Everything numeric in the Nov 10 email reproduced from the repo at the commit it was written from. Since then the repo has moved, so some emailed values are no longer the current ones (table at the end). The qualifications that matter:

- **"79% of pre-ChatGPT non-tech AI sentences are weak-only."** 79.4% (8,900 / 11,216) is the figure for **all** firms. For non-tech it is 85.6% (6,911 / 8,075) (§8.6). The Nov 13 talking points have it right ("86% … outside tech").
- **"Most non-Fool text from Quartr."** Recorded for 1,915 of 5,610 non-Fool secondary calls (34%); none of the 2,841 ROIC calls carries the attribution (§3.4). UNVERIFIED as a statement about the corpus.
- **"34 quarters with no call, giving 10,488 / 10,535."** The ledger now records 33 (ECHO 2026 Q1 was not reclassified), giving 10,536 eligible and, after 21 recoveries, 10,509 complete (§2.4).
- **"Legacy AI vocabulary rare before ChatGPT."** True in the repo's analysis, which covers the Mag 7 and half-1 Fool calls only. The exploratory full-corpus count agrees (§6.7).
- **"Holds within source and within firm."** Reproduces, with two qualifications: the machine tier's CI includes zero (7 firms), and 21% of non-tech firms go down on the all-terms measure (7% on core terms).
- **Mag 7 "6% → 21%".** Reproduces (6.05% → 20.79%) on 106 of 133 calls from 6 firms. The interval quoted in the Mag 7 meeting summary ("11.4 to 17.8") has no script behind it; the committed interval is 10.45 to 17.78 (§8.1).

Stale documents that will contradict the paper if quoted: `README_TANUSH.md` (10,424 / 10,572), `ISEF_RESEARCH_PLAN…md` (8,809 / 10,572), `WORD_VS_SENTENCE.md` and `prof_update_draft.md` (0.69% → 2.16% on 4,898 calls), `SEARCH_AND_PULL_METHOD.md` (Fool-only design, window from 2021 Q4, ROIC listed as off-limits), `README.md` (project described as Mag 7 only), `sp493/figures_nov13/` tiles (pre-fix values), `METHODS_FACTS.md` (per-firm topic table; §10.10 C1).

---

## 15. Appendix

### 15.1 Data dictionary

There are no parquet files in the repo; everything is CSV, JSON or Markdown. Types are as pandas infers them (`str` = text) [ran: snippet reading each file].

#### `sp493/universe.csv` — 493 rows, 11 columns. One row per firm.

| Column | Type | Meaning |
|---|---|---|
| `ticker` | str | Ticker as in the Wikipedia table (first-listed class for dual-class firms) |
| `other_tickers` | str | Other share classes of the same company, `;`-separated (FOX, NWS) |
| `security` | str | Company name |
| `cik` | int | SEC CIK (10 digits when zero-padded) |
| `gics_sector`, `gics_sub_industry` | str | GICS classification from the Wikipedia table |
| `date_added` | str | Date added to the S&P 500 (Wikipedia) |
| `fiscal_year_end` | int | SEC `fiscalYearEnd` as MMDD |
| `fye_month` | int | Fiscal-year-end month after the first-7-days rule |
| `folder` | str | Lower-case ticker with `.` → `-`; folder name for the firm's files |
| `assigned_half` | int | 1 or 2 (which laptop collected the Fool pages) |

#### `sp493/coverage/full_transcript_coverage.csv` (the ledger) — 10,846 rows, 23 columns. One row per firm × calendar quarter. Columns defined in §4.1.

#### `sp493/analysis_full/call_measures.csv` — 10,509 rows, 31 columns. One row per complete call (18 rows have zero units and blank shares, leaving 10,491). Written by `run_measure.py`.

| Column | Type | Meaning |
|---|---|---|
| `ticker`, `security`, `calendar_year`, `calendar_quarter`, `fiscal_period_label`, `call_date` | str/int | From the ledger |
| `post_chatgpt` | int | 1 if call date ≥ 2022-11-30 (else quarter rule; §2.3) |
| `source_tier` | str | `fool`, `secondary`, `official`, `machine` |
| `secondary_site` | str | `roic`, `marketbeat`, `stockanalysis`, `other`, or blank for non-secondary |
| `source_publisher` | str | From the ledger |
| `prepared_remarks_only` | int | 1 for the 16 Loews/Kenvue rows |
| `file_read` | str | The file actually read (the encoding-repaired copy where one exists) |
| `parser` | str | `filter:fool`, `filter:factset`, `filter:captions`, `generic`, `generic (fallback)` |
| `section_method` | str | How the Q&A start was found (§5.3) |
| `encoding` | str | `utf-8` for all rows |
| `units`, `units_prepared`, `units_qa` | int | Units (sentences) in the call, and by section |
| `ai`, `ai_prepared`, `ai_qa` | int | AI units (core or weak-only), and by section |
| `ai_core` | int | AI units with at least one core term |
| `ai_weak_only` | int | AI units matched by weak terms only (`ai = ai_core + ai_weak_only`) |
| `borderline_auto`, `borderline_infra` | int | Non-AI units with an automation/robotics term, or (failing that) an infrastructure term |
| `words`, `ai_words` | int | Words in all units; words inside core-term matches |
| `ai_share`, `ai_core_share`, `ai_word_share` | float | `ai/units`, `ai_core/units`, `ai_words/words` (proportions, 6 decimals) |
| `parse_flags` | str | Parser warnings, `;`-separated |

#### `sp493/analysis_full/sentences.csv.gz` — NOT on this machine (git-ignored). One row per unit; 5,407,402 rows per the tokenizer report. Columns [run_measure.py:244-245]: `unit_id` (`<TICKER>_<YYYY>Q<q>_<index>`), `ticker`, `calendar_year`, `calendar_quarter`, `post_chatgpt`, `source_tier`, `section` (`prepared`/`qa`), `turn`, `idx`, `kind` (`ai`/`auto`/`infra`/`out`), `uncertain` (1 = weak-only), `terms` (matched term names, `;`-separated), `words`, `ai_words`, `text`.

#### `sp493/analysis_full/summary_by_quarter.csv` — 102 rows, 6 columns: `quarter`, `source_tier` (`all` or a tier), `calls`, `mean_ai_share_pct`, `mean_ai_core_share_pct`, `mean_ai_word_share_pct`.

#### `sp493/analysis_full/summary_pre_post.csv` — 18 rows, 11 columns: `subset`, `measure`, `calls_pre`, `calls_post`, `firms`, `pre_mean_pct`, `post_mean_pct`, `diff_pp`, `diff_ci_lo_pp`, `diff_ci_hi_pp`, `ratio`. (Pasted in full in §8.1.)

#### `sp493/analysis_full/word_vs_sentence.csv` — 101 rows, 5 columns: `group` ("S&P 493 (calls on this machine)", "Mag 7", "Mag 7 excl. Amazon"), `measure` (`sentence`/`word`), `quarter`, `mean_share_pct`, `index_vs_pre_chatgpt` (share ÷ mean of the quarterly shares through 2022 Q3).

#### `sp493/analysis_full/mag7_word_share.csv` — 133 rows, 15 columns: `call_id`, `company`, `calendar_year`, `calendar_quarter`, `unit_type`, `units_comparable_to_sentences`, `units`, `ai_units`, `ai_core_units`, `words`, `ai_words`, `ai_share`, `ai_core_share`, `ai_word_share`, `source` ("approved" / "pre2022_extra (unapproved source)").

#### `sp493/analysis_full/source_agreement_pairs.csv` — 617 rows, 32 columns. One row per pair of versions of the same call: `pair_type`, `ticker`, `calendar_year`, `calendar_quarter`, `post_chatgpt`, `ref_file`, `other_file`, `ref_words`, `other_words`, `raw_word_recall`, `word_recall`, `word_precision`, `ref_units`, `other_units`, `ref_ai`, `other_ai`, `ref_ai_core`, `other_ai_core`, `ref_ai_share`, `other_ai_share`, `ref_ai_core_share`, `other_ai_core_share`, `ref_ai_word_share`, `other_ai_word_share`, `ref_ai_sentences`, `ai_sent_found`, `ai_sent_flagged`, `other_ai_sentences`, `other_ai_sent_in_ref`, `other_ai_sent_flagged_in_ref`, `ref_parser`, `other_parser`. `source_agreement_summary.csv` (6 rows, 23 columns) aggregates by `pair_type`; `source_agreement_fetch_log.csv` (118 rows) logs the ROIC fetches.

#### `sp493/figures/figure_numbers.json` — every number quoted by the nine figures in `sp493/figures/`, keyed `fig01` … `fig09` (sector pre/recent core shares; shares of calls with ≥1 and ≥3 core sentences; halfway quarters for the Mag 7, tech and non-tech; topic peaks and generic-only share; prepared vs Q&A core shares; within-firm counts; top 15 non-tech firms; weak-only shares).

#### `sp493/figures_nov13/data/` — `00_at_a_glance.csv` (6 tiles), `01_firm_onsets.csv` (487 firms: onset quarter, bucket, post mean), `01_onsets_by_quarter.csv`, `02_series.csv` (quarterly core share: Mag 7, tech, non-tech), `02_lags.json`, `03_pct_firms_with_3plus_core_ai.csv` (11 sectors × 22 quarters), `04_sector_topic_shares.csv` (period × sector × 8 topics), `05_generative_vs_agents.csv` (Mag 7, tech, non-tech by quarter, core units), `06_firm_core_share_last4q.csv` (486 firms), `07_core_share_by_source.csv`.

#### `sp493/model/out/tokenizer.json` — the trained BPE vocabulary (16,000 tokens) and merge list; not an analysis output.

#### `sp493/analysis_full/brief_numbers.json` — keys `coverage`, `by_quarter`, `by_quarter_tier`, `pre_post`, `within_source`, `within_firm`, `by_sector`, `by_quarter_sector`, `weak_terms`, `agreement`, `sample`.

#### `sp493/analysis_full/missing_files.csv` — 0 rows (header only): complete ledger rows whose file is absent.

#### `sp493/validation/sample_key.csv` — 900 rows, 12 columns (§9.5). `sp493/validation/strata_population.csv` — 32 rows, 6 columns: `period`, `source_tier`, `filter_tier`, `population_units`, `sampled`, `short_units_excluded_from_none`.

#### `sp493/validation/sample.csv` — NOT on this machine. 900 rows, 11 columns (§9.5).

#### `sp493/classifier/classifier_vs_keyword_summary.csv` — 5 rows, 14 columns; every classifier cell is "pending".

#### `sp493/full_coverage/results/<TICKER>.json` — 493 files, 7,326 slot records. Per slot: `calendar_year`, `calendar_quarter`, `fiscal_period_label`, `call_date`, `outcome`, `transcript_quality`, `file`, `source_publisher`, `source_url`, `audio_url`, `searches` (list), `tos_note` (7,190 rows), and where relevant `history` (1,748), `reconciliation` (24), `text_scope` (16), `official_partial_file`, `quarantined_file`, notes. First object per file: `first_public_date`, `evidence`.

#### Coverage and audit logs in `sp493/coverage/`

| File | Rows × cols | Content |
|---|---|---|
| `manual_obtainment_queue.csv` | 27 × 13 | Open slots with `priority_score`, `missing_material`, `best_known_url`, `action`, `why_not_automated` |
| `transcript_recheck_2026-11-09.csv` | 81 × 9 | Open slots re-examined: `previous_status`, `finding`, `evidence`, `url` |
| `transcripts_needed_for_jason.csv` | 20 × 7 | Subset to request from the professor |
| `transcript_source_search_log.csv` | 27 × 14 | Searches, domains and URLs checked per open slot |
| `recovery_log.csv` | 6,256 × 11 | Every fetch or status change since the Nov 4 reconciliation: `date`, `phase`, `ticker`, slot, `action`, `url`, `http_status`, `outcome`, `file`, `note` |
| `audit_secondary.csv` | 3,010 × 14 | Source-page audit: `source_paragraphs`, `found_in_file`, `coverage`, `verdict`, `replacement_file` |
| `encoding_repair_log.csv` | 1,016 × 13 | Per file: problem, marker counts before/after, decision, hashes, repaired path |
| `quarantine_manifest.csv` | 67 × 9 | Quarantined files with reason and replacement |
| `audio_probe.csv` | 125 × 13 | Official audio URLs classified `direct_media` / `player_page_no_media` / `player_page_registration` |
| `half{1,2}_calls.csv` | 2,437 / 2,227 × 17 | Every Fool page downloaded: period, calendar quarter, call date and how it was determined, layout, tier, status |
| `half{1,2}_availability.csv` | 4,693 / 4,674 × 7 | Firm × 19 quarters: `tierA` / `tierB` / `missing` (Fool-only stage) |
| `half{1,2}_call_units.csv` | 1,280 / 1,100 × 19 | Filter counts for the 2,380 Tier A calls of the Fool-only stage (superseded by `call_measures.csv`) |
| `half{1,2}_coverage_summary.csv`, `_fiscal_year_ends.csv`, `_fool_urls.csv`, `_name_check.csv`, `_sitemaps.csv`, `_audit_*.csv` | | Fool-stage discovery and audit tables |

Also `sp493/full_coverage/integrity_dispositions.csv` (139 × 5), `integrity_exceptions.csv` (71 × 3), `rejected_source_urls.csv` (9 × 5), `first_public_evidence.csv` (493 × 4).

Mag 7 files: §10.8 (it also lists the tone and release-alignment outputs, which are outside this brief's scope).

### 15.2 Glossary of internal terms

| Term | Meaning |
|---|---|
| **unit** | The thing counted. A Punkt sentence for text transcripts; for caption-format files it can be a caption line. "Sentence" in the emails means unit |
| **kind** | A unit's class from `classify()`: `ai`, `auto` (borderline automation/robotics), `infra` (borderline infrastructure), `out` |
| **core term / core tier / `ai_core`** | A unit matched by at least one entry of `CORE_TERMS` (or, in machine-format files, lower-case "ai") |
| **weak term / weak-only / `uncertain` / `ai_weak_only` / "⚑ uncertain"** | A unit matched by `WEAK_TERMS` only, with no core term. Still counted as AI in the headline measure |
| **borderline** | `auto` and `infra` units: not AI, counted only in the denominator; a stratum of the validation sample |
| **none tier** | Units with no core, weak or borderline match (validation strata) |
| **filter tier** | `core` / `weak` / `borderline` / `none` (validation sample) |
| **strict share** | AI units ÷ all units (= `ai_share`); name used in the old-vernacular analysis |
| **core-only share** | `ai_core` ÷ units |
| **word share** | words inside core-term matches ÷ all words |
| **SPECIFIC / BROAD** | The two legacy-vocabulary lists in `analysis_calls/10_old_vernacular.py` |
| **source tier** | `official`, `machine`, `fool`, `secondary` |
| **Tier A / Tier B** | Motley Fool pages in the old verbatim layout (counted) / the 2025+ LLM-written layout (never counted). Not the same thing as filter tiers |
| **`official_verbatim`, `official_machine_transcript`, `secondary_verbatim`, `partial`, `llm_summary_only`, `none`** | Ledger `transcript_quality` values |
| **`existing_complete` / `new_complete`** | Complete slot whose canonical file is a stage-1 Fool page / anything collected in stage 2 |
| **`unavailable_online`, `audio_available`, `partial_only`, `quarantined`, `requires_review`, `needs_manual_obtainment`** | Ledger statuses for open slots |
| **`eligible`, `pre_ipo`, `not_yet_public`, `not_applicable`** | Ledger eligibility values |
| **slot** | One firm × calendar quarter |
| **canonical file** | The one file counted for a slot |
| **orphan** | A file on disk that no results log names |
| **results log** | `sp493/full_coverage/results/<TICKER>.json`, the per-firm search and outcome record |
| **outcome** | A results-log slot's status: `new_complete`, `partial_only`, `pre_ipo`, `unavailable_online`, `audio_available`, `requires_review` |
| **recovery phases** (`recovery-1`, `-2`, `-3`, `-3-fix`, `-4-screen`, `-4-decisions`, `-audit`) | Stages of the Nov 4–5 clean-up logged in `recovery_log.csv`: known defects, audio transcription, secondary sweep, sweep fixes, stricter opening/LLM screens, researcher status decisions, source-page audit |
| **half 1 / half 2** | The two halves of the universe collected on the two laptops |
| **generic reader** | `run_measure.generic_turns()`, used for layouts the filter has no parser for |
| **`prepared_remarks_only`** | The 16 Loews/Kenvue rows that are written remarks with no live call |
| **`post_chatgpt`** | 1 if the call date is on or after 2022-11-30 |
| **clear AI term** | Meeting-material name for a core term |
| **real AI discussion / "AI is a talking point"** | A call with at least 3 core AI sentences |
| **last four quarters / recent** | 2025 Q3 – 2026 Q2, the recent-period window in the meeting figures |
| **onset; wave 1 / wave 2** | A firm's first quarter from which it has ≥3 core AI sentences on at least half of its later calls; onsets in 2022 Q4 – 2023 Q2 / 2024 Q4 – 2026 Q2 |
| **halfway quarter; ripple / level lag** | Timing constructions comparing the Mag 7, S&P 493 tech and non-tech (§8.14) |
| **generic-only** | A core AI sentence that says "AI" without naming any technology or product |
| **page furniture** | Page headers, footers and vendor boilerplate inside PDF-extracted transcripts |
| **protected token** | One of ten AI acronyms the tokenizer always keeps whole |
| **machine (format)** | In the filter: a file detected as `captions` (`MACHINE_FORMATS`), which switches on the lower-case "ai" rule. Wider than the `machine` source tier (it also catches 251 MarketBeat files; §5.6) |
| **Mag 7 base / extended build** | 116-call vs 133-call canonical datasets (§10.1) |
| **comparable (to sentences)** | Mag 7 calls whose units are all Punkt sentences; excludes Amazon (Whisper) and unpunctuated caption calls |
| **Gate 1 … Gate 10** | Approval checkpoints of the Mag 7 study plan (`EARNINGS_CALL_SCOPE.md`): Gate 1 scope freeze, Gate 2 acquisition of missing transcripts, Gate 4 canonical dataset and its mechanical validation; "Gate 10" would be S&P 500 expansion |
| **firm bootstrap** | Resampling firms with replacement, keeping each firm's calls together |
| **Rogan–Gladen** | Misclassification correction: corrected share = (observed + specificity − 1) ÷ (sensitivity + specificity − 1) |

---

## Checklist of emailed numbers

✅ reproduced · ⚠️ differs or needs a qualifier (both values shown) · ❌ not found. "At the email's commit" = `1305342f` (Nov 9). "Now" = `main` at `11dedcd5`.

### Nov 10 email (S&P 493)

| # | Emailed claim | At the email's commit | Now | Source |
|---|---|---|---|---|
| 1 | Coverage 10,488 / 10,569 (99.2%) | ✅ | ⚠️ **10,509 / 10,536 (99.7%)** | [sp493/coverage/full_transcript_coverage.csv] |
| 2 | 34 quarters with no call | ✅ in the recheck file | ⚠️ **33 applied to the ledger** (ED 22, TROW 8, NSC, SOLV, TECH); ECHO 2026 Q1 left eligible | [transcript_recheck_2026-11-09.csv; ledger] |
| 3 | 10,488 / 10,535 (99.6%) | ✅ derived | ⚠️ superseded by 10,509 / 10,536 | |
| 4 | Official 1,192 | ✅ | 1,193 | [ledger] |
| 5 | Machine-transcribed 45 | ✅ | 45 | [ledger] |
| 6 | Motley Fool 3,661 | ✅ | 3,661 | [ledger] |
| 7 | ROIC 2,825 | ✅ | 2,841 | [ledger] |
| 8 | MarketBeat 2,515 | ✅ | 2,516 | [ledger] |
| 9 | Other 250 | ✅ (stockanalysis 125 + other 125) | 253 (128 + 125) | [ledger] |
| 10 | Most non-Fool text from Quartr | ⚠️ | ⚠️ publisher label credits Quartr for 1,915 of 5,610 non-Fool secondary calls (34%); 0 of 2,841 ROIC calls | [ledger `source_publisher`; §3.4] |
| 11 | 10,470 measurable calls | ✅ | 10,491 (the 18 unmeasured are all Bio-Techne) | [call_measures.csv] |
| 12 | AI sentence share 0.74% → 2.12% | ✅ 0.7415 → 2.1225 | 0.7416 → 2.1276 (still "0.74 → 2.13") | [summary_pre_post.csv] |
| 13 | +1.38 pts, 95% CI 1.17–1.62 | ✅ 1.3810 [1.1684, 1.6185] | 1.3861 [1.1760, 1.6222] ("+1.39, 1.18–1.62") | [summary_pre_post.csv] |
| 14 | Tech 1.29% → 6.56% | ✅ 1.293 → 6.561 | 1.293 → 6.573 | [brief_numbers.json] |
| 15 | Non-tech 0.65% → 1.35% | ✅ 0.646 → 1.352 | 0.646 → 1.356 | [brief_numbers.json] |
| 16 | Holds within source | ✅ with a qualifier | Fool +1.294 [0.949, 1.678]; secondary +1.240 [0.910, 1.543]; official +1.725 [1.113, 2.368]; machine +0.567 [−0.089, 2.689] (CI includes zero) | [summary_pre_post.csv] |
| 17 | Holds within firm | ✅ with a qualifier | share of firms whose mean rose: tech 98.6%, non-tech 79.2% (all terms), 89.6% (core). Paired means, not a fixed-effects estimate | [brief_numbers.json] |
| 18 | Word-based about 9× | ✅ 9.128 | 9.150 | [summary_pre_post.csv] |
| 19 | Legacy AI vocabulary rare before ChatGPT | ⚠️ | ⚠️ repo analysis covers the Mag 7 and half-1 Fool calls only; full-corpus count is exploratory (§6.7) | [analysis_calls/out_vernacular/] |
| 20 | 79% of pre-ChatGPT **non-tech** AI sentences are weak-only | ⚠️ | ⚠️ **79.4% (8,900 / 11,216) is all firms; non-tech is 85.6% (6,911 / 8,075)** | [brief_numbers.json; figure_numbers.json → fig09] |
| 21 | Mostly "model" | ✅ | bare "model" in 5,869 of 8,900 pre weak-only units (65.9%) | [brief_numbers.json] |
| 22 | Core-only rise about 10× | ✅ 9.930 | 9.965 | [summary_pre_post.csv] |
| 23 | Validation sample of 900 sentences from 326 firms | ✅ | ✅ key unchanged; **drawn from the Nov 9 corpus and not rebuilt** | [sp493/validation/sample_key.csv] |
| 24 | (implied) files `AI_validation_sample_900.csv`, `AI_coding_guide.txt` | ❌ not in the repo | ❌ not in the repo; the guide now names `AI_validation_sample_900.csv` as the coder sheet; the guide itself is `sp493/validation/CODING_GUIDE.md` | [§9] |

### Nov 5 email

| # | Emailed claim | Status | Source |
|---|---|---|---|
| 25 | 9,766 / 10,572 (92%) | ✅ ledger at commit `44d18b3c` (2026-11-04 23:45): 92.4% | [ran: git show] |
| 26 | 1,176 from IR | ✅ at the same commit | [ran: git show] |
| 27 | 10,572 → 10,569 | explained: Kenvue 2025 Q4 – 2026 Q2 reclassified as no call held (commit `b6bb239b`). Then 10,569 → 10,536: 33 more no-call quarters (commit `d5eaebd4`) | [§2.5] |

### Mag 7 numbers from the earlier write-up

| # | Claim | Status | Repo value and source |
|---|---|---|---|
| 28 | 105 calls, Q4 2022 – Q2 2026 | ✅ as the original corpus | 15 calls × 7 firms; later 116, then 133 back to 2021 Q4 [§2.0, §10.1] |
| 29 | AI share 6% → 21% | ✅ | 6.05% → 20.79% (+14.74 pts), 106 sentence-comparable calls, 6 firms, 23 pre / 83 post [mag7_word_share.csv; strict_vs_broad.csv] |
| 30 | its confidence interval | ⚠️ | committed: 10.45 to 17.78 (firm bootstrap); the "11.4 to 17.8" in `analysis_calls/MEETING_SUMMARY.md` has no script (UNVERIFIED) |
| 31 | 2,788 weak-only units | ✅ | 2,788 of 10,382 AI units in the 133-call canonical build [earnings_call_sentences.csv] |
| 32 | Generative-AI vs agents topic shift (Fig 1 of the draft) | ✅ | generative 0.70% → 7.81% of AI units, peak 19.7% in 2023 Q2; agents peak 16.0% in 2026 Q1; crossover 2025 Q1 [§8.9] |
| 33 | Agent talk vs agent releases (Fig 2 of the draft) | exists; outside this brief's scope | `analysis_calls/07`–`09`; [§11] |
| 34 | 17 pre-2023 non-company-source calls | ⚠️ | 17 is right; by file header they are 11 Motley Fool, 4 Whisper of Amazon's own audio, 1 official Alphabet PDF from an archive, 1 YouTube captions of Tesla's own upload; approval status disputed across documents [§10.1] |
| 35 | "Working Draft Iteration 1" text | ❌ not in the repo | [§10.2] |

### Facts in this brief that the emails did not mention and the writer should not miss

| Fact | Where |
|---|---|
| The repo is on `main`, which diverged from `sp493-full-coverage`; one figure script on `main` depends on a file that is only on the other branch | §0.1, §8.14 |
| The measure changed on Nov 11 (page furniture removed); official-tier numbers moved | §5.2, §8.1 |
| 251 MarketBeat calls are still read by the wrong parser; 94 lose more than half their text; removing them moves the S&P 493 levels to 0.668% → 2.036% | §5.6, §8.11 |
| "NIM" is counted as a core AI term: 358 of 2,316 pre-ChatGPT S&P 493 core units (Nov 10 corpus) | §6.10 |
| The Mag 7 and S&P 493 numbers come from different windows, cutoffs, parsers and weak-term settings | Study overview; §2.3; §10.9 |
| In the Mag 7 the three measures agree (3.4–3.8×); in the S&P 493 they do not (2.9× vs about 10×), because of the weak-only share (35% vs 79% pre-ChatGPT) | §8.5, §8.6 |
| The Mag 7 has been flat since 2024; the S&P 493 is still rising | §8.7 |
| The repo's two lag constructions give about 2 years and about 3 years | §8.14 |
| "Real AI discussion" means ≥3 core sentences: 4.4% → 47.7% of non-tech calls | §8.8 |
| 16 S&P 493 calls dated 2022-11-30 to 2022-12-08 sit in calendar 2022 Q3 but count as post-ChatGPT | §2.3 |
| MarketBeat's 2,516 files were never audited against their source pages; the human read-check and listen-check are pending | §4.2 |
| No sentence has been human-coded in either sample; the validation sample predates the current corpus | §9 |
| A tokenizer for a planned classifier exists; no model does | §9.6 |
