# Our own AI-talk classifier

A small transformer we train ourselves, with our own tokenizer and a 20.4M-parameter encoder. It reads every
earnings-call sentence together with the sentence before and after it, and answers four questions:

| Head | Categories | Asked when |
|---|---|---|
| about_ai | yes / no | always |
| tone | positive / neutral / negative | the sentence is about AI |
| specificity | quantified / concrete / vague | the sentence is about AI |
| actuality | realized / planned / hypothetical | the sentence is about AI |

The frozen keyword filter stays the study's primary measure. This model is the context-aware measure next to it: it
can tell "AI model" from "credit risk model", and it adds tone, specificity and actuality, which the filter cannot.
Since the Nov 18 meeting the study is framed as **AI diffusion**, so actuality (are firms describing AI that is
running, planned or hypothetical?) is the head that adds texture to the waves.

Diagrams: `figures/architecture_pipeline.png` (the whole pipeline) and `figures/architecture_model.png` (the model).

## Where it stands (Dec 13, 2026)

**Run 1 is trained** (Dec 11, on a Colab T4): its numbers are in `results/`. **The v2 model (below) is trained**
(Dec 13, on Colab): its numbers are in `results_v2/` and its charts in `sp493/figures_dec13/`. Its time head has no
human labels yet, so every future / present / past number is exploratory.

| | State |
|---|---|
| Tokenizer, windows, weak labels | Done. All 5,169,766 windows, their metadata and their weak labels were re-derived from the corpus and matched |
| Human labels | **Done.** Prof. Schloetzer coded all 900 sentences by hand; 888 are in our corpus and linked to their windows |
| Training, evaluation, scoring and bias-correction code | Done and tested; the whole notebook was rehearsed with the real labels and a tiny model |
| Pretraining and everything after it | **Done Dec 11** (run 1): `results/`, and the trained model under `training_data_12.12/model_training/` |

### The human labels

The coders' sheet, `validation_sample_v2_coding.csv` ("v2"), is not our `sample.csv`, and it came without its key.
`sp493/validation/build_v2_key.py` rebuilds the key by finding each sentence in the corpus. The draw turned out to be
our own seed and hash rule, with 300 sentences from each of three eras: before ChatGPT, ChatGPT to 2024Q3, and 2024Q4
on. Two independent reconstructions agree on every sentence and weight.

| Filter tier | Coded | Prof. Schloetzer says AI |
|---|---:|---:|
| core | 177 | 160 (90%) |
| weak | 267 | 15 (6%) |
| borderline | 132 | 7 (5%) |
| none | 312 | 1 (0.3%) |

183 are about AI: 90 positive, 86 neutral, 7 negative. The other 12 of the 900 (4 of them AI) are from Mag 7 calls,
outside our population, and are left out.

**One coder.** The second coder's sheet was made with AI help, so it is not a human label and is not used. Until a
second person codes some of these sentences, every write-up must say: *labels from a single expert coder, who is also
an author; no inter-coder reliability.* The cheapest fix is one teammate coding about 200 of them blind, by hand (about
an hour): roughly 75 that Prof. Schloetzer marked AI and 125 that were not, shuffled.

### The plan, fixed before training

- **Main result:** the model's F1 on about_ai over the 888 sentences, out of fold, unweighted, at a 0.5 cutoff.
- **Baseline:** the filter's core terms, which score **F1 0.889** on the same sentences. (Core + weak terms score 0.558;
  beating that proves nothing.)
- **Better or worse** only if the 95% interval of the F1 difference, resampling firms, leaves out 0. Otherwise the model
  *agrees with* the filter, which is also worth reporting.
- **Tone** is exploratory, as positive or not. Seven negatives are too few for a category.
- **Specificity, actuality and washing** are not reported: they have no human labels (coding task 2 was never sent). The
  scripts leave them out of the results.
- The settings in `config.py` are not tuned on these labels. One run counts; any rerun is disclosed.
- The keyword filter stays the study's main measure.

**Careful with corpus-wide recall.** Only one of 312 unflagged sentences was marked AI, but it stands for about 16,000
sentences, nearly a quarter of all the AI talk we estimate after ChatGPT. `corrected_estimates.csv` therefore gives
the AI share both with and without that correction.

## The model

- **Input.** One window per sentence: `[CLS] previous [SEP] target [SEP] next [SEP]`, at most 128 tokens. Each
  token has a segment id (previous / target / next), so the model knows which sentence it is labeling. 96.7% of
  windows fit; longer ones lose context first, never the target. The heads also get a flag for prepared remarks vs Q&A.
- **Tokenizer** (`tokenizer.py`). Our own byte-pair encoding, 16,000 tokens, trained on the 5,407,402 call
  sentences. Cased, digits never merged, and AI acronyms protected so they always stay whole. [UNK] is 0.0018% of
  tokens. `check_tokenizer.py` checks it against the full corpus after every retrain (`out/tokenizer_report.md`).
- **Encoder** (`encoder.py`, `attention.py`). 8 transformer blocks, 384 wide, 6 attention heads, pre-LayerNorm.
  Attention is written out step by step in `attention.py` and checked against PyTorch's own in
  `tests/test_model.py`.
- **Training** happens in four stages:
  0. Masked-word pretraining on all 5,169,766 windows (no labels).
  1. The heads learn from rule-based weak labels.
  2. Five-fold cross-validation on the human labels, grouped by firm, so a firm's human labels are never in both training
     and test. It also calibrates a temperature per head.
  3. Score every sentence with the fold model that never trained on its firm, roll up per call, and correct the estimates
     with the human sample (DSL).

## The pipeline

| Step | Script | Needs | Output (local only unless noted) | Status |
|---|---|---|---|---|
| Tokenizer | `tokenizer.py`, `check_tokenizer.py` | sentences | `out/tokenizer.json` (committed) | done |
| Windows | `windows.py` | sentences, tokenizer | `out/windows/` (5,169,766 windows) | done |
| Weak labels | `weak_labels.py` | sentences | `out/weak_labels/` | done |
| 0. Pretrain | `pretrain.py` | windows | `out/checkpoints/encoder_pretrained.pt` | done Dec 11 (run 1) |
| Human labels | `build_v2_key.py`, `labels.py --v2` | the coded sheet | `sample_v2_key.csv` (committed), `out/human_labels/human_labels.csv` | done |
| 1. Weak stage | `finetune.py --stage weak` | pretrained encoder, weak labels, human labels (to leave those sentences out) | `out/checkpoints/stage1.pt` | done Dec 11 (run 1) |
| 2. Human stage | `finetune.py --stage human` | stage 1, human labels | five fold models, `final.pt`, out-of-fold predictions | done Dec 11 (run 1) |
| Evaluate | `evaluate.py` | out-of-fold predictions | `results/eval_report.md`, `eval_metrics.json` (committed) | done Dec 11 (run 1) |
| 3. Score | `score_corpus.py` | the fold models | `out/scores/probs.npy`; `results/call_scores.csv`, `corrected_estimates.csv` (committed) | done Dec 11 (run 1) |

What the weak labels cover (`out/weak_labels/summary.json`):

| Head | Windows labeled | Split |
|---|---|---|
| about_ai | 5,094,858 | 50,623 yes, 5,044,235 no |
| tone | 50,136 | 20,878 positive, 28,108 neutral, 1,150 negative |
| specificity | 37,831 | 3,450 quantified, 11,888 concrete, 22,493 vague |
| actuality | 13,713 | 4,123 realized, 766 planned, 8,824 hypothetical |

They only need to be roughly right: the human labels correct them, and the rules abstain when unsure. The rules come from
the coding guide, never from the human labels the model is tested on.

## Files

| File | What it does |
|---|---|
| `config.py` | Every setting in one place: model size, training steps, folds, paths |
| `tokenizer.py`, `check_tokenizer.py` | Our tokenizer and its full-corpus check |
| `windows.py` | Sentences into 128-token windows with context |
| `weak_labels.py` | Rule-based labels (keyword filter, cue words, numbers, tense) |
| `attention.py`, `encoder.py` | Self-attention, the encoder, the masked-word model and the four-head classifier |
| `pretrain.py` | Stage 0 |
| `finetune.py` | Stages 1 and 2 |
| `labels.py` | Links the returned human labels to windows by the text the coders saw |
| `evaluate.py` | Model vs human labels, next to the keyword filter and the weak rules as baselines |
| `score_corpus.py` | Stage 3: per-sentence scores, per-call roll-up, corrected estimates |
| `dsl.py` | The bias correction (design-based supervised learning, Egami et al. 2023), with a stratified bootstrap interval |
| `checkpoint.py` | Crash-safe saving and loading, and a record of every run's settings |
| `pack_for_colab.py`, `colab_train.ipynb` | Training on Google Colab |
| `train_on_colab.py` | Runs either notebook on a Colab GPU from a terminal (`--v2` for the v2 model); how to use it is at the top of the file |
| `v2_labels.py`, `tone_time.py`, `colab_train_v2.ipynb` | The v2 model (below): its human labels, its report, and its Colab notebook |
| `strict_tone.py` | Prof. Schloetzer's strict tone codes (Dec 13): how much positive AI talk is about an aim, not a result, and a check of v2's time and actuality heads against them |

Tests: `tests/test_model.py`, `tests/test_v2_labels.py`, `tests/test_tokenizer.py`, `tests/test_check_tokenizer.py`,
`tests/test_time_rules.py` (the time rules of the v2 model).

## Training on Colab

Only pretraining is heavy. On this Mac it takes about 6.6 hours on the GPU and slows everything else down, so use
Google Colab:

1. Laptop: `python sp493/model/pack_for_colab.py`. This writes `out/colab_bundle.tar.gz` (0.26 GB: code, tokenizer,
   windows, weak and human labels, and the sampling keys; no raw text). Rebuild it whenever code or labels change.
2. Upload it to Google Drive > **Georgetown Research > model_training**. "Georgetown Research" is shared from
   Advik's Drive, so add a shortcut to it in My Drive (right-click > Organize > Add shortcut) or Colab cannot see it.
   Keep about 10 GB of Drive free.
3. Open `colab_train.ipynb` in Colab, pick a GPU runtime, and **Run all**.
   - A T4 should take about 3 hours; an L4 or A100 is faster.
   - Every output goes to the Drive folder: `checkpoints/`, `labels/`, `logs/`, `results/`, `scores/`.
     `checkpoints/run_history.jsonl` records each run's settings, GPU and library versions.

**Or from the Mac's terminal,** with Google's own command-line tool and no browser notebook. One command uploads the
bundle and runs the same notebook on a Colab GPU:

```bash
uv tool install google-colab-cli                         # once
python3 sp493/model/train_on_colab.py --check            # proves checkpoints survive on Drive (passed Dec 11)
python3 sp493/model/train_on_colab.py                    # trains; run it again to resume
```

Every new Colab machine asks in the browser to use Drive: allow it, then press Enter in the terminal, within two
minutes. On a T4, 1,000 pretraining steps took 3.2 minutes, so pretraining takes about 2 hours and everything about 3.

**Nothing is lost if training breaks.** Run all again: finished steps are skipped and the rest resume.
- Checkpoints are written to a temporary file and then swapped in, and the previous one is kept as `*_prev.pt`. If
  the newest is damaged, the scripts load the backup; if neither can be read, they stop rather than start over.
- Pretraining saves every 2,000 steps, the weak stage every 1,000 (with its exact training sample), and the human stage
  after each fold. Only scoring (minutes) starts over after a disconnect.
- A step that fails stops the notebook. A step whose inputs changed (a new encoder, new labels) redoes itself.
- Starting over on purpose takes `--fresh`.

The weak and human stages also run on the laptop (minutes to under an hour).

## If more labels come back

1. Save the sheet as CSV (not .xlsx) in `sp493/validation/labels/`. That folder is git-ignored, because the sheets hold
   transcript text. Labels must be coded by hand: a sheet made with AI help, even one reviewed afterwards, is not a human
   label.
2. Run `labels.py --v2` with every v2 sheet there is. With two or more coders, only the labels they agree on are used, so
   check their agreement first (`sp493/validation/score.py SHEET1 SHEET2 --key sp493/validation/sample_v2_key.csv`).
3. Replace `human_labels.csv` in Drive > model_training > `labels/` with the new `out/human_labels/human_labels.csv`, and
   Run all in Colab. The stages that depend on the labels redo themselves.
4. Commit `results/` only: numbers, no text.

Task 2 (400 AI sentences coded for tone, specificity and actuality; `sp493/validation/AI_TALK_CODING_GUIDE.md`) is drafted
but was never sent. Without it, specificity, actuality and washing stay unreported.

## The v2 model (second run, added Dec 12, 2026)

Run 1's four heads retrained with more human labels, plus a **time** head, on the **same pretrained encoder** (no new
pretraining). It is trained and scored as its own model, so run 1 stays exactly as pre-registered. It was added after
run 1's results were seen: report it as a disclosed second run, next to run 1, never as part of it or in its place.
Choose it with `SP493_MODEL=v2`; every script then reads and writes `out/v2/` and `results_v2/` instead of run 1's
files. ("v2" here means the second model. The "v2 coding sheet" that `labels.py` reads is Prof. Schloetzer's
888-sentence sample, which both models train on; `v2_labels.py` builds the second model's labels from it and from
the tone sample.)

| Head | Categories | Asked of | Human labels (Dec 12) |
|---|---|---|---|
| about_ai | yes / no | every sentence | 1,063: Prof. Schloetzer's 888 and the tone sample's 175 |
| tone | positive / neutral / negative | AI sentences | 347: his 183 and 164 from the tone sample |
| actuality | realized / planned / hypothetical | AI sentences | 165, all from the tone sample |
| specificity | quantified / concrete / vague | AI sentences | none: rules only, not reported |
| time | future / present / past | every sentence | none yet: rules only, **exploratory** |

**The tone sample** (`sp493/validation/build_tone_sample.py`, `TONE_CODING_GUIDE.md`): 175 sentences that both the
keyword filter and run 1 call AI, drawn in six strata (before or after ChatGPT, by run 1's tone) and coded by hand by
Advik and Tanush, 100 each with 25 coded by both. On those 25 they gave the same tone on 23 and the same actuality on
all 25. A sentence coded twice keeps a value only where they agree. `v2_labels.py` reads the two returned sheets
(.xlsx or .csv), checks them against `tone_key.csv`, and writes `out/v2/human_labels/`. The sheets hold transcript
text and stay local. Their codes are committed without it, as `sp493/validation/tone_codes_advik.csv` and
`tone_codes_tanush.csv` (item id, tone, actuality): `v2_labels.py --tone` builds the same labels from those two files.

**What it is for.** Is positive AI talk about things that are already real, or about the future?
- *Inside AI talk, with human codes:* tone crossed with actuality. The coders alone already answer part of it
  (`results_v2/tone_time.md`, view 1); the model extends it to every AI sentence, and `corrected_estimates.csv` corrects
  the model with the coders (the `*_of_tone_frame` rows).
- *Across the whole call, exploratory:* the time head reads every sentence as future, present or past, so calls can
  be compared: does a call with more positive AI talk also talk more about the future in the rest of the call?
  (`tone_time.md`, views 2 and 3). That is a correlation, not a cause.

**How time is trained, and why it is exploratory.** Nobody has coded time yet. `weak_labels.py` labels 86% of
sentences by rule. Of those, 17.3% are future (will, expect, plan to, guidance, next year, could become..., after
taking out call logistics, the legal disclaimer and expectations looked back on), 22.7% past (results and events)
and 59.9% present. In spot checks while the rules were written (50 to 70 sentences at a time, read by eye), roughly
9 in 10 of the future labels were right; the usual misses are call logistics and a past sentence with a
forward-looking clause. A present sentence built on a past participle ("AI is built into every product") is read as
past. That is a spot check, not a validation.

Stage 1 trains the head on a plain random sample of those labels (each step: run 1's batch of 64 from the balanced
sample, plus 64 time sentences), so its probabilities come out at natural rates. Stage 2 keeps training it on rule
labels while the human labels tune the other heads, because a head left alone there drifts: on run 1's saved models,
specificity (whose rules cover most AI sentences) changed its answer on under 1% of sentences in stage 2, but
actuality (whose rules cover few) changed on up to 1 in 5. `eval_report.md` shows how well the time head reproduces
its rules on the 1,063 coded sentences, which it never trains on, and how its answers line up with the coders'
actuality codes. Neither is validation.

To validate it: `python sp493/model/v2_labels.py --make-time-sheet` writes the 888 sentences, shuffled, with an empty
`time` column. Code at least 300 from the top by hand (`sp493/validation/TIME_CODING_GUIDE.md`), rerun `v2_labels.py`
with `--time`, and train again. The reports then test time against those codes, drop the "exploratory" warnings and
add a corrected `future_share`.

**To run it** (under an hour on a free Colab T4, an estimate from run 1's timings):

```bash
python sp493/model/v2_labels.py --tone "<Advik's coded sheet>" "<Tanush's coded sheet>"   # out/v2/human_labels/
SP493_MODEL=v2 python sp493/model/weak_labels.py                                          # ~20 min: time's rule labels
python sp493/model/pack_for_colab.py --v2                                                 # out/colab_v2.tar.gz
```

Upload `colab_v2.tar.gz` to Drive > Georgetown Research > model_training, next to run 1's `colab_bundle.tar.gz`
(v2 reads the windows from it), open `colab_train_v2.ipynb` in Colab with a GPU runtime, and Run all. Everything it
writes goes to `model_training/v2/`; run 1's folders are only read. The notebook stops at the start if Drive's
windows or encoder are not the ones the labels were built for. Then copy `v2/results/*` into `results_v2/`.

The same steps by hand, on a machine with a GPU:

```bash
export SP493_MODEL=v2
python sp493/model/finetune.py --stage weak     # starts from out/checkpoints/encoder_pretrained.pt (run 1's)
python sp493/model/finetune.py --stage human
python sp493/model/evaluate.py                  # results_v2/eval_report.md
python sp493/model/score_corpus.py              # results_v2/call_scores.csv, corrected_estimates.csv
python sp493/model/tone_time.py                 # results_v2/tone_time.md, tone_time.csv
python sp493/model/strict_tone.py <his v3 coded sheet> --oof sp493/model/out/v2/human_labels/oof_predictions.csv
                                                # results_v2/strict_tone.md, strict_tone.csv
```

`train_on_colab.py --v2` does the upload, the training and the reports from a terminal instead of the notebook's
Run all (see the top of that file).

**What v2 adds to the outputs.**
- `call_scores.csv`, per call: `time_future_share`, `time_present_share`, `time_past_share` (all sentences),
  `time_future_share_of_ai` and `_of_non_ai`, `positive_future_share_of_ai`, `positive_unrealized_share_of_ai`
  (positive talk about something planned or hypothetical), and the actuality mix now that actuality has human labels.
- `corrected_estimates.csv`: run 1's measures again, and for the population the tone sample was drawn from (48,711
  sentences): the AI, positive, realized / planned / hypothetical, positive-and-realized and
  positive-and-not-yet-realized shares, each corrected with the coders' labels.
- `tone_time.md`: the three views above.
- `strict_tone.md` (from `strict_tone.py`): Prof. Schloetzer's strict tone column, returned Dec 13 with his 900
  sentences. It is his tone, except that a positive sentence about an aim or the future becomes neutral. Human codes
  only: the share of positive AI talk that is aspirational, by period and firm type.

**Where it stands (Dec 13).** Trained, evaluated and scored on all 10,490 calls. Against the human codes, out of fold
(`results_v2/eval_report.md`):

| Head | Coded sentences | Result |
|---|---:|---|
| about_ai | 888 | F1 0.920 (95% interval 0.890 to 0.946), the same as run 1; no clear difference from the keyword filter (0.889) |
| tone | 347 | accuracy 0.663, kappa 0.319: moderate |
| actuality | 165 | accuracy 0.673, kappa 0.331: moderate; planned is the weak class (5 of 16 found) |
| specificity | 0 | not validated, not reported |
| time | 0 | not validated. It gives its own rules' answer on 97.9% of the coded sentences, which shows it learned the rules, not that the rules are right |

The one human check of the time head so far: on the 90 AI sentences Prof. Schloetzer coded positive, P(future)
separates the 38 his strict rule calls aspirational from the rest with AUC 0.73 (0.61 to 0.83); the actuality head's
P(planned or hypothetical) does it with AUC 0.77 (0.66 to 0.87). Coding time (above) is the open step.

Checked on a second machine (Dec 15): from the held-out predictions and per-sentence scores on Drive, `evaluate.py`,
`score_corpus.py`'s roll-ups and `tone_time.py` rewrite `eval_report.md`, `eval_metrics.json`, `call_scores.csv`,
`corrected_estimates.csv` and `tone_time.md` exactly as committed. `strict_tone.md` was not rebuilt there: it needs
the v3 coded sheet. A download of Drive's `model_training/v2/` belongs in `training_data_12.12/model_training/v2/`.

Before training, the pipeline was tested end to end with a tiny model, and both stages at real size on a CPU for a few
steps. With the edited scripts run 1 still draws exactly its stage 1 sample and rewrites `results/` byte for byte.

## Smoke test (seconds, tiny model)

```bash
python sp493/model/pretrain.py --smoke
python sp493/model/finetune.py --stage weak --smoke
python sp493/model/finetune.py --stage human --smoke   # needs out/human_labels_smoke/ (made-up labels)
python sp493/model/evaluate.py --smoke
python sp493/model/score_corpus.py --smoke
python -m pytest tests                                 # from the repository root
```

Smoke runs resume like real ones; add `--fresh` to rerun from scratch. Smoke outputs (`smoke_*`) are git-ignored.
For v2, set `SP493_MODEL=v2`, copy `out/v2/human_labels/human_labels.csv` into `out/v2/human_labels_smoke/`, and add
`python sp493/model/tone_time.py --smoke` at the end.

## Keep it private

The windows, the bundle, checkpoints, per-sentence scores and the coder sheets all come from third-party transcripts.
They stay on the laptop and in the team's Drive folder, and never go in git or anywhere public. `.gitignore` covers
them. Only the tokenizer, code, figures, `results/` and `results_v2/` (aggregate numbers) are committed, with one
exception made on purpose: run 1's trained model (`final.pt` and the five fold models) and its sentence scores
(`scores/probs.npy`) are in git through Git LFS, under `training_data_12.12/model_training/` (see `.gitattributes`).
