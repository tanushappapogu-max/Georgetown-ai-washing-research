# Quick tone and timing coding (about 40 minutes)

Each of you has your own Google Sheet in Drive > Georgetown Research > Tone coding: "Tone coding sheet (Tanush)"
or "Tone coding sheet (Advik)", 100 sentences each. Every sentence mentions AI. Fill in the two yellow dropdowns
on the Coding tab; the same rules are on the sheet's "How to code" tab.

## Tone: how does the speaker frame AI?

| `tone` | when |
|---|---|
| `positive` | AI as an opportunity, a benefit, a strength, growth, or something they're excited or confident about |
| `negative` | AI as a risk, a cost, a threat, a disappointment, or something they're cautious about |
| `neutral` | a factual description, or a question, without taking a side |
| `not_ai` | the sentence isn't really about AI (for example "agents" means insurance agents); leave actuality blank |

## Actuality: has it happened yet, or is it talk about the future?

| `actuality` | when |
|---|---|
| `realized` | already done, launched, in use, or producing results, including pilots running now. "We deployed...", "...is now live", "...saved us..." |
| `planned` | a specific plan or commitment for the future. "We will launch it next quarter," "we're building..." |
| `hypothetical` | a possibility, a hope, a belief or a general view, with no commitment. "AI could transform the industry," "we believe AI will matter." |

Positive talk that is only hypothetical is the future hype we want to measure.

## Tips

- Judge how the speaker frames **AI** in the `text` sentence, not the company's results in general.
- `previous_unit` and `next_unit` are there for context only.
- If a sentence has both tones, go with the stronger one. If they really balance out, use `neutral`.
- For actuality, go with the main claim about AI. Future-sounding talk with no concrete plan behind it is
  `hypothetical`.
- Analyst questions: tone is usually `neutral`, unless the question clearly has a stance ("Aren't you worried AI
  will hurt pricing?" is `negative`). For actuality, use what the question is about: results of something already
  launched is `realized`, a stated plan is `planned`, and a general "how do you think about AI?" is `hypothetical`.
- `notes` is optional: a few words on anything tricky.

25 sentences are in both sheets, so please code on your own and don't open the other sheet until you're both done.
Don't change the `item_id` column.

How the list was drawn: `build_tone_sample.py`. Hidden details per item (firm, quarter, model scores, weight):
`tone_key.csv`.
