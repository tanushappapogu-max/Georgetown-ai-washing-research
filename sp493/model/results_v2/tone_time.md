# Is positive AI talk about the future? (v2 model)

Human-coded sentences each head learns from: about_ai 1,063, tone 347, specificity 0, actuality 165, time 0. A head with 0 is trained from rules only and is not validated (eval_report.md).

## 1. What the coders found (no model)

172 of the tone sample's 175 sentences carry an agreed tone and actuality (or are not about AI). Shares are weighted to the population the sample stands for; the interval is for the last column. The strata differ in size, so a few sentences can carry most of a row's weight: a row whose weighted sentences are worth fewer than 5 equally weighted ones says "too few to say".

| period | tone of the AI sentence | coded | share of AI talk | realized | planned | hypothetical | planned or hypothetical (95% interval) |
|---|---|---:|---:|---:|---:|---:|---|
| all | positive | 113 | 73% | 64% | 14% | 22% | 36% (22% to 50%) |
| all | neutral | 37 | 23% | 54% | 8% | 38% | 46% (19% to 74%) |
| all | negative | 13 | 4% | | | | too few to say |
| all | any | 163 | 100% | 59% | 12% | 28% | 41% (29% to 52%) |
| before ChatGPT | positive | 60 | 75% | 75% | 6% | 19% | 25% (13% to 39%) |
| before ChatGPT | neutral | 18 | 23% | 48% | 9% | 43% | 52% (25% to 77%) |
| before ChatGPT | negative | 1 | 2% | | | | too few to say |
| before ChatGPT | any | 79 | 100% | 68% | 6% | 26% | 32% (22% to 45%) |
| after ChatGPT | positive | 53 | 73% | 64% | 15% | 22% | 36% (22% to 51%) |
| after ChatGPT | neutral | 19 | 23% | 54% | 8% | 38% | 46% (19% to 74%) |
| after ChatGPT | negative | 12 | 4% | | | | too few to say |
| after ChatGPT | any | 84 | 100% | 59% | 12% | 28% | 41% (29% to 53%) |

Views 2 and 3 need the trained model's scores (score_corpus.py): not there yet.

