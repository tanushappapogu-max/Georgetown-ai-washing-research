# figures_nov21 report (2026-11-21)

## 1. Branch, commits, filter check

- Branch `diffusion-nov21`, off `main` at `72b350eb`. The prompt expected `11dedcd5`; `main` has moved on since
  (bucket appendix, Nov 18 deck, meeting notes, merge of `graphs-nov13`). Nothing pushed or merged.
- Commits: `b7c631ba` (figures, tables, lags), `7cd54f1a` (validation sample v2, coding guide), plus the commit
  that adds this report.
- `filter_earnings_calls.py` SHA-256 before and after: `3a9b355c5877e5a665d96bf2881364f95643978978a5438e87a16995e8508dd0`.
  Unchanged.
- The "exploratory" scripts were already on `main`: `sp493/figures_nov13/make_figures.py` holds the onset, wave
  and lag logic and runs on the current `call_measures.csv`. `figures_nov21/make_figures.py` imports those
  functions instead of copying them, and adds the tables, bootstrap intervals and comparisons.

## 2. Status by task

| Task | Status | Outputs |
|---|---|---|
| 1. Waves (Table 7) | Done | `data/01_firm_onsets.csv`, `data/table7_waves.csv`, `data/table7_firms_changed_vs_nov13.csv`, `01_two_waves.png` |
| 2. Lags (Figure 11) | Done, with CIs | `data/02_lags.json`, `data/02_series.csv`, `02_ripple.png` |
| 3. Table A1 | Done | `data/tableA1_firms_by_wave.csv`, `data/tableA1_firms_by_wave.md` |
| 4. Amazon / Mag 7 Table 1 | Done, with a caveat (section 4) | `data/table1_mag7_core_share.csv` |
| 5. Mag 7 headline on core terms | Done | `fig1_headline_ai_talk_core.png`, `data/fig1_headline_series.csv` |
| 6. Validation sample v2 | **Partly done: provisional draw** (section 3) | `sp493/validation/validation_sample_v2_coding.csv` (local only), `sp493/validation/validation_sample_v2_key.csv`, `data/validation_v2_cells.csv` |
| 7. Scripts and one command | Done | `sp493/figures_nov21/make_figures.py`, `sp493/validation/build_sample_v2.py`, `README.md` |

### Table 7: firms per wave (new = Nov 13 in every cell)

| Wave | Onset window | Firms | Tech | Non-tech | Nov 13 |
|---|---|---|---|---|---|
| Before ChatGPT | before 2022 Q4 | 72 | 39 | 33 | 72 (39/33) |
| First wave | 2022 Q4 to 2023 Q2 | 62 | 22 | 40 | 62 (22/40) |
| Between waves | 2023 Q3 to 2024 Q3 | 53 | 3 | 50 | 53 (3/50) |
| Second wave | 2024 Q4 to 2026 Q2 | 134 | 5 | 129 | 134 (5/129) |
| Not yet | no onset | 166 | 3 | 163 | 166 (3/163) |
| Total | | 487 | 72 | 415 | 487 |

No firm changed onset quarter or wave. 10,491 measured calls, 487 firms.

### Lags

| Pair | Follower last-4Q level | Leader first at that level | Lag (years) | 95% CI | Nov 13 |
|---|---|---|---|---|---|
| Mag 7 -> S&P 493 tech | 7.63% | 2022 Q4 | 3.17 | 2.56 to 3.36 | 3.17 (level 7.61%) |
| S&P 493 tech -> non-tech | 1.30% | 2023 Q1 (see section 3) | 3.10 | 3.01 to 3.18 | 3.10 (level 1.30%) |

Firm-cluster bootstrap, 1,000 draws, seed 20261107, firms resampled within each group. 997 of the 1,000 Mag 7
draws had a crossing; all 1,000 tech draws did. The Mag 7 interval rests on 6 firms.

### Table 1: Mag 7 core AI share, calendar-quarter rule

| Row | Calls before | Core share before | Calls after | Core share after |
|---|---|---|---|---|
| Mag 7, sentence-comparable calls (draft row) | 23 | 4.00% | 83 | 15.32% |
| Amazon | 4 | 0.14% | 15 | 11.45% |
| Mag 7, all 133 calls | 28 | 3.36% | 105 | 14.56% |

The draft's 4.00% (23 calls) -> 15.32% (83 calls) is confirmed. The CSV has every firm.

### Validation sample v2 (provisional)

900 units, seed 20261107, 321 firms (v1: 326). 776 S&P 493 units and 124 Mag 7 units. 436 pre, 464 post.

| Tier | Target | Achieved | pre: official / machine / fool / secondary | post: official / machine / fool / secondary |
|---|---|---|---|---|
| core | 180 | 180 | 26 / 6 / 26 / 26 | 26 / 20 / 25 / 25 |
| weak | 270 | 270 | 39 / 15 / 39 / 38 | 38 / 25 / 38 / 38 |
| borderline | 135 | 135 | 17 / 17 / 17 / 17 | 17 / 17 / 17 / 16 |
| none | 315 | 315 | 44 / 21 / 44 / 44 | 44 / 30 / 44 / 44 |

## 3. Discrepancies and their causes

1. **The v1 validation key is stale.** `sample_key.csv` was drawn on Nov 9. The Nov 10-11 changes to
   `run_measure.py` renumbered units: 829 of its 900 ids still point at the sampled sentence, 70 point at a
   different one and 1 is out of range. `SAMPLE_PREREQUISITE.md` says a rebuild must reproduce the key exactly;
   it cannot, on any machine.
2. **The v2 draw is provisional.** 18 transcripts are not on Advik's laptop: CMI 2021 Q4, VMRK 2023 Q1 to
   2026 Q1 (13), VST 2025 Q4, WST 2023 Q3, ZBRA 2025 Q2 and Q4. The frame is 10,473 S&P 493 calls with units,
   not 10,491. For the other 10,491 calls the rebuilt counts match the committed `call_measures.csv` on every
   row. Rerun `build_sample_v2.py` after restoring those files (or on Tanush's machine) before sending the sheet.
3. **"10,491 calls" hides 18 parse failures.** `call_measures.csv` has 10,509 rows; all 18 Bio-Techne (TECH)
   calls parse to zero units and are dropped everywhere. Bio-Techne is therefore missing from the 487 firms.
   Not fixed here.
4. **Lag levels differ from Nov 13 in the second decimal** (tech 7.63% vs 7.61%, non-tech 1.301% vs 1.296%).
   The quarterly series in `figures_nov13/data/02_series.csv` differ from today's by at most 0.03 points, so
   that file was made from a slightly different `call_measures.csv` than the committed one. Which version is
   not determined. Lags and wave counts are unaffected.
5. **"Tech at that level in 2022 Q4."** S&P 493 tech is at 1.19% in 2022 Q4 and 3.18% in 2023 Q1; the non-tech
   level is 1.30%. The interpolated crossing is 0.09 of a quarter after 2022 Q4, so the first quarter at or above
   the level is 2023 Q1. "Around the 2022 Q4 calls" is accurate; "in 2022 Q4" is slightly early.
6. **Fonts.** The Nov 13 figures use Inter, which is not installed on this machine. `01_two_waves.png` and
   `02_ripple.png` fell back to DejaVu Sans, so some labels are wider and the left label "Wave 1" and the
   footnote are clipped. The data are identical. Rerun on a machine with Inter for publication copies.
7. **Sample firm count** fell from 326 to 321 because the Mag 7 take 124 units that S&P 493 firms held before,
   mostly in the machine-transcript cells.

## 4. Assumptions and definition conflicts

- **Onset rule.** The draft says "on at least half of its later calls". The code counts the onset call itself
  in that half (`hit[k:].mean() >= 0.5`). Code kept; wording in the script docstring and Table A1 follows the code.
- **Lag end point.** The lag runs from the crossing to the middle of the last four quarters, and a crossing
  must hold for the next two quarters. Both are from the Nov 13 code and are not in the draft's definition.
- **Amazon.** Amazon's 19 transcripts are Whisper units, not sentences, which is why Table 1 left it out. Its
  shares are computed on those units and are not strictly comparable to the other six.
- **Mag 7 in the sample frame.** All 133 calls are in, including Amazon's Whisper units and caption segments.
  Source tiers: official IR transcripts -> official, Motley Fool -> fool, YouTube captions and Whisper -> machine.
- **Coding sheet.** Column order is `sample_id, preceding_sentence, sentence, following_sentence, about_AI,
  tone, coder, notes` (context before the sentence). No firm column. `build_sample_v2.py --collect` converts two
  returned sheets into the layout `score.py` reads.
- **Key dates.** 82 of 900 key rows have no call date because the ledger has none for those calls.
- **Headline figure.** The annotations (4%, 15%) are means of quarterly means over the six-firm panel; Table 1
  uses means of calls (4.00%, 15.32%).
- **One existing test fails before and after this work:** `test_check_tokenizer` (the tokenizer subprocess).

## 5. Numbers for the paper

- **Table 7:** before ChatGPT 72 (39 tech / 33 non-tech); first wave 62 (22 / 40); between waves 53 (3 / 50);
  second wave 134 (5 / 129); not yet 166 (3 / 163); total 487 (72 / 415).
- **Lags:** Mag 7 -> S&P 493 tech 3.2 years (95% CI 2.6 to 3.4; tech last-4Q level 7.6%). S&P 493 tech ->
  non-tech 3.1 years (95% CI 3.0 to 3.2; non-tech level 1.3%).
- **Table 1:** Mag 7 4.00% (23 calls) -> 15.32% (83 calls). Amazon 0.14% (4 calls) -> 11.45% (15 calls), on
  Whisper units.
- **Validation sample v2 (provisional):** 900 units; 180 core / 270 weak / 135 borderline / 315 none; 32 cells;
  321 firms; 124 Mag 7 units; seed 20261107.
