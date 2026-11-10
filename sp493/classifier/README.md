# Classifier robustness check (S&P 493 earnings calls)

The frozen keyword filter (`filter_earnings_calls.py`) is the **primary measure** and stays unchanged, so
the results stay comparable with the Mag 7 study. This folder holds a separate check. It trains a small
classifier on the finished, adjudicated human coding sample and asks whether the classifier tells the same
story about AI talk before and after ChatGPT.

The classifier is a **robustness check only**. It never replaces the keyword measure, and no firm is
characterised as "AI washing" by it.

> **Status (2026-11-09): blocked on labels.** The code is written and tested on synthetic data. Nothing has
> been trained on real data, because the human coding sample has not been coded or adjudicated yet. Every
> step that would produce reportable results refuses to run until that happens.

## Setup (CPU only)

```
pip install -r requirements.txt     # adds sentence-transformers and joblib; scikit-learn, pandas, numpy were there
```

The first real run downloads `sentence-transformers/all-mpnet-base-v2` (about 420 MB) from Hugging Face. No
GPU is used; the device is forced to `cpu`. For a reproducible paper run, pin the model version with
`--encoder-revision <commit hash>`.

## What the research team must supply

1. **Both coders' files.** These are copies of `sp493/validation/sample.csv` with `coder1_about_ai` and
   `coder2_about_ai` filled in (`1`, `0` or `unclear`), per `sp493/validation/CODING_GUIDE.md`.
2. **An adjudication file** with `unit_id, adjudicated_about_ai[, exclude, exclusion_reason]` and no
   sentence text.
   - Fill `adjudicated_about_ai` for every disagreement, and for every unit if adjudicators re-check all of
     them.
   - Set `exclude = 1` for any unit that should not be trained on, including any `unclear` you want dropped.
3. **The local text-bearing files:**
   - `sp493/validation/sample.csv` (from `build_sample.py`);
   - `sp493/analysis_full/sentences.csv.gz` (from `run_measure.py`), only for full-corpus scoring.

Put the coder and adjudication files in `sp493/classifier/private/inputs/`, which is git-ignored. Column
details are in [SCHEMA.md](SCHEMA.md).

## Commands, in order

```
# 1. labels -> private model-input file (stops and explains if anything is missing, unresolved or unclear)
python sp493/classifier/prepare_labels.py \
    --coder-files sp493/classifier/private/inputs/sample_labels_C1.csv sp493/classifier/private/inputs/sample_labels_C2.csv \
    --adjudication sp493/classifier/private/inputs/adjudication.csv \
    [--accept-coder-agreement]   # only if adjudicators filled disagreements only
    [--exclude-unclear]          # only if every 'unclear' should be dropped

# 2. (optional) pre-compute the embeddings; step 3 does this itself and reuses the cache
python sp493/classifier/build_features.py --input sp493/classifier/private/labels.csv

# 3. grouped nested cross-validation, keyword head-to-head, calibration, final model
python sp493/classifier/train_evaluate.py [--encoder-revision <commit>]

# 4. full corpus: only after step 3 passed its quality gate
python sp493/classifier/score_full_corpus.py \
    --validated-model sp493/classifier/private/model/classifier.joblib

# 5. side-by-side summary table (also runs before validation; then it says "pending")
python sp493/classifier/make_comparison_table.py

# tests (synthetic data, offline)
python -m unittest tests.test_classifier
```

Runtime on a laptop CPU:
- Step 3 embeds about 900 units in a few minutes.
- Step 4 embeds every scored unit in the corpus (several million). That takes many hours with mpnet. It
  resumes from the shard cache if interrupted.
- `--encoder sentence-transformers/all-MiniLM-L6-v2` is about 5 times faster. It must then be used in step 3
  too, because the encoder is part of the validated model.

## What each step guarantees

| step | refuses to run when |
|---|---|
| `prepare_labels.py` | any unit is unresolved or missing a label, has an unexcluded `unclear` label, has an unknown `unit_id`, or has conflicting coder values or text; the adjudication file holds text |
| `train_evaluate.py` | no label file or manifest; manifest not `complete`; label file edited after preparation; any gold label not 0/1; fewer than 40 labels, 10 per class, or 10 firms |
| `score_full_corpus.py` | no `--validated-model`; no validation status; validation not completed, not reportable or below the quality gate (out-of-fold kappa ≥ 0.6 and Youden J ≥ 0.5 by default); model hash or encoder settings differ from the validated ones |

`train_evaluate.py` prints how many labels are available, excluded, unresolved and eligible before it
trains.

## Outputs

| file | content | committed |
|---|---|---|
| `results/label_audit_summary.csv` | coder agreement, disagreement patterns, how adjudication settled them, disagreements by stratum (counts only) | yes |
| `results/validation_metrics.csv` | out-of-fold precision, recall, specificity, F1, kappa, ROC-AUC, PR-AUC, Brier, ECE and confusion counts, for the classifier and keyword filter, sample-weighted and population-weighted, with firm-bootstrap 95% CIs | yes |
| `results/validation_by_stratum.csv` | the same by period, source tier, GICS sector and keyword-filter tier; "insufficient labeled observations" where a stratum is too small | yes |
| `results/keyword_head_to_head.csv` | classifier vs keyword filter on all units, weak-only matches and weak-only bare "model" matches; exact McNemar test | yes |
| `results/calibration_bins.csv`, `calibration_plot.png` | reliability table and plot | yes |
| `results/cv_folds.csv`, `sens_spec_bootstrap.csv`, `model_card.md`, `validation_status.json` | fold sizes and chosen C and threshold, bootstrap draws for the error correction, model card, gate status | yes |
| `results/full_corpus_*.csv`, `fig_classifier_vs_keyword_by_quarter.png` | pre/post-ChatGPT shares with firm-bootstrap CIs, by-quarter shares, Rogan–Gladen correction | yes |
| `classifier_vs_keyword_summary.csv` | the side-by-side summary | yes |
| `private/...` | labels, sentence text, embeddings, model, unit and call-level predictions, firm-to-fold map | **never** |

Commit `results/` only after looking at it. Every table is aggregate. The writer refuses text, unit-id and
label columns, and the tests check that no sentence text reaches `results/`.

## Safeguards

- No labels are invented. Training needs the adjudicated human file, and one coder's answer is never
  treated as gold when the coders disagree.
- No transcript text is committed, printed or logged. Text exists only in the local inputs and in
  `private/`.
- Nothing is downloaded except the public pretrained encoder weights. No transcript collection, browser
  automation or paywalled access.
- The test encoder (`test:hashing`) exists for unit tests. Anything trained with it is marked
  `reportable: false`, and the corpus scorer refuses it.
- Every classifier output carries the label "robustness check; pending/conditional on adjudicated human
  validation".

Method text for the paper: [METHODS.md](METHODS.md).
