# Fig 5. Transcript source mix by quarter

![[fig_e_source_mix.png]]

**Takeaway.** Motley Fool supplies 65.4% of pre-ChatGPT calls (2,145 of 3,281) and stops after 2025 Q1; ROIC and MarketBeat together supply 61.4% of post-ChatGPT calls (4,417 of 7,189). Source and period therefore move together, which is why the pre/post result is also reported within each source.

## Numbers

Measured calls by source and quarter:

| Quarter | Motley Fool | ROIC | MarketBeat | Other secondary | Official company text | Machine (official audio) | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021 Q1 | 419 | 19 | 11 | 4 | 17 | 0 | 470 |
| 2021 Q2 | 429 | 17 | 11 | 4 | 12 | 0 | 473 |
| 2021 Q3 | 433 | 14 | 9 | 3 | 13 | 0 | 472 |
| 2021 Q4 | 241 | 101 | 84 | 11 | 29 | 2 | 468 |
| 2022 Q1 | 220 | 108 | 95 | 11 | 34 | 4 | 472 |
| 2022 Q2 | 239 | 102 | 91 | 8 | 29 | 2 | 471 |
| 2022 Q3 | 172 | 134 | 114 | 10 | 38 | 3 | 471 |
| 2022 Q4 | 169 | 133 | 115 | 12 | 41 | 2 | 472 |
| 2023 Q1 | 110 | 149 | 138 | 15 | 59 | 2 | 473 |
| 2023 Q2 | 169 | 128 | 113 | 11 | 49 | 3 | 473 |
| 2023 Q3 | 170 | 130 | 114 | 10 | 47 | 2 | 473 |
| 2023 Q4 | 171 | 134 | 112 | 11 | 47 | 2 | 477 |
| 2024 Q1 | 167 | 131 | 116 | 12 | 51 | 2 | 479 |
| 2024 Q2 | 168 | 132 | 117 | 10 | 51 | 3 | 481 |
| 2024 Q3 | 187 | 126 | 111 | 9 | 45 | 2 | 480 |
| 2024 Q4 | 188 | 123 | 111 | 9 | 47 | 2 | 480 |
| 2025 Q1 | 9 | 181 | 173 | 19 | 97 | 3 | 482 |
| 2025 Q2 | 0 | 191 | 175 | 16 | 97 | 1 | 480 |
| 2025 Q3 | 0 | 187 | 177 | 17 | 100 | 2 | 483 |
| 2025 Q4 | 0 | 189 | 177 | 17 | 94 | 1 | 478 |
| 2026 Q1 | 0 | 190 | 172 | 16 | 99 | 3 | 480 |
| 2026 Q2 | 0 | 188 | 179 | 15 | 96 | 4 | 482 |
| **All** | 3,661 | 2,807 | 2,515 | 250 | 1,192 | 45 | 10,470 |

Before vs after ChatGPT (calls and share of the period's calls):

| Source | Pre calls | Pre % | Post calls | Post % |
|---|---:|---:|---:|---:|
| Motley Fool | 2,145 | 65.4% | 1,516 | 21.1% |
| ROIC | 494 | 15.1% | 2,313 | 32.2% |
| MarketBeat | 411 | 12.5% | 2,104 | 29.3% |
| Other secondary | 49 | 1.5% | 201 | 2.8% |
| Official company text | 171 | 5.2% | 1,021 | 14.2% |
| Machine (official audio) | 11 | 0.3% | 34 | 0.5% |
| **All** | 3,281 | 100% | 7,189 | 100% |

Core share within each source, before to after ChatGPT (from `summary_pre_post.csv`): Fool 0.142% to 1.263%; secondary 0.125% to 1.285%; official 0.092% to 1.667%; machine 0.036% to 0.726%. The change is positive in all four; the machine tier (7 firms) is the only one whose interval includes zero.

## Reading notes
- Counts are the 10,470 measured calls. The corpus has 10,488 complete transcripts; the 18 not shown are Bio-Techne ROIC files that parse to zero units, so ROIC is 2,807 here and 2,825 in corpus counts.
- "Other secondary" is stockanalysis.com (125) plus other open sites (125).
- 251 MarketBeat files are read by the caption parser and 94 of them lose more than half their text. They are in every figure in this vault.

Made by `sp493/analysis_full/meeting_figures.py` from `call_measures.csv` (`source_tier`, `secondary_site`). Table file: `assets/fig_e_source_mix.csv`.

Back to [[Home]]. [[Fig 1 - Core AI share by quarter]] · [[Fig 2 - Firms with a core AI sentence]] · [[Fig 3 - Generative vs agent vocabulary]] · [[Fig 4 - Core share by sector]]
