# Dec 17 charts for Prof. Schloetzer: what we found after training our own model

Six charts in the Nov 18 / Dec 13 look, also in one file: `SP493_figures_Dec17.pdf`. Redraw with
`python3 sp493/figures_dec17/make_figures.py` (numbers only, no transcript text; the numbers behind each chart are in
`data/`). Model numbers are from the v2 model (Dec 13) on all 10,490 S&P 493 calls.

**00 At a glance.** Four numbers: AI sentences per call went up 7.2× after ChatGPT; the model's F1 on his about-AI codes
is 0.92; the corrected share of upbeat AI talk about plans went from 28% to 38%; in his strict codes, 84% of upbeat AI
talk right after ChatGPT was about aims.

**01 Our model.** Left: pretraining (Dec 11, Colab T4, 40,000 steps). The share of hidden words it guesses exactly on
held-out call text rose from 38% to 59%. v2 reuses this encoder. Right: the checks against human codes.
- About AI: F1 0.92 vs the keyword filter's 0.89, no clear difference.
- Tone and done/planned/possible: kappa 0.32 and 0.33, moderate.
- His aims vs results: AUC 0.77.

**02 Two waves.** The Nov 18 heat map, same code (`figures_dec12_compare/nov18_charts.py`, new `MODE=v2`), with the v2
model's AI-sentence counts. The bar for a regular talking point is 5 model AI sentences on a call, because v2 counts
about 1.8 times as many as the keyword filter. Wave 1 has 48 firms and wave 2 has 139, so the second wave is still the
bigger one.

**03 How much more.** Sentences per call, before vs after ChatGPT (raw model). All AI talk went from 1.7 to 12.1
(7.2×). Upbeat talk about things already done went from 0.6 to 3.1 (5.5×). Upbeat talk about plans went from 0.4 to
3.1 (7.0×). Firms with an upbeat AI promise on some call went from 163 to 417. After ChatGPT, the top 10% of firms make
54% of those promises.

**04 Proof vs promises.** Dec 13 chart 06, unchanged. Corrected for model errors:
- Upbeat AI talk about things done fell from 50% to 41% of AI talk.
- Upbeat AI talk about plans rose from 20% to 26%.
- All upbeat AI talk barely moved.

**05 Every measure, same direction.** Dec 13 chart 08 plus two changes: the model rows now have 95% ranges (from
`more_findings.py`), and tech and non-tech have their own rows. Every row rises: our hand codes +11 points, the
corrected model +10 (tech +16, non-tech +3), his strict codes +12. **No row is statistically significant yet.** For all
firms, the change is +10 points (95% −9 to +30), and it rose in 84% of bootstrap draws. The model row reads 38% after
ChatGPT, where Dec 13 showed 39%, because here both shares come from the same coded sentences.

The model's numbers are only as good as its checks. Tone and plans-vs-results agree moderately with human codes, so
the changes count for more than the levels. More hand codes, including time codes, are what would make these results
significant.
