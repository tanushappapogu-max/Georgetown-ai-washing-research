# Quick tone coding (about 30 minutes)

Each of you has your own sheet: `tone_sheet_tanush.csv` or `tone_sheet_advik.csv`, 100 sentences each. Every
sentence mentions AI. Fill in one column, `tone`, using these exact words:

| `tone` | when |
|---|---|
| `positive` | AI as an opportunity, a benefit, a strength, growth, or something they're excited or confident about |
| `negative` | AI as a risk, a cost, a threat, a disappointment, or something they're cautious about |
| `neutral` | a factual description, or a question, without taking a side |
| `not_ai` | the sentence isn't really about AI (for example "agents" means insurance agents) |

- Judge how the speaker frames **AI** in the `text` sentence, not the company's results in general.
- `previous_unit` and `next_unit` are there for context only.
- If it has both, go with the stronger one. If they really balance out, use `neutral`.
- Analyst questions are usually `neutral`, unless the question clearly has a stance ("Aren't you worried AI will
  hurt pricing?" is `negative`).
- `notes` is optional: a few words on anything tricky.

25 sentences are in both sheets, so please code on your own and compare afterward. Save with your initials in the
name (for example `tone_labels_TA.csv`). Don't change the `item_id` column.

How the list was drawn: `build_tone_sample.py`. Hidden details per item (firm, quarter, model scores, weight):
`tone_key.csv`.
