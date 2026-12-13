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

## 2. What the model says about every sentence

Among the sentences v2 calls AI, each counted by its tone probability. time: **trained from rules only, not validated: exploratory.**

| period | sentences | count | future | present | past | realized | planned | hypothetical |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| all | positive AI talk | 48,546 | 22% | 53% | 26% | 50% | 21% | 28% |
| all | neutral AI talk | 36,627 | 17% | 65% | 19% | 45% | 18% | 37% |
| all | negative AI talk | 7,321 | 13% | 58% | 29% | 46% | 15% | 39% |
| all | all AI talk | 92,494 | 19% | 58% | 23% | 48% | 20% | 32% |
| all | everything else | 5,077,272 | 15% | 65% | 20% |  |  |  |
| before ChatGPT | positive AI talk | 3,345 | 22% | 39% | 38% | 56% | 21% | 23% |
| before ChatGPT | neutral AI talk | 1,822 | 16% | 55% | 28% | 50% | 18% | 31% |
| before ChatGPT | negative AI talk | 365 | 11% | 48% | 41% | 52% | 15% | 32% |
| before ChatGPT | all AI talk | 5,532 | 20% | 45% | 35% | 54% | 20% | 26% |
| before ChatGPT | everything else | 1,627,082 | 16% | 64% | 20% |  |  |  |
| after ChatGPT | positive AI talk | 45,201 | 22% | 54% | 25% | 50% | 21% | 29% |
| after ChatGPT | neutral AI talk | 34,805 | 17% | 65% | 18% | 45% | 18% | 37% |
| after ChatGPT | negative AI talk | 6,955 | 13% | 59% | 28% | 46% | 15% | 39% |
| after ChatGPT | all AI talk | 86,962 | 19% | 59% | 22% | 47% | 20% | 33% |
| after ChatGPT | everything else | 3,450,190 | 15% | 65% | 19% |  |  |  |

## 3. Calls: positive AI talk and talk about the future in the rest of the call

x = positive AI talk as a share of the call's sentences; y = future share of the call's non-AI sentences. **y and every other future share in this section come from the time head, which is trained from rules only and not validated: exploratory.** A correlation does not show cause.

| calls | calls | firms | correlation | within firm | within firm and quarter | rank correlation |
|---|---:|---:|---|---|---|---:|
| all | 10,490 | 487 | -0.11 (-0.16 to -0.06) | -0.06 (-0.08 to -0.04) | -0.01 (-0.03 to +0.02) | -0.13 |
| before ChatGPT | 3,283 | 474 | -0.08 (-0.13 to -0.03) | -0.02 (-0.06 to +0.02) | -0.02 (-0.05 to +0.02) | -0.09 |
| after ChatGPT | 7,207 | 486 | -0.12 (-0.17 to -0.07) | -0.08 (-0.12 to -0.06) | -0.03 (-0.05 to +0.00) | -0.14 |
| tech | 1,549 | 72 | -0.13 (-0.23 to -0.03) | -0.09 (-0.16 to -0.03) | -0.05 (-0.12 to +0.01) | -0.13 |
| non-tech | 8,941 | 415 | -0.08 (-0.13 to -0.03) | -0.07 (-0.10 to -0.04) | -0.01 (-0.04 to +0.02) | -0.09 |

| calls | calls | positive AI talk (share of call) | future share, rest of call | future share, AI talk | of positive AI talk: not yet realized |
|---|---:|---:|---:|---:|---:|
| no AI talk | 4,617 | 0.00% | 16% |  |  |
| AI talk, quarter 1 of positive AI talk | 1,469 | 0.12% | 16% | 21% | 47% |
| AI talk, quarter 2 of positive AI talk | 1,468 | 0.34% | 15% | 24% | 49% |
| AI talk, quarter 3 of positive AI talk | 1,468 | 1.00% | 15% | 22% | 51% |
| AI talk, quarter 4 of positive AI talk | 1,468 | 5.22% | 14% | 19% | 50% |

Inside AI talk (2,967 calls with 5 or more AI sentences): the positive share of a call's AI talk and its future share correlate +0.18 (+0.13 to +0.23). Exploratory: the future share is the unvalidated time head's.

## Corrected estimates for the tone sample's population (model + coders, DSL)

Shares of all sentences both the keyword filter and run 1 call AI. From results_v2/corrected_estimates.csv.

| measure | group | period | model only | corrected (95% interval) | coded |
|---|---|---|---:|---|---:|
| ai | all | before ChatGPT | 99.2% | 95.5% (90.1% to 99.1%) | 87 |
| ai | all | after ChatGPT | 99.7% | 98.0% (94.6% to 99.7%) | 88 |
| ai | tech | before ChatGPT | 99.7% | 99.7% (99.7% to 99.7%) | 46 |
| ai | tech | after ChatGPT | 99.7% | 99.7% (99.7% to 99.7%) | 39 |
| ai | non-tech | before ChatGPT | 98.5% | 89.4% (77.1% to 97.9%) | 41 |
| ai | non-tech | after ChatGPT | 99.7% | 95.5% (87.2% to 99.7%) | 49 |
| positive ai | all | before ChatGPT | 58.7% | 69.8% (59.8% to 79.3%) | 86 |
| positive ai | all | after ChatGPT | 53.3% | 66.0% (55.4% to 76.2%) | 87 |
| positive ai | tech | before ChatGPT | 58.0% | 67.6% (56.7% to 78.8%) | 45 |
| positive ai | tech | after ChatGPT | 54.1% | 57.4% (42.9% to 71.2%) | 39 |
| positive ai | non-tech | before ChatGPT | 59.8% | 73.0% (54.2% to 90.3%) | 41 |
| positive ai | non-tech | after ChatGPT | 52.1% | 78.5% (65.7% to 90.2%) | 48 |
| realized ai | all | before ChatGPT | 52.4% | 62.1% (50.3% to 73.3%) | 87 |
| realized ai | all | after ChatGPT | 46.7% | 55.5% (43.6% to 66.8%) | 87 |
| realized ai | tech | before ChatGPT | 53.3% | 64.0% (50.6% to 76.9%) | 46 |
| realized ai | tech | after ChatGPT | 47.5% | 54.6% (41.0% to 67.9%) | 38 |
| realized ai | non-tech | before ChatGPT | 51.0% | 59.2% (39.5% to 79.6%) | 41 |
| realized ai | non-tech | after ChatGPT | 45.4% | 56.7% (36.2% to 75.8%) | 49 |
| planned ai | all | before ChatGPT | 20.2% | 7.0% (0.9% to 13.8%) | 87 |
| planned ai | all | after ChatGPT | 19.8% | 11.6% (5.1% to 19.0%) | 87 |
| planned ai | tech | before ChatGPT | 20.0% | 9.6% (1.5% to 19.8%) | 46 |
| planned ai | tech | after ChatGPT | 19.5% | 15.1% (7.2% to 24.1%) | 38 |
| planned ai | non-tech | before ChatGPT | 20.3% | 3.1% (-4.7% to 11.7%) | 41 |
| planned ai | non-tech | after ChatGPT | 20.4% | 6.5% (-4.1% to 19.2%) | 49 |
| hypothetical ai | all | before ChatGPT | 26.7% | 26.5% (16.7% to 36.6%) | 87 |
| hypothetical ai | all | after ChatGPT | 33.2% | 30.9% (21.4% to 40.7%) | 87 |
| hypothetical ai | tech | before ChatGPT | 26.3% | 26.1% (15.8% to 37.1%) | 46 |
| hypothetical ai | tech | after ChatGPT | 32.8% | 30.1% (19.6% to 41.6%) | 38 |
| hypothetical ai | non-tech | before ChatGPT | 27.2% | 27.0% (10.1% to 44.3%) | 41 |
| hypothetical ai | non-tech | after ChatGPT | 33.9% | 32.2% (16.1% to 48.6%) | 49 |
| positive realized ai | all | before ChatGPT | 31.9% | 50.1% (38.8% to 60.9%) | 86 |
| positive realized ai | all | after ChatGPT | 26.2% | 41.1% (29.9% to 52.2%) | 86 |
| positive realized ai | tech | before ChatGPT | 32.0% | 51.9% (39.4% to 64.5%) | 45 |
| positive realized ai | tech | after ChatGPT | 27.0% | 35.4% (22.2% to 49.3%) | 38 |
| positive realized ai | non-tech | before ChatGPT | 31.8% | 47.5% (28.6% to 67.0%) | 41 |
| positive realized ai | non-tech | after ChatGPT | 25.0% | 49.3% (28.1% to 67.4%) | 48 |
| positive unrealized ai | all | before ChatGPT | 26.8% | 19.7% (10.3% to 29.6%) | 86 |
| positive unrealized ai | all | after ChatGPT | 27.1% | 25.7% (15.1% to 36.4%) | 86 |
| positive unrealized ai | tech | before ChatGPT | 25.9% | 15.7% (5.7% to 27.4%) | 45 |
| positive unrealized ai | tech | after ChatGPT | 27.2% | 22.9% (11.0% to 36.1%) | 38 |
| positive unrealized ai | non-tech | before ChatGPT | 28.0% | 25.5% (9.0% to 43.0%) | 41 |
| positive unrealized ai | non-tech | after ChatGPT | 27.1% | 29.7% (11.7% to 50.2%) | 48 |

- all, before ChatGPT: 28% of positive AI talk is about something planned or hypothetical (corrected shares divided; no interval).
- all, after ChatGPT: 39% of positive AI talk is about something planned or hypothetical (corrected shares divided; no interval).
- tech, before ChatGPT: 23% of positive AI talk is about something planned or hypothetical (corrected shares divided; no interval).
- tech, after ChatGPT: 40% of positive AI talk is about something planned or hypothetical (corrected shares divided; no interval).
- non-tech, before ChatGPT: 35% of positive AI talk is about something planned or hypothetical (corrected shares divided; no interval).
- non-tech, after ChatGPT: 38% of positive AI talk is about something planned or hypothetical (corrected shares divided; no interval).

