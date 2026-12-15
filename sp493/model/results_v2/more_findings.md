# Second pass over the v2 results (Dec 15, 2026)

Produced by `sp493/model/more_findings.py`; numbers in `more_findings.csv`. Section 1 is corrected for model errors; sections 2-6 use the model's raw per-call scores (call_scores.csv), whose ranges resample firms and leave out model error.

## 1. The headline, now with a 95% range

Share of upbeat AI talk that is about plans (planned or hypothetical), corrected for the model's errors with the tone-sample hand codes. Both corrected shares are bootstrapped together (2,000 draws, coded sentences resampled within their strata).

| firms | before ChatGPT | after ChatGPT | change | draws where it rose |
|---|---|---|---|---:|
| all | 28% (15% to 41%) | 38% (24% to 54%) | +10 pts (-9 to +30 pts) | 84% |
| tech | 23% (8% to 39%) | 39% (21% to 57%) | +16 pts (-8 to +39 pts) | 91% |
| non-tech | 35% (14% to 57%) | 38% (16% to 60%) | +3 pts (-29 to +34 pts) | 55% |

All firms: the range for the change crosses zero: not significant at the 5% level yet. Tech and non-tech rest on about half the coded sentences each. Points can differ by a point from tone_time.md, because here both shares use the same coded sentences (those with an agreed tone and actuality, or not about AI).

## 2. Timing: does the model show the rise and fall?

Raw model, sentence-weighted. Share of upbeat AI talk that is about plans.

| period | promise share | 95% range (firms resampled) | calls |
|---|---|---|---:|
| before ChatGPT (to 2022Q3) | 44% | 43% to 45% | 3,283 |
| right after (2022Q4 to 2024Q3) | 51% | 50% to 52% | 3,834 |
| later (2024Q4 on) | 50% | 49% to 50% | 3,373 |

## 3. Same firm, before vs after

200 firms with at least 3 upbeat AI sentences both before and after ChatGPT (raw model). Each firm's promise share after minus its own share before, averaged with weight = its upbeat AI talk after (firms resampled for the range).

- Average change within the same firm: **+6.4 pts** (+5 to +8 pts).
- Firms whose promise share rose: 74% of 200.

## 4. Firms already talking about AI vs new to it

Already talking = 10+ AI sentences across a firm's calls before ChatGPT. Raw model.

| firms | n | promise share before | promise share after | upbeat AI sentences per call after |
|---|---:|---|---|---:|
| already talking | 135 | 44% (43% to 45%) | 49% (48% to 50%) | 15.7 |
| new to AI talk | 351 | 46% (43% to 48%) | 52% (51% to 54%) | 2.6 |

## 5. Counts, not shares

Average per call (raw model). Shares can stay flat while the amount explodes.

| per call | before ChatGPT | after ChatGPT | times as many |
|---|---:|---:|---:|
| AI sentences | 1.69 | 12.07 | 7.2× |
| upbeat AI sentences | 1.02 | 6.27 | 6.2× |
| upbeat, about things done | 0.57 | 3.12 | 5.5× |
| upbeat, about plans | 0.45 | 3.15 | 7.0× |

Firms with at least one call holding an upbeat AI promise (1+ sentence): 163 before, 417 after.

## 6. Sectors and concentration

Raw model. Sectors with at least 200 upbeat AI sentences in each period.

| sector | promise share before | after | change |
|---|---:|---:|---:|
| Financials | 42% | 51% | +10 pts |
| Consumer Discretionary | 44% | 52% | +7 pts |
| Information Technology | 43% | 49% | +6 pts |
| Health Care | 45% | 50% | +5 pts |
| Industrials | 47% | 50% | +3 pts |

After ChatGPT, the top 10% of firms (48) account for 54% of all upbeat AI promise sentences; the top 20 firms for 32%.

