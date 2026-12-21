# Dec 20 checks: is the AI washing result in the data, or did we put it there?

Four charts that go with [`../figures_dec20/HOW_WE_AVOIDED_BIAS.md`](../figures_dec20/HOW_WE_AVOIDED_BIAS.md).
All four are in `SP493_checks_Dec20.pdf`. The numbers behind each one are in `data/`. Rebuild them with
`python3 sp493/figures_dec20_checks/make_figures.py` (chart 04 needs the git-ignored blind tone sheets).

| Chart | What it shows |
|---|---|
| `01_locked_before_results` | The firm list, the hand-coding sample, Prof. Schloetzer's 900 codes and the test plan were all committed before the first model result (Dec 11). The second model and the promise measure came after it, and the chart says so. |
| `02_timed_to_chatgpt` | The promise share, quarter by quarter. It is flat around 44% for 7 quarters, then steps up to about 50% at ChatGPT and stays there (raw model). |
| `03_every_sector` | All 11 sectors move toward promises after ChatGPT. For 5 of them the 95% range clears zero (raw model). |
| `04_blind_check` | Coding blind, Advik agrees with Prof. Schloetzer on tone at kappa 0.69, against the model's 0.61 on the same 44 sentences. The gap could be zero. |

Every number comes from the model and the hand codes; no sentence text appears anywhere.
