# AI-sentence classifier: model card

**Status: robustness check; pending/conditional on adjudicated human validation.** The frozen keyword filter (`filter_earnings_calls.py`) remains the primary measure; this classifier is a robustness check and never replaces it. No firm is characterised as "AI washing" by this model.

- Reportable: **True** (adjudicated human labels)
- Quality gate passed: **True** (kappa >= 0.6, Youden J >= 0.5; out-of-fold, population-weighted)
- Encoder: `sentence-transformers/all-mpnet-base-v2` (revision `unpinned`), embedding dimension 768, context window: one unit before and after, markers [PREV]/[TARGET]/[NEXT], neighbours cut to 64 words
- Classifier: logistic regression, L2 penalty, class weighting = `none` (default: no reweighting; class imbalance is handled by tuning the threshold inside each training fold)
- Labels: 900 adjudicated units (187 about AI, 713 not) from 369 firms; label rules: {'accept_coder_agreement': False, 'exclude_unclear': False}
- Validation: 5-fold grouped (by ticker) outer CV; inner 4-fold grouped CV on training firms only picks C (log loss) and the threshold (max F1)
- Final model: C = 10.0, threshold = 0.33

## Out-of-fold performance (population-weighted)

| model | precision | recall | specificity | F1 | kappa |
|---|---|---|---|---|---|
| classifier | 0.503657 | 0.879839 | 0.983569 | 0.640605 | 0.631898 |
| keyword_filter | 0.617266 | 0.753387 | 0.991148 | 0.678567 | 0.671859 |

See validation_metrics.csv, validation_by_stratum.csv, keyword_head_to_head.csv and calibration_bins.csv for the full tables. No sentence text is stored in any results file.
