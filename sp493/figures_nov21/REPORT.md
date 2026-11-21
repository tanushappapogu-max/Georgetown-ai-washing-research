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
| 6. Validation sample v2 | Done, with a revised design (section 3) | `sp493/validation/validation_sample_v2_coding.csv` (local only), `sp493/validation/validation_sample_v2_key.csv`, `data/validation_v2_cells.csv` |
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

### Validation sample v2

900 units, seed 20261107, 369 firms (v1: 326), at most 5 units from any firm. 888 S&P 493 units and 12 Mag 7
units. Frame: 10,473 S&P 493 calls and the 106 sentence-comparable Mag 7 calls.

| Tier | Target | Achieved | pre | post_early (to 2024 Q3) | post_late (2024 Q4 on) |
|---|---|---|---|---|---|
| core | 180 | 180 | 60 | 60 | 60 |
| weak | 270 | 270 | 90 | 90 | 90 |
| borderline | 135 | 135 | 45 | 45 | 45 |
| none | 315 | 315 | 105 | 105 | 105 |

By source: official 288, Motley Fool 288, secondary 288, machine 24, Mag 7 12. Cells: 3 periods x 5 source strata
x 4 tiers = 60; every cell is filled (`data/validation_v2_cells.csv`).

Left out of the frame before drawing: 1,008,667 units under 6 words and 233,899 call-logistics lines (both in the
"none" tier only), 22,070 vendor or legal boilerplate units and 4,357 units with a broken character. **143 of the
boilerplate units are flagged as AI by the filter** (mostly a vendor disclaimer containing the word "model"): a
known false-positive source that this sample does not test.

## 3. Discrepancies and their causes

1. **The v1 validation key is stale.** `sample_key.csv` was drawn on Nov 9. The Nov 10-11 changes to
   `run_measure.py` renumbered units: 829 of its 900 ids still point at the sampled sentence, 70 point at a
   different one and 1 is out of range. `SAMPLE_PREREQUISITE.md` says a rebuild must reproduce the key exactly;
   it cannot, on any machine.
2. **v2 design differs from v1 and from the prompt's 32 cells.** Decided 2026-11-21: a third of each tier per
   period (pre / post_early / post_late) instead of half pre and half post; the Mag 7 as its own 12-unit stratum,
   about its share of calls; 24 machine-transcript units instead of about 150; 1 unit per firm per cell and 5 per
   firm overall; boilerplate, call logistics and broken-character units out of the frame; tone is a required
   column for sentences coded as AI. The 5-per-firm cap makes weights approximate for the firms that reach it.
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

## 4. Assumptions and definition conflicts

- **Onset rule.** The draft says "on at least half of its later calls". The code counts the onset call itself
  in that half (`hit[k:].mean() >= 0.5`). Code kept; wording in the script docstring and Table A1 follows the code.
- **Lag end point.** The lag runs from the crossing to the middle of the last four quarters, and a crossing
  must hold for the next two quarters. Both are from the Nov 13 code and are not in the draft's definition.
- **Amazon.** Amazon's 19 transcripts are Whisper units, not sentences, which is why Table 1 left it out. Its
  shares are computed on those units and are not strictly comparable to the other six.
- **Mag 7 in the sample frame.** The 106 sentence-comparable calls only (no Amazon, no caption segments), as
  one stratum.
- **Time codes.** A leading "hh:mm:ss" from the transcript page is removed from the text coders see.
- **Coding sheet.** Column order is `sample_id, preceding_sentence, sentence, following_sentence, about_AI,
  tone, coder, notes` (context before the sentence). No firm column. `build_sample_v2.py --collect` converts two
  returned sheets into the layout `score.py` reads.
- **Key dates.** Some key rows have no call date because the ledger has none for those calls.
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
- **Validation sample v2:** 900 units; 180 core / 270 weak / 135 borderline / 315 none; 300 per period (pre,
  2022 Q4 - 2024 Q3, 2024 Q4 - 2026 Q2); 60 cells; 369 firms; 12 Mag 7 units; seed 20261107.
