# Fig 5. Transcript source mix by quarter

![[fig_e_source_mix.png]]

**Takeaway.** Motley Fool supplies 65.3% of pre-ChatGPT calls (2,145 of 3,283) and stops after 2025 Q1; ROIC and MarketBeat together supply 61.5% of post-ChatGPT calls (4,433 of 7,208). Source and period therefore move together, which is why the pre/post result is also reported within each source.

## Numbers

Measured calls by source and quarter:

| Quarter | Motley Fool | ROIC | MarketBeat | Other secondary | Official company text | Machine (official audio) | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 419 | 19 | 11 | 4 | 17 | 0 | 470 |
| 2021 Q2 | 429 | 17 | 11 | 4 | 12 | 0 | 473 |
| 2021 Q3 | 433 | 14 | 9 | 3 | 13 | 0 | 472 |
| 2021 Q4 | 241 | 101 | 84 | 12 | 29 | 2 | 469 |
| 2022 Q1 | 220 | 108 | 95 | 11 | 34 | 4 | 472 |
| 2022 Q2 | 239 | 103 | 91 | 8 | 29 | 2 | 472 |
| 2022 Q3 | 172 | 134 | 114 | 10 | 38 | 3 | 471 |
| 2022 Q4 | 169 | 133 | 115 | 12 | 41 | 2 | 472 |
| 2023 Q1 | 110 | 150 | 138 | 15 | 59 | 2 | 474 |
| 2023 Q2 | 169 | 129 | 113 | 11 | 49 | 3 | 474 |
| 2023 Q3 | 170 | 131 | 114 | 11 | 48 | 2 | 476 |
| 2023 Q4 | 171 | 135 | 112 | 11 | 47 | 2 | 478 |
| 2024 Q1 | 167 | 132 | 116 | 12 | 51 | 2 | 480 |
| 2024 Q2 | 168 | 133 | 117 | 10 | 51 | 3 | 482 |
| 2024 Q3 | 187 | 127 | 112 | 9 | 45 | 2 | 482 |
| 2024 Q4 | 188 | 124 | 111 | 9 | 47 | 2 | 481 |
| 2025 Q1 | 9 | 182 | 173 | 19 | 97 | 3 | 483 |
| 2025 Q2 | 0 | 193 | 175 | 16 | 97 | 1 | 482 |
| 2025 Q3 | 0 | 188 | 177 | 17 | 100 | 2 | 484 |
| 2025 Q4 | 0 | 191 | 177 | 18 | 94 | 1 | 481 |
| 2026 Q1 | 0 | 191 | 172 | 16 | 99 | 3 | 481 |
| 2026 Q2 | 0 | 188 | 179 | 15 | 96 | 4 | 482 |
| **All** | 3,661 | 2,823 | 2,516 | 253 | 1,193 | 45 | 10,491 |

Before vs after ChatGPT (calls and share of the period's calls):

| Source | Pre calls | Pre % | Post calls | Post % |
|---|---:|---:|---:|---:|
| Motley Fool | 2,145 | 65.3% | 1,516 | 21.0% |
| ROIC | 495 | 15.1% | 2,328 | 32.3% |
| MarketBeat | 411 | 12.5% | 2,105 | 29.2% |
| Other secondary | 50 | 1.5% | 203 | 2.8% |
| Official company text | 171 | 5.2% | 1,022 | 14.2% |
| Machine (official audio) | 11 | 0.3% | 34 | 0.5% |
| **All** | 3,283 | 100% | 7,208 | 100% |

Core share within each source, before to after ChatGPT (from `summary_pre_post.csv`): fool 0.142% to 1.264%; secondary 0.125% to 1.285%; official 0.092% to 1.670%; machine 0.036% to 0.726%. The change is positive in all four; the machine tier (7 firms) is the only one whose interval includes zero.

## Reading notes
- Counts are the 10,491 measured calls. The corpus has 10,509 complete transcripts; the 18 not shown are Bio-Techne ROIC files that parse to zero units, so ROIC is 2,823 here and 2,841 in corpus counts.
- "Other secondary" is stockanalysis.com (128) plus other open sites (125).
- In the Nov 10 audit, 251 MarketBeat files were read by the caption parser and 94 of them lost more than half their text. They are in every figure in this vault.

Made by `sp493/analysis_full/meeting_figures.py` from `call_measures.csv` (`source_tier`, `secondary_site`). Table file: `assets/fig_e_source_mix.csv`.

Back to [[Home]]. [[Fig 1 - Core AI share by quarter]] · [[Fig 2 - Firms with a core AI sentence]] · [[Fig 3 - Generative vs agent vocabulary]] · [[Fig 4 - Core share by sector]]
