# Fig 4. Core AI share by GICS sector, before vs after ChatGPT

![[fig_d_core_share_by_sector.png]]

**Takeaway.** Core AI share rose in all 11 sectors, by 5.7x (Health Care) to 18.0x (Real Estate), and in no sector does the 95% interval for the pre-ChatGPT mean overlap the interval for the post mean. Information Technology is far above the rest after ChatGPT (5.28%); the next two are Communication Services (1.32%) and Financials (1.15%).

## Numbers

Mean of call-level core share, %. Intervals are firm-bootstrap 95% CIs (firms resampled with replacement, 1,000 draws, seed 20261107, percentile interval).

| Sector | Firms | Calls pre / post | Pre % | Pre CI | Post % | Post CI | Change, points | Change CI | Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [[Information Technology]] | 72 | 483 / 1,066 | 0.4711 | 0.3319 to 0.6401 | 5.2783 | 4.4695 to 6.1310 | 4.8072 | 4.0822 to 5.6145 | 11.2 |
| [[Communication Services]] | 17 | 98 / 235 | 0.1285 | 0.0136 to 0.3559 | 1.3208 | 0.8260 to 1.8915 | 1.1923 | 0.6771 to 1.7676 | 10.28 |
| [[Financials]] | 75 | 516 / 1,123 | 0.1656 | 0.1046 to 0.2344 | 1.1482 | 0.9432 to 1.3743 | 0.9826 | 0.7857 to 1.1976 | 6.93 |
| [[Real Estate]] | 30 | 210 / 448 | 0.0419 | 0.0117 to 0.0827 | 0.7560 | 0.3950 to 1.2085 | 0.7141 | 0.3626 to 1.1613 | 18.04 |
| [[Consumer Discretionary]] | 44 | 306 / 662 | 0.0657 | 0.0381 to 0.0963 | 0.7368 | 0.4138 to 1.1442 | 0.6711 | 0.3576 to 1.0714 | 11.22 |
| [[Industrials]] | 81 | 545 / 1,193 | 0.0650 | 0.0439 to 0.0910 | 0.6034 | 0.4167 to 0.8198 | 0.5384 | 0.3497 to 0.7466 | 9.28 |
| [[Health Care]] | 60 | 400 / 880 | 0.0895 | 0.0626 to 0.1218 | 0.5131 | 0.3451 to 0.7303 | 0.4235 | 0.2615 to 0.6295 | 5.73 |
| [[Energy]] | 21 | 146 / 313 | 0.0263 | 0.0052 to 0.0603 | 0.3771 | 0.2110 to 0.6277 | 0.3508 | 0.2046 to 0.5695 | 14.34 |
| [[Consumer Staples]] | 33 | 217 / 493 | 0.0260 | 0.0127 to 0.0417 | 0.2369 | 0.1401 to 0.3449 | 0.2109 | 0.1215 to 0.3090 | 9.13 |
| [[Utilities]] | 30 | 204 / 445 | 0.0134 | 0.0048 to 0.0236 | 0.2013 | 0.1434 to 0.2699 | 0.1879 | 0.1332 to 0.2522 | 15.07 |
| [[Materials]] | 24 | 158 / 350 | 0.0135 | 0.0027 to 0.0287 | 0.1531 | 0.0900 to 0.2296 | 0.1396 | 0.0759 to 0.2167 | 11.36 |
| S&P 493 all | 487 | 3,283 / 7,208 | 0.1340 | 0.1031 to 0.1670 | 1.3322 | 1.1385 to 1.5415 | 1.1981 | 1.0188 to 1.3861 | 9.94 |
| S&P 493 non-tech | 415 | 2,800 / 6,142 | 0.0759 | 0.0602 to 0.0927 | 0.6473 | 0.5570 to 0.7379 | 0.5714 | 0.4862 to 0.6597 | 8.53 |

## Reading notes
- The intervals for the change reproduce `brief_numbers.json` exactly (same resampling and seed). The intervals for the pre and post means are new: they come from the same 1,000 resamples and exist only in this script.
- Financials has the highest non-tech pre-ChatGPT level (0.166%). Part of that is "NIM": in the Nov 10 audit (10,470-call version) 358 of the 2,316 pre-ChatGPT core sentences across all sectors were that match, concentrated in banks.
- The x axis is a log scale, so equal distances are equal ratios.
- Sectors are GICS as of the 2026 constituent list.

Made by `sp493/analysis_full/meeting_figures.py` from `call_measures.csv`. Table file: `assets/fig_d_core_share_by_sector.csv`.

Back to [[Home]]. [[Fig 1 - Core AI share by quarter]] · [[Fig 2 - Firms with a core AI sentence]] · [[Fig 3 - Generative vs agent vocabulary]] · [[Fig 5 - Source mix by quarter]]
