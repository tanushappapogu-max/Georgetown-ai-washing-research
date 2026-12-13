# Model evaluation (out-of-fold, against human gold labels)

## about_ai (888 sentences)

On the 888 coded sentences as they are (not weighted):

| | accuracy | precision | recall | F1 |
|---|---:|---:|---:|---:|
| model | 0.966 | 0.901 | 0.940 | 0.920 |
| keyword filter, core terms | 0.955 | 0.904 | 0.874 | 0.889 |
| keyword filter, core + weak terms | 0.688 | 0.394 | 0.956 | 0.558 |

Model F1 95% interval: 0.890 to 0.946. Model minus core filter: +0.031 (-0.001 to +0.064): **no clear difference from the keyword filter**.

| sentences | coded | human yes | model yes | model right |
|---|---:|---:|---:|---:|
| tier: core | 177 | 160 | 167 | 94.9% |
| tier: weak | 267 | 15 | 14 | 94.4% |
| tier: borderline | 132 | 7 | 8 | 96.2% |
| tier: none | 312 | 1 | 2 | 99.7% |
| era: pre | 296 | 53 | 57 | 95.9% |
| era: early | 296 | 65 | 65 | 98.6% |
| era: agent | 296 | 65 | 69 | 95.3% |

Weighted to all sentences (see the caution at the top of evaluate.py):

| | accuracy | precision | recall | F1 |
|---|---:|---:|---:|---:|
| model | 0.994 | 0.764 | 0.953 | 0.848 |
| keyword filter, core terms | 0.995 | 0.957 | 0.698 | 0.808 |

The tone sample (175 more sentences, not in the numbers above): the coders call 166 about AI, the model 174; they agree on 95.4%.

## tone (347 sentences)

Positive or not: accuracy 0.686, F1 0.755, kappa 0.327.

Model: accuracy 0.663, macro-F1 0.597, kappa 0.319.
Weak rules (where they vote, 317): accuracy 0.555, macro-F1 0.499.
By sample: Prof. Schloetzer's sample (183) accuracy 0.628, macro-F1 0.609, positive-or-not kappa 0.283; the tone sample (164) accuracy 0.701, macro-F1 0.580, positive-or-not kappa 0.371.

| gold \ predicted | positive | neutral | negative |
|---|---:|---:|---:|
| positive | 168 | 33 | 2 |
| neutral | 69 | 53 | 2 |
| negative | 5 | 6 | 9 |

## specificity

**NOT VALIDATED: no human labels.** Do not report this head.

## actuality (165 sentences)

Model: accuracy 0.673, macro-F1 0.540, kappa 0.331.
Weak rules (where they vote, 46): accuracy 0.630, macro-F1 0.528.

| gold \ predicted | realized | planned | hypothetical |
|---|---:|---:|---:|
| realized | 86 | 5 | 14 |
| planned | 8 | 5 | 3 |
| hypothetical | 21 | 3 | 20 |

## time

**NOT VALIDATED: no human labels.** It is trained from rules alone: treat its numbers as exploratory until the time sheet is coded (v2_labels.py --make-time-sheet).

Against its own rules, on the 921 coded sentences the rules label (time was never trained on a coded sentence): the model gives the rule's answer on 97.9%. This checks that the head learned its rules, not that the rules are right.

| rule \ model's time | future | present | past |
|---|---:|---:|---:|
| future | 203 | 3 | 4 |
| present | 3 | 486 | 1 |
| past | 2 | 6 | 213 |
| (rules give no label) | 2 | 137 | 3 |

Against the coders' actuality codes (165 AI sentences, none seen in training). Actuality is a different question, but a planned sentence should mostly read as future and a realized one as present or past:

| coded actuality \ model's time | future | present | past | read as future |
|---|---:|---:|---:|---:|
| realized | 7 | 70 | 28 | 7% |
| planned | 5 | 8 | 3 | 31% |
| hypothetical | 11 | 28 | 5 | 25% |

