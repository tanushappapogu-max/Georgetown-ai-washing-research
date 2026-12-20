# Charts for Prof. Schloetzer (Dec 20, 2026)

Three things: the AI washing evidence, how AI talk spread across sectors, and how our trained model does against
the rule-based review it replaced. Same look as the Dec 13 and Dec 17 charts.

| Chart | What it shows |
|---|---|
| `01_talk_vs_substance` | Per call, AI talk grew 7.2× after ChatGPT; upbeat talk about plans grew 7.0×, about things already done 5.5×. Firms making an upbeat AI promise: 163 before, 417 after. (Dec 17 chart 03.) |
| `02_same_firms_shift` | The same 200 firms before vs after: 74% moved their upbeat AI talk toward promises; average shift +6.4 pts (95% +4.7 to +8.3, firms resampled; raw model). |
| `03_every_measure` | The promise share of upbeat AI talk rises after ChatGPT under every measure: your strict codes, our hand codes, the corrected model, tech and non-tech. None is significant on its own yet. (Dec 17 chart 05.) |
| `04_sector_diffusion` | Share of each sector's calls where AI is a talking point (5+ AI sentences), by quarter. Before ChatGPT mostly tech (38% of IT calls, under 10% elsewhere); after, every sector rose (all firms 10% to 37%). |
| `05_rules_vs_trained` | Rule-based review vs our model after training, against hand codes (F1). About AI: 0.89 vs 0.92 (no clear difference). Tone: 0.50 vs 0.62 (model better, +0.04 to +0.19). Done vs planned: 0.53 vs 0.50 on the 28% of sentences the rules can label at all (no clear difference); the model labels every sentence. |

`SP493_figures_Dec20.pdf` has all five. `data/` holds the numbers behind each chart; no sentence text.

Rebuild (repo root): `python3 sp493/figures_dec20/make_figures.py`. Chart 05's tone and done-vs-planned scores need
the model's out-of-fold predictions and word-rule labels in `sp493/model/out/v2/` (local only, git-ignored).
