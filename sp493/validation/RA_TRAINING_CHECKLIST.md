# RA training checklist: AI-sentence coding (one page)

*For the coder training session. Led by Tanush. Read with `CODING_GUIDE.md`.*

## Before the session (Tanush)

- [ ] `sample.csv` rebuilt and checked (`SAMPLE_PREREQUISITE.md`), then split into
      `sample_labels_C1.csv` and `sample_labels_C2.csv` by `make_coder_copies.py`.
- [ ] Each coder gets **only their own file**, plus `CODING_GUIDE.md` and this checklist.
- [ ] `sample_key.csv` and `strata_population.csv` stay with the research team. Coders never see them,
      and nobody mentions them in the session.

## Who codes

- [ ] **Two independent coders.** Each codes every row alone, without discussing rows until both files
      are returned. Coder 1 fills only the `coder1_` columns; coder 2 fills only the `coder2_` columns.
- [ ] Practice only on the made-up examples in the guide, never on rows from the sample.

## What to code

- [ ] **Code `about_ai` first, for every row:** `1` (about AI), `0` (not about AI) or `unclear`.
      This is the only required label.
- [ ] The label is about the **middle sentence (`text`) only**.
- [ ] Use `previous_unit` and `next_unit`, **one sentence on each side, for context only**: to work out
      what "it", "this" or "the model" refers to. A sentence does not count as AI just because a
      neighbour mentions AI.
- [ ] Go by what is on the page, not by what you know about the company or what it did later.
- [ ] Walk through the hard words together: "model" (business or product model vs. AI model), "agent"
      (a person vs. AI agents), "algorithm", "inference" and "tokens".

## Blinding

- [ ] Coders are not told the date or quarter, the transcript source, how the sentence was picked,
      or what the keyword filter said about it. The `V####` ids are deliberately meaningless.
- [ ] Do not guess or discuss the sample's design during the session. If a coder asks why a sentence
      was chosen, the answer is: "Many are random; we can't say more until coding is done."

## Unclear cases

- [ ] Use `unclear` only when you genuinely cannot tell, and write a few words in `notes` saying why.
- [ ] Flag anything else odd (garbled text, a sentence from the wrong company, a cut-off sentence) in
      `notes`. Do not fix or skip the row.

## Tone

- [ ] **Tone is optional** (`positive`, `neutral`, `negative`, only for rows coded `1`). Skip it if you
      are short on time. It stays optional unless the research team formally upgrades it to a
      required, validated protocol. Nothing about tone is reported until then.

## Not part of this training

- [ ] **Specificity** (vague vs. concrete) and **actuality** (future, planned or implemented) are
      **future modules**. Do not code them, invent columns for them, or put them in `notes`. They have
      their own guide and sheet (part 2, `AI_TALK_CODING_GUIDE.md`), handed out only after the
      `about_ai` labels are complete and adjudicated.

## After coding

- [ ] Save the file with your initials (e.g. `sample_labels_C1_JS.csv`), change no other columns, and
      return it privately to Tanush.
- [ ] Tanush runs `score.py` for agreement and builds a disagreement-only adjudication sheet. Coders
      meet afterwards to adjudicate those rows only.
