# Strict tone: upbeat AI talk about results vs. aims (Prof. Schloetzer's codes)

Human codes only, weighted to all S&P 493 AI talk; 95% intervals in brackets. *aspirational* = positive about an aim, goal or the future (his strict rule turns these neutral). Small samples: read the intervals.

| Period | Firms | AI sentences coded | Positive | Strict positive | Aspirational | Aspirational, of the positive |
|---|---|---|---|---|---|---|
| all | all | 183 | 56% (36 to 73) | 17% (9 to 29) | 39% (16 to 61) | 69% (38 to 86) |
| before ChatGPT | all | 53 | 58% (39 to 76) | 24% (13 to 40) | 33% (16 to 51) | 58% (33 to 77) |
| before ChatGPT | tech | 25 | 70% (43 to 94) | 29% (10 to 54) | 41% (14 to 69) | 59% (25 to 84) |
| before ChatGPT | non-tech | 28 | 46% (20 to 72) | 21% (6 to 41) | 26% (0 to 50) | 55% (1 to 84) |
| after ChatGPT | all | 130 | 56% (35 to 73) | 17% (9 to 29) | 39% (15 to 61) | 70% (37 to 87) |
| after ChatGPT | tech | 65 | 63% (31 to 82) | 13% (5 to 31) | 50% (11 to 75) | 79% (31 to 93) |
| after ChatGPT | non-tech | 65 | 44% (28 to 60) | 23% (11 to 38) | 21% (9 to 36) | 48% (22 to 73) |
| after, early (to 2024Q3) | all | 65 | 64% (26 to 83) | 10% (4 to 27) | 54% (9 to 78) | 84% (30 to 95) |
| after, early (to 2024Q3) | tech | 35 | 72% (23 to 89) | 7% (2 to 25) | 65% (9 to 86) | 91% (32 to 98) |
| after, early (to 2024Q3) | non-tech | 30 | 36% (14 to 56) | 23% (6 to 42) | 13% (0 to 29) | 35% (0 to 74) |
| after, late (2024Q4 on) | all | 65 | 48% (32 to 63) | 24% (11 to 38) | 24% (11 to 39) | 51% (26 to 74) |
| after, late (2024Q4 on) | tech | 30 | 49% (24 to 75) | 24% (6 to 47) | 24% (4 to 48) | 50% (11 to 84) |
| after, late (2024Q4 on) | non-tech | 35 | 48% (27 to 70) | 23% (7 to 44) | 24% (8 to 44) | 51% (21 to 82) |

## The v2 model against his flips (his positive AI sentences)

AUC 0.5 = no better than a coin, 1 = perfect. The time head never saw a human time code, and the actuality head never saw his sentences, so this is an out-of-sample test.

- AUC: P(future), time head: 0.7272 (95% 0.6147 to 0.8318); n = 90, 38 aspirational
- agreement at 0.5: P(future), time head: 0.6889; n = 90, 38 aspirational
- AUC: P(planned or hypothetical), actuality head: 0.7657 (95% 0.6629 to 0.8659); n = 90, 38 aspirational
- agreement at 0.5: P(planned or hypothetical), actuality head: 0.6889; n = 90, 38 aspirational
