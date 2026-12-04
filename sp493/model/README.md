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

## Where it stands (Dec 3, 2026)

| | State |
|---|---|
| Tokenizer, windows, weak labels | Done and checked on the full corpus |
| Training, evaluation, scoring and bias-correction code | Done. 105 repository tests pass, and the smoke run goes end to end |
| Pretraining (stage 0) | **Not run yet.** The Colab bundle is built; upload it and run the notebook (below) |
| Weak-label stage (stage 1) | Not run yet; runs right after pretraining |
| Human labels (task 1, 900 sentences) | **Being coded** by Prof. Schloetzer and an RA; not expected before Dec 4 |
| Human stage, evaluation, corpus scores (stages 2-3) | Waiting for the human labels |

**Read before using the returned sheets.** The sheet the coders received, `validation_sample_v2_coding.csv` (built by
Advik, sent Nov 21), is **not** our `sp493/validation/sample.csv`:

- Only 529 of its 900 sentences are in `sample.csv`. Rebuilding our sample from today's corpus matches 599.
- Its sampling design differs: post-ChatGPT cells get about twice the pre-ChatGPT count, so the weights in
  `sample_key.csv` do not apply to it.
- About 20 of its sentences are not in our S&P 493 corpus at all (at least one is from a Mag 7 call).
- Its layout differs: `S0001`-style ids, one `about_AI` / `tone` / `coder` column per sheet, no ticker.

So `labels.py` and `sp493/validation/score.py` cannot read the returned sheets yet. **We need Advik's v2 key**: each
`S####` id with its source unit id, stratum cell, cell population and sampling weight, plus the script or seed that
built it. It holds no transcript text, so it can be committed. Once it is here, both scripts get a v2 reader.

Labels must be coded by hand. A sheet made with AI help, even one reviewed afterwards, is not a human label and
cannot train or evaluate this model.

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
  2. Five-fold cross-validation on the human labels, grouped by firm, so a firm is never in both training and test.
     It also calibrates a temperature per head.
  3. Score every sentence, roll up per call, and correct the estimates with the human sample (DSL).

## The pipeline

| Step | Script | Needs | Output (local only unless noted) | Status |
|---|---|---|---|---|
| Tokenizer | `tokenizer.py`, `check_tokenizer.py` | sentences | `out/tokenizer.json` (committed) | done |
| Windows | `windows.py` | sentences, tokenizer | `out/windows/` (5,169,766 windows) | done |
| Weak labels | `weak_labels.py` | sentences | `out/weak_labels/` | done |
| 0. Pretrain | `pretrain.py` | windows | `out/checkpoints/encoder_pretrained.pt` | to run on Colab |
| 1. Weak stage | `finetune.py --stage weak` | pretrained encoder, weak labels | `out/checkpoints/stage1.pt` | to run (minutes) |
| Human labels | `labels.py` | the returned sheets, the v2 key | `out/human_labels/human_labels.csv` | waiting (see above) |
| 2. Human stage | `finetune.py --stage human` | stage 1, human labels | `final.pt`, out-of-fold predictions | waiting |
| Evaluate | `evaluate.py` | out-of-fold predictions | `results/eval_report.md`, `eval_metrics.json` (committed) | waiting |
| 3. Score | `score_corpus.py` | final model | `out/scores/probs.npy`; `results/call_scores.csv`, `corrected_estimates.csv` (committed) | waiting |

What the weak labels cover (`out/weak_labels/summary.json`):

| Head | Windows labeled | Split |
|---|---|---|
| about_ai | 5,137,186 | 51,390 yes, 5,085,796 no |
| tone | 50,851 | 20,951 positive, 28,589 neutral, 1,311 negative |
| specificity | 38,379 | 3,556 quantified, 11,894 concrete, 22,929 vague |
| actuality | 14,233 | 4,117 realized, 1,170 planned, 8,946 hypothetical |

They only need to be roughly right: the human labels correct them, and the rules abstain when unsure.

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

Tests: `tests/test_model.py`, `tests/test_tokenizer.py`, `tests/test_check_tokenizer.py`.

## Training on Colab

Only pretraining is heavy. On this Mac it takes about 6.6 hours on the GPU and slows everything else down, so use
Google Colab:

1. Laptop: `python sp493/model/pack_for_colab.py`. This writes `out/colab_bundle.tar` (1.39 GB: code, tokenizer,
   windows, weak labels and the sampling keys; no raw text).
2. Upload it to Google Drive > **Georgetown Research > model_training**. "Georgetown Research" is shared from
   Advik's Drive, so add a shortcut to it in My Drive (right-click > Organize > Add shortcut) or Colab cannot see it.
   Delete the local tar afterwards; the laptop disk is nearly full.
3. Open `colab_train.ipynb` in Colab with a GPU runtime. Run cells 1-3 (Drive, unpack, GPU check), then stage 0 and
   stage 1. The stage 2 and 3 cells wait for the human labels.
   - The free T4 works (a few hours of pretraining). Colab Pro's L4 or A100 takes about an hour.
   - Every output goes straight to the Drive folder: `checkpoints/`, `logs/`, `results/`, `scores/`.
     `checkpoints/run_history.jsonl` records each run's settings, GPU and library versions.

**Nothing is lost if training breaks.**
- Checkpoints are written to a temporary file and then swapped in, and the previous one is kept as `*_prev.pt`. If
  the newest is damaged, the scripts load the backup.
- Every stage resumes by default. After a disconnect, rerun cells 1-3 and then the cell you were on.
  - Pretraining saves every 500 steps.
  - The weak stage saves every 1,000 steps, with its exact training sample.
  - The human stage saves each fold as it finishes.
  - Scoring records its progress as it goes.
- Starting over takes a deliberate `--fresh`.

The weak and human stages also run on the laptop (minutes to under an hour).

## When the coded sheets come back

1. **Get Advik's v2 key first** (see "Where it stands"). Without it the labels cannot be weighted or checked.
2. Save each returned sheet as CSV (not .xlsx) in `sp493/validation/labels/`. That folder is git-ignored, because
   the sheets hold transcript text.
3. Add the v2 reader to `sp493/validation/score.py` and `labels.py`, then check agreement between the two coders
   before anything else. Disagreements get adjudicated into a separate file; `labels.py` takes it with
   `--task1-adjudicated`.
4. Run `labels.py`. It links each item to its window by the text the coders saw and prints how each one matched.
   Every item should match; look at anything listed as unmatched.
5. Upload `out/human_labels/human_labels.csv` to Drive > model_training > `labels/`. In Colab, rerun cells 1-3 (cell
   2 copies the labels in), then the stage 2 and 3 cells. The human stage notices when the labels changed and redoes
   the folds.
6. Commit `results/` only: numbers, no text.

Task 2 (400 AI sentences coded for tone, specificity and actuality; `sp493/validation/AI_TALK_CODING_GUIDE.md`) is
drafted but not sent. Until it is coded, the tone, specificity and actuality heads are trained on weak labels only,
so treat them as provisional. The v2 sheet does have a `tone` column; once the v2 reader exists, the coders' tone
labels on AI sentences can train the tone head too.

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

## Keep it private

The windows, the bundle, checkpoints, per-sentence scores and the coder sheets all come from third-party transcripts.
They stay on the laptop and in the team's Drive folder, and never go in git or anywhere public. `.gitignore` covers
them. Only the tokenizer, code, figures and `results/` (aggregate numbers) are committed.
