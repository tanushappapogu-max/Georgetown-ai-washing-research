# Coding guide, part 2: how is AI talked about?

Thank you so much for helping with this second part. We really appreciate it.

In part 1 you told us whether each sentence was about AI. This time **every sentence already mentions AI**, and
we'd love your read on *how* the company talks about it: the tone, how specific it is, and whether it has actually
happened yet. Most sentences take about 30 seconds, and there's no need to do them all in one sitting.

## What's in your spreadsheet

You each get your own file (`ai_talk_sheet_A.csv` or `ai_talk_sheet_B.csv`, 280 rows, about 2 to 2.5 hours).
Each row has:

- an id (`item_id`)
- the sentence to look at (`text`)
- the sentence just before it (`previous_unit`) and just after it (`next_unit`), for context

We've left out the company, the date and the words that got each sentence picked, so your read is a fresh one.
Some sentences appear in both files, so please work on your own. We'd love to hear about the tricky ones
afterward.

## What to fill in

Four columns, plus notes. Please use the exact words below.

| Column | Choose one |
|---|---|
| `about_ai` | `1` = about AI (almost all will be) · `0` = not really about AI |
| `tone` | `positive` · `neutral` · `negative` |
| `specificity` | `quantified` · `concrete` · `vague` |
| `actuality` | `realized` · `planned` · `hypothetical` |
| `notes` | anything you'd like us to know, in a few words (optional) |

If you mark `about_ai` as `0`, please leave the other three blank. That happens when, for example, "agents" means
insurance agents or "model" means a business model.

## Tone: how does the speaker frame AI here?

- **positive:** AI as an opportunity, a benefit, a strength, growth or something they're excited or confident about.
- **negative:** AI as a risk, a cost, a threat, a disappointment, or something they're cautious about.
- **neutral:** a factual description, or a question, without taking a side.

If a sentence has both, go with the stronger one. If they really balance out, choose `neutral`.

## Specificity: how concrete is what they say about AI?

- **quantified:** gives a number about the AI itself. That can be money, a percentage, a count, time saved, users,
  customers, or a date tied to the AI work. *"Our AI tools cut claim handling time by 30%."*
- **concrete:** no number, but it says what the AI does, where, or for whom: a named product, a specific use, a
  process or a customer. *"We rolled out an AI assistant that drafts replies for our call-center staff."*
- **vague:** AI in general terms, without saying what it does or where. *"AI is a big opportunity across our
  business."* *"We're leaning into AI."*

A number counts only if it is about the AI. In *"Revenue grew 8%, and we're excited about AI,"* the 8% is about
revenue, so that one is `vague`.

## Actuality: has it happened?

- **realized:** already done, launched, in use, or producing results, including pilots that are running now.
  *"We deployed..."*, *"...is now live"*, *"...saved us..."*
- **planned:** a specific intention or commitment for the future. *"We will launch it next quarter,"* *"we plan to
  roll it out to all branches,"* *"we're building..."*
- **hypothetical:** a possibility, a hope, a belief or a general view, with no commitment. *"AI could transform
  the industry,"* *"we believe AI will matter,"* *"there may be opportunities."*

## Questions from analysts

Analysts often ask about AI. For a question:

- **Tone:** usually `neutral`, unless the question clearly has a stance ("Aren't you worried AI will hurt
  pricing?" is `negative`).
- **Specificity:** how specific the question is.
- **Actuality:** what the question is about. Asking about results of something already launched is `realized`, about
  a stated plan is `planned`, and a general "how do you think about AI?" is `hypothetical`.

## A few tips

- **It's the sentence that matters.** Use the neighbors to understand words like "it" or "this," but code what the
  `text` sentence itself says.
- **Go only by what's on the page,** rather than what you know about the company or what happened later.
- **Short is fine.** *"We're watching AI closely."* is `neutral`, `vague`, `hypothetical`: it states no stance,
  says nothing specific, and describes nothing that has happened.
- **Not sure?** Pick the closest choice and add a short note. Notes on hard ones help us a lot.

## Some examples

These are made up, just to show how we'd mark them.

| Sentence | tone | specificity | actuality |
|---|---|---|---|
| "Our AI underwriting model cut quote turnaround from three days to four hours." | positive | quantified | realized |
| "We launched an AI assistant in our app that helps customers plan trips." | positive | concrete | realized |
| "AI is a tremendous opportunity, and we're leaning in." | positive | vague | hypothetical |
| "Next quarter we'll roll out AI-based fraud alerts to all card customers." | positive | concrete | planned |
| "We plan to spend about $200 million on AI over the next two years." | neutral | quantified | planned |
| "Higher costs for AI tools weighed on margins this quarter." | negative | vague | realized |
| "We're being careful with AI until the returns are clearer." | negative | vague | hypothetical |
| "How are you thinking about machine learning for underwriting?" | neutral | concrete | hypothetical |
| "How much did the AI chatbot reduce call volumes last quarter?" | neutral | concrete | realized |
| "Our agents wrote a record number of policies this quarter." (agents = people) | `about_ai` = 0, leave the rest blank | | |

## When you're finished

Please save your file with your initials in the name (for example `ai_talk_sheet_A_JS.csv`) and email it back to
us. Leaving the other columns as they are helps us match your answers up. Afterward, we'll go through any sentences
where the two of you differ.

If anything is unclear along the way, we're always happy to help. Thank you again!
