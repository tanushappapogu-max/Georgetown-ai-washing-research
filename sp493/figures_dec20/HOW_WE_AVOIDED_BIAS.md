# How we kept the AI washing result from being something we put there

The fair question about this project: we built the model, we wrote the rules, and we expected to find AI washing.
Could we have nudged the result? Below is what stops that, how anyone can check it, and what we still can't rule out.
Every claim points to a file or commit in this repo.
Four charts that show this are in [`../figures_dec20_checks/`](../figures_dec20_checks/).

## 1. We didn't pick the firms, the calls or the dates

- **The firms are fixed.** The S&P 493 is the S&P 500 minus the seven largest tech firms, and the list
  (`sp493/universe.csv`, with its hash in `universe.sha256`) was committed on Oct 28, weeks before any model existed.
- **We use every call.** All 10,490 calls from 487 firms, 2021Q1 to 2026Q2. No firm or call is dropped for its
  result.
- **The before/after line isn't ours.** It's ChatGPT's public launch, Nov 30, 2022, set at the start of the
  project.

## 2. The hand codes came first, and the coders were blind

- **Prof. Schloetzer coded 900 sentences before the model was trained.** His codes were in by Dec 10; the first model was
  trained on Dec 11. His codes couldn't be shaped by the model's output.
- **The coders couldn't tell when a sentence was from.** His sheet, and ours later, showed only an opaque id, the
  sentence, and one sentence either side. No firm, date, source, or whether our keyword filter flagged it
  (`build_sample_v2.py`, `build_tone_sample.py`). So he couldn't code "after ChatGPT" sentences differently on purpose.
  (The wording itself can hint at the era, for example "generative AI"; see section 6.)
- **The sample was drawn by a fixed rule, not by hand.** A third of the 900 from before ChatGPT, a third from
  ChatGPT to 2024Q3 and a third after, picked by a fixed seed and hash, so we couldn't choose friendly sentences.
- **No AI-assisted labels.** A second coder's sheet turned out to be made with AI help, so we threw it out. Only
  people's own codes are used: Prof. Schloetzer's, Tanush's and Advik's.

## 3. We wrote the plan down before training, and git timestamps it

The model README's section "The plan, fixed before training" was committed on **Dec 10 at 23:28** (commit
`bf560e0`). The first results were committed on **Dec 11 at 10:11** (`cb38130`). The plan fixed in advance:

- the main test (F1 on whether a sentence is about AI, over his 888 sentences, at a 0.5 cutoff),
- the baseline to beat (the keyword filter),
- the rule for calling the model better or worse (only if the 95% range of the difference leaves out zero),
- no tuning of settings on the hand codes, and "one run counts; any rerun is disclosed".

We kept to it. The model's F1 was 0.92 against the filter's 0.89, and because the range just touches zero we
reported it as **"no clear difference"**, not as a win.

**What the plan did not cover: the AI washing measure.** The Dec 10 plan said washing would not be reported, because
nobody had hand-coded whether AI talk was about something done or something planned. We coded that on Dec 12, and the
share of upbeat AI talk that is about plans was added with the second model that evening (`8bf9a6a`), after the first
results. So the promise result is **exploratory**, not a test we committed to in advance.

## 4. The model never grades its own homework

- **Pretraining uses no labels at all.** The model first learns language by filling in masked words on 5.2 million
  stretches of call text. It never sees a label in this step, so it can't learn "after ChatGPT = promises" here.
- **The starter rules come from the coding guide, not from the answers.** The word rules that give the model its
  first rough labels were written from the coding guide, never from the hand codes it is tested on.
- **Five-fold testing, split by firm.** The hand-coded sentences are split into five groups by firm. The model is
  trained on four and tested on the fifth, five times over. A firm's sentences are never in training and testing at
  once, and every score we report is on sentences the model never trained on.
- **Every call is scored by a model that never saw that firm's hand codes.**

## 5. We correct the model's mistakes with the hand codes, and show the uncertainty

- **Error correction.** The model's counts are corrected with the hand codes using design-based supervised learning
  (Egami et al. 2023, `sp493/model/dsl.py`). If the model over-calls promises, the correction pulls the number back
  toward what people coded.
- **Ranges on everything.** The headline numbers come with 95% ranges from 2,000 resamples, and we print them even
  when they cross zero.
- **Separate measures agree.** The rise in promises shows up in Prof. Schloetzer's own codes (no model), in our hand
  codes (no model), and in the corrected model (chart 03). If the model were inventing the pattern, the two
  model-free measures wouldn't show it.
- **Same firm vs itself.** Chart 02 compares each firm with its own past. That removes changes in which firms talk,
  and any constant lean in the model cancels out, because the same model reads both periods.
- **A blind check on tone.** Advik coded 50 of Prof. Schloetzer's sentences without seeing his codes. Advik agreed
  with the professor about as well as the model did (kappa 0.69 vs 0.61 on the same 44), so the model isn't reading
  tone in some odd way of its own (`sp493/validation/blind_tone_results.md`).

## 6. We report what cuts against us

A tilted analysis hides the weak spots. These are in the results:

- **No single measure is statistically significant yet.** The corrected rise in promises is +10 points with a 95%
  range of −9 to +30. It rose in 84% of resamples, but the range crosses zero. Chart 03 says so on its face.
- **Non-tech firms barely moved:** +3 points (−29 to +34), against +16 for tech.
- **Tone agreement is moderate** (kappa 0.32 with hand codes). We investigated it instead of hiding it.
- **The model ties the rules on "done vs planned"** (chart 05) and doesn't clearly beat the keyword filter on
  "is it AI".
- **The second model is disclosed as a second run.** The v2 model (more hand codes, plus a time head) was added after
  the first run's results were seen. It is reported next to run 1, never in its place (`sp493/model/README.md`).

## 7. What we can't rule out yet

- **We had seen keyword counts before the sample was drawn.** Our first counts of AI talk are from Nov 7 and the
  900 sentences were drawn on Nov 21, so we already knew AI talk rose after ChatGPT. The fixed rule and the blind
  sheet are what kept that out of the codes. The counts said nothing about promises versus results.
- **The model's future / present / past reading has no hand codes behind it.** It has only been checked against the
  rules it learned from and a small overlap with the professor's codes. Until at least 300 sentences are coded by hand
  (`sp493/validation/TIME_CODING_GUIDE.md`), it stays exploratory. The promise share doesn't use it.
- **Most hand codes are from one expert, who is also an author.** Advik's blind check is a second look on tone, but
  there's no full second coding of the 900.
- **Wording can give away the era.** Coders saw no dates, but a sentence that says "generative AI" is clearly recent.
- **The same-firm result (chart 02) uses raw model scores.** Its range covers which firms were sampled, not the
  model's errors, so it is narrower than a full range would be.
- **Talking about plans isn't lying.** What we measure is AI talk growing faster than talk about AI already in use,
  especially in the promise part. That pattern is what AI washing looks like from the outside. Proving that a given
  firm overstated what it does would take outside evidence (spending, products, filings).

## Check it yourself

| What | Where |
|---|---|
| The firms | `sp493/universe.csv`, `universe.sha256` (Oct 28) |
| First keyword counts | commit `7a0a71f` (Nov 7) |
| When the promise measure was added | commit `8bf9a6a` (Dec 12) |
| How the hand-coding sample was drawn, and what coders saw | `sp493/validation/build_sample_v2.py`, `build_tone_sample.py` |
| The plan, before training | `sp493/model/README.md`, commit `bf560e0` (Dec 10) vs results `cb38130` (Dec 11) |
| Training and the firm-split testing | `sp493/model/README.md`, `finetune.py`, `config.py` |
| Error correction | `sp493/model/dsl.py`, `results_v2/corrected_estimates.csv` |
| Every number in the charts | `sp493/figures_dec20/data/`, `sp493/model/results_v2/` |
