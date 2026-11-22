# S&P 493 work: audit log

A record of what was done, why, with what result, and what is still open. Newest session at the
top. The method itself is in [SEARCH_AND_PULL_METHOD.md](../SEARCH_AND_PULL_METHOD.md), and the
other laptop's task list is in [ADVIK_DATA.md](ADVIK_DATA.md).

---

## Session of 2026-10-28 to 2026-10-29

### 1. What started it

Three emails from Prof. Schloetzer set the work. All three were read only; nothing was sent from
this session.

| Date | Ask | Status |
|---|---|---|
| Oct 25 (methods write-up) | A stratified human-coded validation sample (800–1,000 units), and a word-basis AI share as a robustness check | Team leaning toward hand-coding **tone**; the AI-or-not check is still open (see §7) |
| Oct 27 | Extend the diffusion story to the S&P 493 quickly; Georgetown's media team will pitch the results | Data collected (§2–§4) |
| Oct 28 | Is pre-ChatGPT language really not AI, or AI in a different vernacular? | Answered with a keyword analysis (§6); human check prepared |

### 2. Data collection set-up

- **Universe.** The Wikipedia "List of S&P 500 companies" constituents table, revision
  1382178819: 503 tickers. Removing the Mag 7 and counting FOXA/FOX and NWSA/NWS once leaves
  493 firms. They are sorted by ticker and alternated between halves: 247 firms in half 1
  (Tanush), 246 in half 2 (Advik). The list is stored in `universe.csv` and checked by hash.
- **Fiscal year end.** Taken from SEC EDGAR `submissions` JSON for each firm, about 493 requests,
  once. The request header carried Tanush's name and email, as SEC requires. No filings were
  used. One override: SEC lists Brown & Brown as 0119, but it reports on the calendar year.
- **Source.** Motley Fool transcripts only. Official IR transcripts would need a parser per
  company, and many firms publish none. One source for every firm also avoids a source confound
  across the ChatGPT line.
  - fool.com's `robots.txt` allows `/earnings/call-transcripts/`. Requests were one at a time,
    2.5 s apart, with a generic research user agent (no personal details).
- **Two facts decided the tiers:**
  - **Fool coverage varies hugely.** For example, 1,592 transcripts in Nov 2021, 296 in May 2023,
    and 10 in Apr 2025.
  - **Fool switched to LLM-written pages in 2025.** Against official Mag 7 transcripts of the same
    calls, old-layout pages matched 94–97% of words in order, and new-layout pages 87–89%.
  - So **Tier A** (old verbatim layout) is the main corpus and goes through the existing AI filter
    unchanged. **Tier B** (2025+ LLM layout) is saved separately and not filtered.
- **Consistency check on both laptops.** `selftest` confirms:
  - the universe hash
  - nltk 3.10.2
  - that the filter is unchanged
  - that the Fool converter reproduces the committed Mag 7 file `nvidia_FY24_Q1.md` byte for byte
  - that the filter reproduces the committed counts on all 16 Mag 7 Fool calls

  It passed every time it was run.

### 3. Problems found and fixed

| # | Problem | Effect | Fix | In commit |
|---|---|---|---|---|
| 1 | Ticker matches were rejected when Fool's name differed ("amex", "ibm", "general-electric", "raytheon-technologies") | 66 real pages dropped | Accept the ticker match, list the row in `half1_name_check.csv` | 37dc8ed (with the script) |
| 2 | Name-only matching caught look-alikes (Black Stone Minerals → Blackstone, Coca-Cola FEMSA → Coca-Cola, NextEra Energy Partners → NextEra) | Wrong companies' calls | Full-name match only, and only before the firm's first page under its current ticker (Block SQ → XYZ, Ball BLL → BALL, EchoStar SATS → ECHO) | 37dc8ed |
| 3 | Quarters taken from the URL date; Fool reposts old calls years later | Backfilled calls filed in 2026 | Quarter from the fiscal label | 37dc8ed |
| 4 | New-layout dates are abbreviated ("Oct. 31, 2024"), and a prefix check let the posting date pass as the call date | 153 calls misdated in half 1; 583 Tier B rows in half 2 | Parse abbreviated months; treat only real call-date fields as call dates; a page dated more than 120 days after its labelled quarter is a repost | 37dc8ed |
| 5 | Costco's mid-month quarter ends, links with only a ticker or only a name, the `Date` heading in lower case, two URLs sharing one cache file, a transient 404 never retried, a Minerals Technologies page under TECH, CME's Q4 2024 text at its Q1 2026 URL, Brown & Brown's year end | About 51 quarters missing and 14 holding the wrong call (§5) | Fixes listed in SEARCH_AND_PULL_METHOD.md §4.4a | c48bbdd |
| 6 | The `Retrieved` header used the rebuild date | Every rebuild changed every file | Taken from the fetch log (UTC) | c48bbdd |

**Exceptions to the never-overwrite rule.** Generated half-1 outputs (raw files, filter output,
coverage CSVs) were deleted and regenerated from the cache twice:
- **Oct 28, before the first commit:** after fix 4.
- **Oct 29, after Tanush approved it:** after fix 5. These files had already been pushed.

The cached source pages and the fetch log were never deleted.

### 4. Results: data collection

| | Half 1 (final, c48bbdd) | Half 2 (on `main` via PR #1, old script) |
|---|---|---|
| Tier A calls (verbatim, filtered) | 1,280 | 1,100 |
| Tier B calls (LLM layout, not filtered) | 912 | 770 |
| Missing firm-quarters (of firms × 19) | 2,501 | 2,804 |
| Firms with Tier A calls before and after ChatGPT | 93 | not yet reported |

- **Half 1 by firm:** 93 firms have Tier A calls both before and after ChatGPT, 41 before only,
  13 after only, and 100 have none.
- **Half 1 filter:** 115 calls carry parse flags, mostly unusual length; 17 have "Q&A start not
  detected".
- **Tier A ends at 2025 Q1** (5 calls that quarter, none after). 2023 Q1 is thin, with 55 calls.
- **Half 2 must be rebuilt with the fixed script.** It runs from the cache on Advik's laptop,
  with about 30–60 new pages. Steps are in `sp493/docs/ADVIK_DATA.md` → "Rebuilding half 2".

### 5. Completeness audit (half 1)

Full report: [coverage/half1_completeness_audit.md](../coverage/half1_completeness_audit.md).

- **The sitemaps look complete.** Fool's own pages for 16 firms were checked: 83 transcript links
  were listed, and all were in the cached sitemaps. Firms such as SBAC, CDNS, USB and TRV really
  have no Fool transcripts from Nov 2021 to mid-2025.
- **Every one of the 2,413 original candidate URLs is accounted for.** The 8 skipped by the window
  test are CY 2021 Q3 or earlier. All 196 "outside window" rows were checked and are correct.
- **All the problems it found are fixed** (§3, row 5). After the rebuild the totals match the
  audit's predicted totals: Tier A 1,280, Tier B about 913, missing about 2,500.
- **The Mag 7 are complete** at 133 of 133. 17 pre-ChatGPT calls still come from the unapproved
  folder `earnings_calls_pre2022_extra/`.

### 6. Analysis: is pre-ChatGPT AI talk hidden in older vocabulary?

- **Script:** `analysis_calls/10_old_vernacular.py`
- **Outputs:** `analysis_calls/out_vernacular/` (see its `SUMMARY.md`) and
  `figures_calls_extended/fig12_old_vernacular.png`
- **Data:** half-1 Tier A calls, plus the Mag 7 (punctuated sources only).

**Result.** Older AI vocabulary adds little. There are 93 unflagged sentences with specific older
terms in 474 pre-ChatGPT calls, against 1,879 that the filter already flags. Their use rose
slightly after ChatGPT, which is not what relabeling would look like. The jump holds under
broader definitions (balanced panel of 93 firms):

| Definition | Before | After | After ÷ before |
|---|---|---|---|
| Strict (filter) | 0.78% | 2.13% | 2.72 [2.05, 3.49] |
| + specific older AI terms | 0.82% | 2.18% | 2.66 |
| + broad terms (analytics, automation, …) | 1.23% | 2.55% | 2.07 |
| Core AI terms only | 0.17% | 1.37% | 8.1 |

For the Mag 7, the strict share is 6.05% → 20.79%.

**Caveat.** 78% of pre-ChatGPT S&P "AI" sentences are weak matches, mostly "model". These are
keyword results only.

**Human check prepared.** `coder_sheet_old_vernacular.csv` has 400 sentences with context. Coders
don't see which term matched; that is in `coder_sheet_key.csv`. It has not been sent yet.

### 7. Method discussion: keyword filter vs a classifier

- **How AI sentences are found now.** Regex word lists in `filter_earnings_calls.py`:
  - core terms count as AI
  - weak terms count as AI but are marked "uncertain"
  - automation and infrastructure words are counted in the denominator only

  There is no TF-IDF or machine learning in this step.
- **Assessment.** The filter is adequate for the Mag 7 but not reliable for the S&P 493. The
  before/after jump moves from 2.7× to 8× depending on whether weak matches count. The main
  problem is false alarms, not misses.
- **Recommendation (not yet decided):**
  1. Build an 800–1,000-sentence human-labeled test set, with an added tone column.
  2. Train a small classifier (FinBERT/RoBERTa) on human labels, plus LLM-assisted labels that
     have been checked against the humans.
  3. Score it only on the human labels.
  4. Keep the keyword filter as the transparent baseline, and show the headline under both.
- **Interim:** report the "core terms only" line alongside the current one.

### 8. Commits

| Commit | What |
|---|---|
| b781087 | First version of SEARCH_AND_PULL_METHOD.md |
| 37dc8ed | Date and matching fixes, safe cache writes, folder layout doc |
| 2ab8396 | Half-1 data (first build) |
| c48bbdd | Completeness-audit fixes, half-1 rebuild, audit report, half-2 rebuild steps |
| (this commit) | This log, the old-vocabulary analysis, figure 12, coder sheet |

`analysis_calls/out_vernacular/units_cache.csv.gz` (32 MB, rebuilt by the script) is gitignored.

### 9. Open items

1. **Advik rebuilds half 2** with the fixed script, then opens a PR into `main`.
2. **Re-run the old-vocabulary analysis on all 493 firms** once half 2 is rebuilt.
3. **Expand the human coder sheet:** add keyword-flagged and random sentences plus a tone column,
   then send it to Prof. Schloetzer's coders. Reply to his Oct 28 email; a draft exists.
4. **Decide on the classifier** (§7) and build the pilot once labels exist.
5. **Calibrate Tier B** against official Mag 7 transcripts of the same 2025–26 calls before
   using it.
6. **Filter gaps for Advik to decide:** Salesforce "Einstein" is missing from the named-product
   list; the weak terms are noisy for non-tech firms. Changing the filter is his call (Gate 4).
7. **Scope amendment:** `EARNINGS_CALL_SCOPE.md` §1 still says the S&P 500 is out of scope.
8. **Unapproved sources:** the Mag 7 pre-2022 extras still await approval.
