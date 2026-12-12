# Time coding: is the sentence about the future, the present or the past?

The sheet is `sp493/validation/time_coding_sheet.csv` (`python sp493/model/v2_labels.py --make-time-sheet` writes it,
and will not overwrite one that is already there): the 888 sentences
Prof. Schloetzer coded, in random order. Most are not about AI. That is on purpose: the time head reads every
sentence of a call. Fill in one column, `time`, using these exact words:

| `time` | when | examples |
|---|---|---|
| `future` | what the company, its customers or the market will, may or should do or become: plans, expectations, guidance, forecasts, hopes, possibilities, and questions that ask about them | "We expect margins to expand next year." "AI could change how we underwrite." "We raised our full-year guidance." "How should we think about capex in 2027?" |
| `past` | results, events and decisions that have already happened, including the quarter being reported | "Revenue grew 12%." "We launched the assistant in March." "Growth came in ahead of what we expected." |
| `present` | how things stand now, general statements and opinions, and anything about the call itself | "AI is built into every product we sell." "We have a strong balance sheet." "Thank you, operator." "I'll now turn the call over to Maria." |

- Code the `sentence`. `preceding_sentence` and `following_sentence` are there for context only.
- Go by what the sentence is about, not only its grammar. "I'll now turn the call over to Maria" and the legal
  notice about forward-looking statements are about the call: `present`. "Better than we expected" looks back: `past`.
- If a sentence does more than one, `future` wins over `past`, and `past` over `present`. "Revenue grew 12%, and we
  expect that to continue" is `future`.
- Greetings, thanks, speaker names and fragments are `present`.
- Start at the top and stop where you like, but code at least 300. The order is random, so any first N rows are a
  fair sample. Leave the rest blank.
- By hand only, with no AI help, not even for a first pass: a sheet made with AI help is not a human label.
- `coder`: your initials. `notes` is optional: a few words on anything tricky.
- Don't change the `order` or `sample_id` columns.

If two people code, each works on their own copy without comparing; a row coded by both counts only where they agree,
so between you, code some rows past 300. Give every copy after `--time`.

When it is coded:

```bash
python sp493/model/v2_labels.py --tone "<Advik's tone sheet>" "<Tanush's tone sheet>" --time sp493/validation/time_coding_sheet.csv
python sp493/model/pack_for_colab.py --v2      # then upload colab_v2.tar.gz and Run all in colab_train_v2.ipynb
```

The time head is then tested against these codes (`results_v2/eval_report.md`), and the report stops calling its
numbers exploratory. The sheet holds transcript text: keep it out of git. `.gitignore` ignores any file with "coding
sheet" or "coding_sheet" in its name, wherever it is, and any `.xlsx` in this folder.
