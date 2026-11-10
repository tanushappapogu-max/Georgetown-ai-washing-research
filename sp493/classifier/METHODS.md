# Classifier robustness check: methods (draft for the paper)

*Status: pending/conditional on adjudicated human validation. No results yet.*

**Purpose.** Our primary measure of AI talk is a fixed keyword filter, kept unchanged from the Mag 7 study
so the two samples are comparable. As a robustness check, we also train a classifier to judge from meaning
rather than keywords whether a sentence is about AI. We then ask whether it gives the same picture of AI
talk before and after ChatGPT. The classifier does not replace the keyword measure.

**Human labels.** Two coders independently code a stratified sample of about 900 sentences, following a
written coding guide. The sample is stratified by period, transcript source, keyword-filter tier and firm.
Coders see the sentence with one sentence of context on each side. They are not told the date, the source
or why the sentence was chosen.
- Each sentence is coded as about AI (1), not about AI (0), or unclear.
- Disagreements are settled by adjudication, and the adjudicated label is the gold standard.
- Sentences that remain unclear are excluded and reported.
- We report agreement (Cohen's kappa) and how disagreements were resolved.

**Features.** Each sentence is encoded together with the sentence before and after it, with explicit
markers separating the three. The neighbours help resolve words such as "it" or "the model"; the label
still refers only to the middle sentence. We use a pretrained sentence encoder (all-mpnet-base-v2) without
fine-tuning, so each sentence becomes a fixed-length vector.

**Classifier.** A logistic regression with L2 regularisation maps the vector to a probability that the
sentence is about AI. We do not reweight the classes; instead we tune the decision threshold, as described
below.

**Validation without leakage.** All performance figures come from grouped cross-validation by firm. Each
firm's sentences are held out together, so the classifier is always tested on firms it never saw in
training.
- Within each training split, a second grouped cross-validation, over training firms only, chooses the
  regularisation strength (by log loss) and the decision threshold (by F1).
- The held-out firms are then scored once.
- Metrics, reported overall and by period, source, sector and keyword-filter tier: precision, recall,
  specificity, F1, kappa against the gold labels, ROC-AUC and PR-AUC.
- Metrics are weighted back to the population with the sampling weights, with firm-bootstrap 95% confidence
  intervals.
- Strata with too few labeled sentences are reported as such, not estimated.

**Calibration.** We check whether predicted probabilities match observed rates. We report the Brier score,
expected calibration error and a reliability plot.

**Comparison with the keyword filter.** On the same held-out sentences, we compare the classifier with the
keyword filter, which counts a sentence as about AI if it has a core or weak keyword. We compare them
overall and on the weak-only matches, especially sentences flagged only by the word "model", which is the
filter's most ambiguous rule. An exact McNemar test compares the two.

**Full corpus and error correction.** Only a classifier that clears a pre-set quality bar scores the full
corpus. The bar is out-of-fold kappa of at least 0.6 and Youden's J of at least 0.5.
- We recompute call-level AI shares and the before/after-ChatGPT change with firm-bootstrap confidence
  intervals, side by side with the keyword measure computed on the same units.
- Because both measures misclassify some sentences, we also report Rogan–Gladen corrected shares. This
  correction uses the out-of-fold sensitivity and specificity.
- The correction assumes that these error rates carry over from the validation sample to the corpus. It is
  not reported when sensitivity + specificity − 1 is too small for a stable correction. Values outside
  [0, 1] are clipped and flagged.
- Very short sentences without any AI keyword were excluded from the coding sample. They are therefore
  treated as not about AI by both measures.

**Limitations.**
- The classifier learns from roughly 900 labels from one coding team. Its errors may follow the coders'
  reading of the guide.
- The encoder is a general-purpose model that was not trained on earnings calls.
- Performance on small strata, such as machine transcripts, is uncertain.
- The error correction relies on transportable sensitivity and specificity.
- A classifier can also drift in ways a fixed keyword list cannot.

For these reasons the frozen keyword filter remains the primary, comparable measure. The classifier only
tells us whether the main conclusions survive a different way of measuring AI talk. Neither measure says
whether any firm is "AI washing."
