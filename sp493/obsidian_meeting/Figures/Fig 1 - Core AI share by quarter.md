# Fig 1. Core AI share by quarter, tech vs non-tech

![[fig_a_core_share_by_quarter.png]]

**Takeaway.** The share of sentences with a core AI term rose from 0.471% to 5.281% in tech firms (11.21x) and from 0.076% to 0.647% in non-tech firms (8.51x), comparing calls before and after 2022-11-30. Both lines step up in early 2023, stay roughly flat through 2024, rise again from 2025 Q2, and are slightly lower in 2026 Q2 than in 2026 Q1.

## Numbers

Before vs after ChatGPT (mean of call-level core share, %; firm-bootstrap 95% CI, 1,000 draws, seed 20261107):

| Group | Firms | Calls pre / post | Pre % [CI] | Post % [CI] | Change, points [CI] | Ratio |
|---|---:|---:|---:|---:|---:|---:|
| S&P 493 all | 487 | 3,281 / 7,189 | 0.1341 [0.1031, 0.1672] | 1.3319 [1.1381, 1.5415] | 1.1977 [1.0191, 1.3871] | 9.93 |
| Tech (Information Technology) | 72 | 483 / 1,063 | 0.4711 [0.3319, 0.6401] | 5.2813 [4.4709, 6.1312] | 4.8102 [4.0822, 5.6246] | 11.21 |
| S&P 493 non-tech | 415 | 2,798 / 6,126 | 0.0759 [0.0602, 0.0928] | 0.6465 [0.5555, 0.7379] | 0.5706 [0.4844, 0.6583] | 8.51 |

By quarter (mean of call-level core share, %):

| Quarter | Tech calls | Tech core % | Non-tech calls | Non-tech core % | All calls | All core % |
|---|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 70 | 0.5207 | 400 | 0.1013 | 470 | 0.1638 |
| 2021 Q2 | 70 | 0.4762 | 403 | 0.0734 | 473 | 0.1331 |
| 2021 Q3 | 70 | 0.4336 | 402 | 0.0653 | 472 | 0.1199 |
| 2021 Q4 | 70 | 0.4762 | 398 | 0.0808 | 468 | 0.1399 |
| 2022 Q1 | 70 | 0.4917 | 402 | 0.0701 | 472 | 0.1327 |
| 2022 Q2 | 70 | 0.528 | 401 | 0.0579 | 471 | 0.1278 |
| 2022 Q3 | 69 | 0.3606 | 402 | 0.0822 | 471 | 0.123 |
| 2022 Q4 | 70 | 1.1926 | 402 | 0.119 | 472 | 0.2783 |
| 2023 Q1 | 70 | 3.1774 | 403 | 0.2609 | 473 | 0.6926 |
| 2023 Q2 | 70 | 5.0414 | 403 | 0.4278 | 473 | 1.1106 |
| 2023 Q3 | 69 | 3.9666 | 404 | 0.3163 | 473 | 0.8488 |
| 2023 Q4 | 70 | 4.1176 | 407 | 0.4206 | 477 | 0.9632 |
| 2024 Q1 | 70 | 5.1923 | 409 | 0.4762 | 479 | 1.1654 |
| 2024 Q2 | 70 | 5.1249 | 411 | 0.4426 | 481 | 1.1241 |
| 2024 Q3 | 70 | 4.7207 | 410 | 0.4365 | 480 | 1.0613 |
| 2024 Q4 | 70 | 5.1467 | 410 | 0.5448 | 480 | 1.216 |
| 2025 Q1 | 71 | 4.8596 | 411 | 0.3843 | 482 | 1.0435 |
| 2025 Q2 | 70 | 6.4178 | 410 | 0.6892 | 480 | 1.5246 |
| 2025 Q3 | 72 | 7.1726 | 411 | 0.9959 | 483 | 1.9166 |
| 2025 Q4 | 71 | 7.2378 | 407 | 1.2575 | 478 | 2.1458 |
| 2026 Q1 | 72 | 8.0346 | 408 | 1.5389 | 480 | 2.5133 |
| 2026 Q2 | 72 | 7.9878 | 410 | 1.3833 | 482 | 2.3699 |

## Reading notes
- The x axis is the calendar quarter the call reports on. Calls for 2022 Q3 are held in October and November 2022 (455 of 471 are before 2022-11-30); every call for 2022 Q4 is after it. The dashed line sits between those two quarters.
- "Tech" is GICS Information Technology (72 firms). "Non-tech" is the other ten sectors (415 firms).
- Core terms only. Weak-only matches (bare "model", "agent", "algorithm") are not counted here.
- Non-tech pre-ChatGPT quarters range from 0.058% to 0.101%: under one core sentence per call.

Made by `sp493/analysis_full/meeting_figures.py` from `call_measures.csv` (10,470 measured calls, 487 firms). Table file: `assets/fig_a_core_share_by_quarter.csv`.

Back to [[Home]]. [[Fig 2 - Firms with a core AI sentence]] · [[Fig 3 - Generative vs agent vocabulary]] · [[Fig 4 - Core share by sector]] · [[Fig 5 - Source mix by quarter]]
