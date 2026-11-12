# Fig 1. Core AI share by quarter, tech vs non-tech

![[fig_a_core_share_by_quarter.png]]

**Takeaway.** The share of sentences with a core AI term rose from 0.471% to 5.278% in tech firms (11.2x) and from 0.076% to 0.647% in non-tech firms (8.53x), comparing calls before and after 2022-11-30. Both lines step up in early 2023, stay roughly flat through 2024, rise again from 2025 Q2, and are slightly lower in 2026 Q2 than in 2026 Q1.

## Numbers

Before vs after ChatGPT (mean of call-level core share, %; firm-bootstrap 95% CI, 1,000 draws, seed 20261107):

| Group | Firms | Calls pre / post | Pre % [CI] | Post % [CI] | Change, points [CI] | Ratio |
|---|---:|---:|---:|---:|---:|---:|
| S&P 493 all | 487 | 3,283 / 7,208 | 0.1340 [0.1031, 0.1670] | 1.3322 [1.1385, 1.5415] | 1.1981 [1.0188, 1.3861] | 9.94 |
| Tech (Information Technology) | 72 | 483 / 1,066 | 0.4711 [0.3319, 0.6401] | 5.2783 [4.4695, 6.1310] | 4.8072 [4.0822, 5.6145] | 11.2 |
| S&P 493 non-tech | 415 | 2,800 / 6,142 | 0.0759 [0.0602, 0.0927] | 0.6473 [0.5570, 0.7379] | 0.5714 [0.4862, 0.6597] | 8.53 |

By quarter (mean of call-level core share, %):

| Quarter | Tech calls | Tech core % | Non-tech calls | Non-tech core % | All calls | All core % |
|---|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 70 | 0.5207 | 400 | 0.1013 | 470 | 0.1638 |
| 2021 Q2 | 70 | 0.4762 | 403 | 0.0734 | 473 | 0.1331 |
| 2021 Q3 | 70 | 0.4336 | 402 | 0.0653 | 472 | 0.1199 |
| 2021 Q4 | 70 | 0.4762 | 399 | 0.0806 | 469 | 0.1396 |
| 2022 Q1 | 70 | 0.4917 | 402 | 0.0701 | 472 | 0.1327 |
| 2022 Q2 | 70 | 0.528 | 402 | 0.0578 | 472 | 0.1275 |
| 2022 Q3 | 69 | 0.3606 | 402 | 0.0822 | 471 | 0.123 |
| 2022 Q4 | 70 | 1.1926 | 402 | 0.119 | 472 | 0.2783 |
| 2023 Q1 | 70 | 3.1774 | 404 | 0.2603 | 474 | 0.6911 |
| 2023 Q2 | 70 | 5.0414 | 404 | 0.4272 | 474 | 1.1086 |
| 2023 Q3 | 70 | 3.9849 | 406 | 0.316 | 476 | 0.8555 |
| 2023 Q4 | 70 | 4.1176 | 408 | 0.4196 | 478 | 0.9612 |
| 2024 Q1 | 70 | 5.1923 | 410 | 0.4781 | 480 | 1.1656 |
| 2024 Q2 | 70 | 5.1249 | 412 | 0.442 | 482 | 1.1221 |
| 2024 Q3 | 70 | 4.7207 | 412 | 0.44 | 482 | 1.0617 |
| 2024 Q4 | 70 | 5.1467 | 411 | 0.5435 | 481 | 1.2134 |
| 2025 Q1 | 71 | 4.8596 | 412 | 0.3837 | 483 | 1.0417 |
| 2025 Q2 | 71 | 6.3416 | 411 | 0.6941 | 482 | 1.526 |
| 2025 Q3 | 72 | 7.1726 | 412 | 0.9996 | 484 | 1.9179 |
| 2025 Q4 | 72 | 7.2267 | 409 | 1.2582 | 481 | 2.1516 |
| 2026 Q1 | 72 | 8.0346 | 409 | 1.5409 | 481 | 2.5129 |
| 2026 Q2 | 72 | 7.9878 | 410 | 1.3833 | 482 | 2.3699 |

## Reading notes
- The x axis is the calendar quarter the call reports on. Calls for 2022 Q3 are held in October and November 2022 (455 of 471 are before 2022-11-30); every call for 2022 Q4 is after it. The dashed line sits between those two quarters.
- "Tech" is GICS Information Technology (72 firms). "Non-tech" is the other ten sectors (415 firms).
- Core terms only. Weak-only matches (bare "model", "agent", "algorithm") are not counted here.
- Non-tech pre-ChatGPT quarters range from 0.058% to 0.101%: under one core sentence per call.

Made by `sp493/analysis_full/meeting_figures.py` from `call_measures.csv` (10,491 measured calls, 487 firms). Table file: `assets/fig_a_core_share_by_quarter.csv`.

Back to [[Home]]. [[Fig 2 - Firms with a core AI sentence]] · [[Fig 3 - Generative vs agent vocabulary]] · [[Fig 4 - Core share by sector]] · [[Fig 5 - Source mix by quarter]]
