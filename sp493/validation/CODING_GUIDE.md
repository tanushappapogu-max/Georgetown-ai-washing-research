# Coding guide: is this sentence about AI?

Thank you so much for helping with this. We really appreciate your time.

This guide explains what we're hoping to learn and how to mark each sentence. Most sentences take
about 20 seconds, and there's no need to do them all in one sitting.

## Why we're asking

Our keyword filter flags sentences in earnings calls that seem to be about AI. Your judgment shows
us how often the filter gets it right, and how much AI talk it misses, before and after ChatGPT.
There are no trick questions. Many sentences will have nothing to do with AI, and that's on
purpose: most were picked at random.

## What's in the spreadsheet

Each row of the sample file (AI_validation_sample_900.csv) has:

- the company's ticker
- the sentence to look at (`text`)
- the sentence just before it (`previous_unit`) and just after it (`next_unit`), for context

We've left out the date and the reason each sentence was picked, so your read is a fresh one.

## What to fill in

Each of you gets your own set of columns: one person fills in the `coder1_` columns and the other
the `coder2_` columns. It helps our agreement check if you each work through the sheet on your own
first. We'd love to hear about the tricky ones afterward.

- **about_ai:** `1` if the sentence is about artificial intelligence, `0` if it isn't, and
  `unclear` if you really can't tell.
- **tone (optional):** for AI sentences only, `positive`, `neutral` or `negative`. Please feel free
  to skip this if you're short on time.
- **notes:** anything you'd like us to know, in a few words.

## Sentences that count as about AI

A sentence counts when it talks about AI technology, or about the company's products, spending,
plans, risks or results that involve it. For example:

- **AI technology by name:** AI, artificial intelligence, machine learning, deep learning, neural
  networks, generative AI, large language models, chatbots, AI agents ("agentic"), computer vision,
  natural language processing, or models that learn from data.
- **AI products and partners:** ChatGPT, Copilot, Gemini, Watson, Einstein, or AI features in the
  company's own products.
- **Infrastructure that's clearly for AI:** "data centers to support AI demand," "GPUs for
  training."
- **Older wording that clearly means AI:** "machine-learning-based fraud detection," "predictive
  analytics that learns from claims data."
- **An analyst's question** about any of these.

## Sentences that usually don't

- **"Model" in its everyday business sense:** business model, operating model, financial or
  pricing model, a car or product model.
- **Automation, robotics, software or analytics with no sign of AI:** "we automated our billing,"
  "our analytics team," "digital transformation."
- **Data centers, computing or chips** with nothing tying them to AI.
- **"Agent" meaning a person:** insurance, real-estate or transfer agents.
- **"Inference" or "tokens" in their everyday sense:** "the inference we draw," "loyalty tokens."
- **Standard legal safe-harbor language,** even when it mentions technology risks in general.

## A few tips for tricky sentences

- **It's the sentence that matters, not the company.** A bank talking about AI counts; a chip maker
  talking about pricing doesn't.
- **The neighboring sentences help with words like "it" or "this."** If `text` says "it's growing
  fast" right after a sentence about the company's AI assistant, that's a `1`. A sentence doesn't
  count just because its neighbor mentions AI, though.
- **A quick mention still counts.** "We're seeing demand across cloud, AI and 5G" is a `1`.
- **Go by meaning rather than keywords.** "The model year 2025 lineup" is a `0`.
- **Please go only by what's on the page,** rather than what you know about the company or what it
  did later.
- **`unclear` is there for the genuinely hard ones.** A short note on why is really helpful.

## Tone (optional, AI sentences only)

- **positive:** opportunity, benefit, growth or excitement. "AI is driving meaningful efficiency
  gains in our claims process."
- **negative:** risk, cost, concern, a limitation, or pulling back. "We're being careful about AI
  spending until returns are clearer."
- **neutral:** a factual description, or a question with no stance. "We launched an AI assistant
  for agents in the third quarter."

## Some examples

These are made up, just to show how we'd mark them.

1. "Generative AI is now embedded in our customer-service platform." **1, positive.** AI by name,
   described as a benefit.
2. "We continue to refine our operating model across regions." **0.** Here "model" means how the
   business is run.
3. "Can you talk about how you're using machine learning in underwriting?" **1, neutral.** An
   analyst asking about AI.
4. "Our agents wrote a record number of policies this quarter." **0.** These agents are people.
5. "Demand for data center capacity remains strong," right after a sentence about AI training
   workloads. **1, positive.** The context ties the capacity to AI.
6. The same sentence with no AI nearby. **0.** Nothing links it to AI.
7. "We automated invoice matching, saving 2,000 hours." **0.** Automation without any sign of AI.
8. "The new copilot drafts responses for our service reps." **1, neutral.** An AI product.
9. "Higher costs for AI tools weighed on margins this quarter." **1, negative.** AI as a cost.
10. "That model has served us well for twenty years," right after a sentence about pricing.
    **0.** A pricing model.

## When you're finished

Please save your copy with your initials in the file name (for example
`sample_labels_JS.csv`) and email it back to us. Leaving the other columns as they are helps us
match your answers up. Afterward, we'll go through any sentences where the two of you differ.

If anything is unclear along the way, we're always happy to help. Thank you again!
