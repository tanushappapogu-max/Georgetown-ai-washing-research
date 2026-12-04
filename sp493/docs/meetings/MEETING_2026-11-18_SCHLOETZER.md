# Meeting with Prof. Jason Schloetzer, 2026-11-18: what he said

*Reference for anyone (human or model) working in this repo. Source: an automatic call transcript
with Advik and Tanush. His words are lightly cleaned (filler, false starts and bare "okay / mm-hmm"
removed); nothing is added. The transcript sometimes puts Tanush's presenting under the professor's
name: the opening lines about sharing graphs, "the first wave ... 62 firms", "a second wave ... 134
more" and "AI talk hasn't really stopped" are Tanush's, and are left out below.*

## Decisions and directives (the short version)

| Topic | What he decided or asked for |
|---|---|
| Framing | Call it **AI diffusion**, not AI washing. Tie it to the literature on technology diffusion. |
| Scope now | **Focus on diffusion only.** Financial outcomes, volatility and investor sentiment are a later idea. |
| Risk factors | **Not needed.** The cross-checks (same pattern in every source; tech vs. utilities) already show the measure behaves sensibly. |
| Company table | **Wanted:** names of the firms in each bucket (first 62, middle wave, the 134, the 166 not yet talking), in an appendix, for transparency and to look for patterns (size etc.). |
| Write-up order | **Technical documentation first**, so someone could recreate it; interpretation (e.g. Nvidia examples) after. Naming firms in the text is fine. |
| Lead figure | The **firm-by-quarter heat map** (Fig 1) is "the money shot", but it needs explanatory text around it. |
| Headline number | Likes putting a number on diffusion: about **3 years** from Mag 7 to other tech, another ~3 to everyone else. |
| Human coding | He will **introduce an RA** for the 900-sentence sample and wants to **code some himself**. Meeting hoped for before Thanksgiving, after school hours. |
| Actuality | New to him and "pretty cool"; could add texture to the waves ("a home run" if it works). Extension, not current scope. |
| Endgame | Not aiming at a journal. He'll write the front end and diffusion-literature positioning on a stapled-together draft, post it publicly and contact "our media team". |
| Draft review | Offered to read the write-up whenever the team wants; the team chose to share after the training sample is coded and run. |

## What he said, in order

### On the two waves and where to look for financial effects

> "This is kind of what was in my mind. You see these studies that are trying to do really coarse
> analyses, like, are we seeing any increase in margins for the 493? Well, there's a lot of stuff
> that impacts margin, and so trying to tease out some really small thing, like a couple of
> implementations of an agent, is just not going to be possible."

> "But in certain pockets, you might want to start looking for financial impacts earlier, like
> maybe in wave 1, the 62, and you (not us, but you as an interested person) might want to look at
> whether there's any financial implications just for those 62, and then look later on for the
> other 134. And then for 166 of the 493, like a third, you're not seeing any regular discussion."

> "So why would we try to include those firms in any type of margin analysis? It's probably zero.
> You're putting 166 zeros into this analysis of 493 firms, and it could just be swamping any
> statistical effect. So this is really cool because it would be suggestive of: why don't you look
> at the first 62, then the next 134, and just exclude the 166."

Note: he framed this as what *someone* extending the work could do ("you, not us"), not a task for
this paper.

### On 487 vs. 493 firms

> "What's the 487 versus 493? What are the six that are missing?"

He accepted the answer that some firms entered the index during the period. **Correction to send
him:** the six are BRK.B, ED, EXPD and NVR (they hold no earnings calls) and FDXF and VYLR (no
measured calls in the window). See `sp493/appendix_buckets/appendix_adoption_buckets.md`.

### On the sector diffusion figures

On the Mag 7 → S&P tech → non-tech lag: "That's really interesting." "That's very cool."

On the share of firms with real AI discussion by sector, he checked the definition: "And this is
greater than or equal to three core AI sentences?" (Yes.)

> "This is kind of a litmus test of whether things make sense. Because if utilities and consumer
> staples were leading information technology, then we would know that there's something about the
> way this is being done that's wrong. So this is very comforting, that it pans out this way."

He couldn't find the legend for the dashed lines ("I'm looking for an explanation, but I don't
quite see it"). Answer: solid = tech firms in that sector, dashed = non-tech firms. He was
surprised there are tech-classified firms in sectors like utilities. **Action: label the line
styles on the figure itself.**

On generative-AI vs. agent vocabulary: "It's interesting that the pattern is the same across all
three subsamples."

### On keyword false positives and the 900-sentence sample

> "The issue is that in the stuff that you had sent previously, sometimes they might be talking
> about fraud model or call agent or, you know, 'We don't use an algorithm.'"

> "What's this 900-sentence coder sample? Is that the one you used, like, Claude or something to
> help code that holdout sample about whether it was a real AI discussion or not?"

Told it is for human coders: "Oh, okay. I got an RA that's going to help do that." Then: "So would
you like me to introduce you to the RA? ... I can set that up."

### On tone, specificity and actuality

> "I didn't know actuality was a characteristic. I knew about tone and specificity. So actuality is
> actually pretty cool. Because what you would hope is, particularly in the later discussions, like
> the extra 134, that they would be talking about things that are planned or have been done. Or,
> even if some of them were just now starting to talk about maybe doing something, that's also
> interesting because that helps give some more texture to the diffusion idea."

On using actuality to explain the gap between waves: "That sounds like a home run, but yeah."

### On financial outcomes, volatility and risk factors

After Advik suggested comparing follow-through with stock price and investor sentiment:

> "I was thinking also about how volatility might play in here, where maybe there could be
> disagreement about whether these things are actually going to be done or not, but maybe not. I
> just want to focus on the diffusion part right now. If we get to the point where we want to
> correlate it with financials, then that's a later idea. Let's just nail this diffusion thing."

Asked whether to cross-reference risk factors as in the Mag 7 study:

> "No, I don't think so. I put things in there sometimes just to make sure stuff is making sense.
> And it seemed like in here, some of the patterns, for instance across no matter which source the
> earnings transcript is coming from, the pattern looks similar. Or when we were looking at the
> discussion pre/post ChatGPT for tech firms versus utilities, there's some evidence that things
> are structured in a sensible way. So I don't think we need to do the risk factors thing."

### On the company table

> "The thing that I would really want to see, and hopefully it's just a quick output, is the company
> names that are in these different buckets. You have the Mag 7, but then who are the first 62? Who
> are the random companies that are kind of in that middle wave? And then who's in the rest of the
> second wave? And then what are the 166 that aren't talking about it?"

> "I think having a table that shows those names is valuable. Plus, we can study some of those names
> and think about what patterns we might see among them, large, small, stuff like that. Because we
> don't have anything in here about company characteristics other than sector."

Asked whether the write-up can name firms (e.g. Nvidia examples): "Yeah, you can do that. That's
totally fine. But a table at the end, in an appendix, or just a table of the names, I think helps
with transparency."

### On positioning and publication

> "I think a provocative way to leave the end of this is: characterize all of the diffusion aspect
> and then leave it as an open question about how this may or may not relate to the hunt for
> returns, evidence of some type of return among the 493. And then that might just help generate
> attention to what's going on."

> "I'm personally not interested in trying to write this up and convince a journal that it should be
> published. I'm more interested in getting it out there in the public domain and then having
> somebody pay attention to it and extend it."

> "Instead of AI washing, just call it AI diffusion. The diffusion thing makes sense. There's a
> tremendous amount of literature about the diffusion of technology throughout the economy."

> "When I look at some of these analysts' discussions of 'How come we're not seeing any evidence in
> the 493?', I'm sort of like, 'Come on, guys. We know that this diffusion happens in waves, like
> you're finding. We know that it takes time.' I think it's super cool that you're trying to put a
> number on it, like 3 years. It took 3 years for other tech firms to reach it, and then another 3
> years for everybody else to get to it. That kind of stuff is really cool to also try to pinpoint."

### On the write-up and the lead figure

> "Concentrate your write-up first on getting all of the technical aspects documented so it could
> be recreated by somebody if necessary. And then after that, if you wanted to do some
> interpretation, like Nvidia this or so-and-so that, then you can go for that too."

> "When we get a little closer to having a stapled-together draft, I'll write some stuff up front,
> trying to position it a little bit and maybe talk a little bit about the diffusion literature.
> And we'll get it posted out there, and I'll contact our media team about it."

> "I think maybe that initial graph might be the money shot, because it shows the waves pretty
> clearly. The heat map. It's a little complicated for people to interpret right at the beginning,
> but with some words around it, that's a really neat way to visualize the diffusion of AI in terms
> of language."

### Next steps he set

> "What you guys need from me next is getting connected with the RA who's going to work on the 900.
> I want to work on some of the 900 too, just so I can get some familiarity with the granularity of
> the data."

> "I'll email that person, and we can try to find a time to get together ... hopefully before
> Thanksgiving." (A time after school, like this meeting's, works.)

> "When you have time, could you please share this with me? I could take a peek at whatever write-up
> you have, whenever you're interested in sharing that." The team said it would share after the
> training sample is coded and run through the models.

> "I'll take a look at these a little bit more closely and might send you some thoughts in response."

## Things the team said that need checking before they go in the paper

These are not the professor's words, but he heard them, so correct them with him if they're wrong:

- **"98 percent complete accuracy" between third-party and official transcripts.** The committed
  comparison (`sp493/analysis_full/source_agreement_summary.csv`) shows median word recall of about
  0.92 to 0.95 by source pair, with few pairs at or above 0.98. AI-share differences between sources
  are small (around 0.05 to 0.4 points for most pairs). Report those numbers, not 98%.
- **The 487 vs. 493 explanation.** See the correction above.
- **"AI wash score".** Retired: he asked for "AI diffusion" framing.
- **A 20-million-parameter encoder producing tone, specificity and actuality scores.** Not until the
  human labels are coded and adjudicated (see "When the coded sheets come back" in `sp493/model/README.md`). The current robustness check
  is the smaller classifier in `sp493/classifier/`.
- **Non-tech firms will use AI less, so their tone will differ.** A prediction, not a finding.
