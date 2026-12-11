# Model evaluation (out-of-fold, against human gold labels)

## about_ai (888 sentences)

On the 888 coded sentences as they are (not weighted):

| | accuracy | precision | recall | F1 |
|---|---:|---:|---:|---:|
| model | 0.966 | 0.901 | 0.940 | 0.920 |
| keyword filter, core terms | 0.955 | 0.904 | 0.874 | 0.889 |
| keyword filter, core + weak terms | 0.688 | 0.394 | 0.956 | 0.558 |

Model F1 95% interval: 0.890 to 0.947. Model minus core filter: +0.031 (-0.001 to +0.064): **no clear difference from the keyword filter**.

| sentences | coded | human yes | model yes | model right |
|---|---:|---:|---:|---:|
| tier: core | 177 | 160 | 166 | 96.6% |
| tier: weak | 267 | 15 | 15 | 93.3% |
| tier: borderline | 132 | 7 | 8 | 96.2% |
| tier: none | 312 | 1 | 2 | 99.7% |
| era: pre | 296 | 53 | 56 | 95.6% |
| era: early | 296 | 65 | 67 | 98.6% |
| era: agent | 296 | 65 | 68 | 95.6% |

Weighted to all sentences (see the caution at the top of evaluate.py):

| | accuracy | precision | recall | F1 |
|---|---:|---:|---:|---:|
| model | 0.995 | 0.768 | 0.953 | 0.850 |
| keyword filter, core terms | 0.995 | 0.957 | 0.698 | 0.808 |

## tone (183 sentences)

Positive or not: accuracy 0.656, F1 0.659, kappa 0.312.

Model: accuracy 0.634, macro-F1 0.580, kappa 0.313.
Weak rules (where they vote, 157): accuracy 0.631, macro-F1 0.621.

| gold \ predicted | positive | neutral | negative |
|---|---:|---:|---:|
| positive | 61 | 27 | 2 |
| neutral | 33 | 52 | 1 |
| negative | 1 | 3 | 3 |

## specificity

**NOT VALIDATED: no human labels.** Do not report this head.

## actuality

**NOT VALIDATED: no human labels.** Do not report this head.

