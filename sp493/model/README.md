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

## Where it stands (Dec 10, 2026)

**Ready to train.** Nothing is waiting on anyone: build the bundle, upload it, and Run all in Colab.

| | State |
|---|---|
| Tokenizer, windows, weak labels | Done. All 5,169,766 windows, their metadata and their weak labels were re-derived from the corpus and matched |
| Human labels | **Done.** Prof. Schloetzer coded all 900 sentences by hand; 888 are in our corpus and linked to their windows |
| Training, evaluation, scoring and bias-correction code | Done and tested; the whole notebook was rehearsed with the real labels and a tiny model |
| Pretraining and everything after it | **Not run yet** |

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
| 0. Pretrain | `pretrain.py` | windows | `out/checkpoints/encoder_pretrained.pt` | to run on Colab |
| Human labels | `build_v2_key.py`, `labels.py --v2` | the coded sheet | `sample_v2_key.csv` (committed), `out/human_labels/human_labels.csv` | done |
| 1. Weak stage | `finetune.py --stage weak` | pretrained encoder, weak labels, human labels (to leave those sentences out) | `out/checkpoints/stage1.pt` | to run on Colab |
| 2. Human stage | `finetune.py --stage human` | stage 1, human labels | five fold models, `final.pt`, out-of-fold predictions | to run on Colab |
| Evaluate | `evaluate.py` | out-of-fold predictions | `results/eval_report.md`, `eval_metrics.json` (committed) | to run on Colab |
| 3. Score | `score_corpus.py` | the fold models | `out/scores/probs.npy`; `results/call_scores.csv`, `corrected_estimates.csv` (committed) | to run on Colab |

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

Tests: `tests/test_model.py`, `tests/test_v2_labels.py`, `tests/test_tokenizer.py`, `tests/test_check_tokenizer.py`.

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
