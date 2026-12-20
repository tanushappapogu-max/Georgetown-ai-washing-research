# Blind tone check: do we agree with Prof. Schloetzer?

50 of his AI sentences, coded by Advik without seeing his codes (build_blind_tone.py). Kappa: Cohen's, 0 = chance, 1 = perfect, 95% range from resampling sentences. Positive-or-not kappa treats neutral and negative as one.

| comparison | sentences | kappa (95% range) | positive-or-not kappa | same code |
|---|---:|---|---:|---:|
| Advik vs his tone | 45 | 0.70 (0.47 to 0.88) | 0.68 | 84% |
| Advik vs his strict tone | 45 | 0.44 (0.24 to 0.65) | 0.40 | 67% |
| Model (v2, out-of-fold) vs his tone | 48 | 0.52 (0.28 to 0.74) | 0.49 | 75% |
| Model (v2, out-of-fold) vs Advik | 44 | 0.62 (0.37 to 0.84) | 0.60 | 82% |

Same sentences only (each coder's tone sentences that the model also has), so the coder and the model are compared on equal footing:

| coder | sentences | coder vs his tone | model vs his tone | difference (95% range) | upbeat where he said neutral: coder / model |
|---|---:|---:|---:|---|---|
| Advik | 44 | 0.69 | 0.61 | +0.08 (-0.17 to +0.34) | 7 / 6 (4 the same) |

Confusion counts (positive / neutral / negative):

- Advik (rows) vs his tone (columns): positive 24/7/0; neutral 0/12/0; negative 0/0/2
- Model (v2, out-of-fold) (rows) vs his tone (columns): positive 22/9/0; neutral 3/12/0; negative 0/0/2

Left out: advik marked 5 not_ai and left 0 blank

How to read it: if we agree with him at about the model's level, tone's definition is the problem, not the model; write one rule with him. If we agree with him well above the model, the model is the problem; more hand codes and a retrain without the word-rule stage for tone.
