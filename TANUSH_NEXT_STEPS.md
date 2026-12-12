# AI diffusion project — immediate handoff for Tanush and Advik

## The decision from the Schloetzer meeting

The paper's near-term subject is **AI diffusion in earnings-call language**, not AI washing, financial
returns, stock volatility, or risk-factor disclosure.  The core result is the staged adoption pattern:
the early ChatGPT wave, later adoption, and firms for which AI is not yet a regular topic.  Financial
outcomes are a later extension, after the diffusion evidence is credible.

Professor Schloetzer asked for three concrete deliverables before a substantive draft review:

1. A human-coded, stratified validation set of about 900 sentences, with the professor and the RA
   participating.  Coders need one sentence of context on each side and must be blind to why the
   sentence was sampled.
2. A transparent table of the companies in the adoption buckets: the first 62, the middle group,
   the 134 later adopters, and the 166 that are not regular AI discussants yet.
3. A reproducible technical write-up first; interpretive examples second.  The firm-by-quarter heat map
   is the likely lead figure, with clear explanatory text.

He liked the proposed tone, specificity, and actuality dimensions.  Actuality (future / planned /
implemented) is especially promising for explaining the difference between waves, but it is an
**extension after the basic about-AI validation works**.  Do not claim tone, specificity, actuality,
or an "AI-washing" result until there are human labels and model-validation results.

## Current repository reality

- The complete keyword measurement exists: `sp493/analysis_full/call_measures.csv` covers 10,491
  company-quarters, and the published figures already reproduce the diffusion result.
- The 900-unit sample design, blind key, coding guide, agreement scorer, and a separate classifier
  robustness-check pipeline already exist under `sp493/validation/` and `sp493/classifier/`.
- The text-bearing `sp493/validation/sample.csv` is deliberately local/ignored and is not presently
  in this checkout.  Regenerate it from `sp493/analysis_full/sentences.csv.gz` before the training
  meeting; the sentence-level file is likewise local/ignored.
- The company-onset output already exists at `sp493/figures_nov13/data/01_firm_onsets.csv`: 72 pre-ChatGPT
  firms, 62 in Wave 1, 53 middle joiners, 134 in Wave 2, and 166 not yet regular.  The requested appendix
  should use this file, rather than re-create the buckets by hand.

## Proposed split

### Tanush — validation and modeling owner

1. Before the RA meeting, regenerate the blinded 900-row `sample.csv`, confirm that it has one prior and
   one following sentence where available, and make two separate copies for the two coders.
2. Lead the 20-minute coder training: explain `about_ai`, demonstrate ambiguous `model` / `agent` /
   `algorithm` cases, then explain the tone field.  Agree during that meeting whether tone is mandatory
   for AI-positive sentences.  Do not expose the sample key, date, source tier, or filter tier.
3. Track completed coding files, run `sp493/validation/score.py`, and prepare a disagreement-only
   adjudication sheet.  Keep all text and labels in ignored/private locations.
4. After adjudication, run the existing classifier steps in the documented order.  Treat its output as a
   robustness check only; it may score the full corpus only if its pre-set validation gate passes.
5. Then propose an add-on actuality/specificity module and a small pilot, rather than expanding the
   current 900-row task silently.

### Advik — diffusion results and paper owner

1. Produce the requested appendix table from `01_firm_onsets.csv`: one row per company, with ticker,
   name, sector, tech/non-tech, onset quarter, bucket, and post-period core-AI share.  Add a short,
   reproducible definition of "regular talking point" (at least 3 core-AI sentences and at least half
   of subsequent calls).
2. Draft the technical methods/results backbone: corpus and eligibility, source hierarchy, frozen
   filter and core-versus-weak distinction, onset/bucket rule, validation-sampling design, and all
   reproducibility commands.  Keep interpretations—such as Nvidia or data firms—as a later section.
3. Write the explanatory language around the heat map: it shows a descriptive diffusion pattern; it
   does not identify causal effects of ChatGPT or prove implementation.
4. After labels arrive, integrate Tanush's validation outputs, update the tables/figures, and send
   Professor Schloetzer a stapled-together draft for his review.

## Not now

- Do not add stock returns, margins, investor sentiment, volatility, or risk-factor analyses now.
- Do not call the descriptive keyword findings "AI washing."
- Do not train the proposed 20-million-parameter encoder before the human labels are finished and
  adjudicated.  The repository's smaller held-out classifier is the appropriate first validation step.

## Immediate sequence

1. Get the RA introduction and schedule the shared training session.
2. Regenerate and distribute the blinded sample; hold the training.
3. In parallel, create the bucket appendix and technical draft.
4. Collect two independent coding files, adjudicate disagreements, score agreement and measurement error.
5. Run the classifier robustness check only if its gate is met; then finalize the diffusion draft.
