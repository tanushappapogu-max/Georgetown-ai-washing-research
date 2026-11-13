# S&P 493 figures: talking points for the Nov 13 Jason meeting

All nine figures come from `sp493/analysis_full/make_figures.py` (rerun: `.venv/bin/python sp493/analysis_full/make_figures.py`, about 15 seconds). Every number below is in `figure_numbers.json`.

**Two definitions to say out loud once:**
- **Clear AI term**: the filter's *core* terms ("AI", "artificial intelligence", "machine learning", "generative AI", "LLM", ...). Words like "model" or "agent" on their own don't count.
- **Real AI discussion**: a call with **at least 3** sentences that use a clear AI term.

Everything is descriptive and keyword-based, and the Mag 7 is excluded from the S&P 493. The coder sample is what will validate it.

**Suggested order:** 1 → 2 → 3 → 7 → 4 → 5 → 6 → 8 → 9.

---

## Fig 1: The AI wave, firm by firm (`fig01_ai_wave_firm_by_firm.png`)

This is the opening slide. Each of the 487 companies is one row and each of the 22 quarters is one column. Darker blue means more AI talk.

- **Left of the ChatGPT line the wall is almost empty; right of it, it lights up sector by sector.** Tech goes dark immediately, Financials and Communication Services follow, and Utilities and Materials barely change.
- **Only 52 companies ever reached 1% AI sentences in any quarter before ChatGPT. 324 have since.**
- **Sector averages, before → last four quarters:**
  - Information Technology: 0.47% → 7.6%
  - Financials: 0.17% → 2.6%
  - Utilities: 0.01% → 0.27%
- **If he asks why sort by first reaching 1%:** it turns the picture into a diffusion front, so you can see *when* each firm joined, not just how much it talks.

## Fig 2: Half of non-tech calls now have a real AI discussion (`fig02_real_ai_discussion.png`)

**This is the headline.**

- **Outside tech, a real AI discussion was on 4% of calls before ChatGPT, about 1 in 20. In 2026 it's on 48%, about 1 in 2.**
- Calls with at least one AI sentence went from 18% to 67%.
- **Tech is basically saturated:** 27% → 96% of calls have a real AI discussion.
- **The non-tech line has two steps,** not one smooth climb:
  - a jump right after ChatGPT (2023);
  - a plateau through 2024;
  - a second, bigger climb from 2025.
- **Why it matters:** this answers his question directly. Outside tech, AI talk rose, levelled off, then rose again.

## Fig 3: Every sector, quarter by quarter (`fig03_sector_heatmap.png`)

- **Every one of the 11 sectors went up.**
- **Financials and Communication Services are almost at tech's level now.** On the share of calls with a real AI discussion, before → last four quarters:
  - Financials: 12% → 82%
  - Communication Services: 6% → 81%
- **Utilities had zero real AI discussions before ChatGPT; now 15% of calls have one.** Materials went from 0.6% to 17%. Those are the laggards.
- **Talking point:** the order looks like a classic technology-adoption curve. Information-heavy sectors went first (tech, finance, media), physical-asset sectors last (utilities, materials, energy, staples).

## Fig 7: Nearly every company moved up (`fig07_every_firm_before_after.png`)

Each dot is one company: its AI share before ChatGPT (x) against after (y). Dots above the dashed line went up.

- **91% of companies talk more about AI after ChatGPT:** 99% of tech firms and 90% of everyone else.
- **210 companies didn't use a single clear AI term in any call before ChatGPT. 196 of them have since.**
- Among firms that did talk about AI before, the typical (median) firm now talks about it **7.3× as much**.
- **If he asks about the dots below the line:** 43 firms didn't go up. They were near zero before (median 0.05%) and still are. The biggest drop is 0.22 points (Norfolk Southern).

## Fig 4: Big Tech first, everyone else about two years later (`fig04_diffusion_lag.png`)

Each group's line is rescaled from its own pre-ChatGPT level (0%) to its 2025–26 level (100%). That turns it into a timing comparison, not a size comparison.

- **When each group passed halfway:**
  - the Mag 7 in 2023 Q1, its first calls after ChatGPT;
  - S&P 493 tech one quarter later (2023 Q2);
  - non-tech in 2025 Q2.
- **That's a lag of 9 quarters, about two years.** This is the diffusion story he asked for.
- **Caveat to say before he does:** non-tech is still rising, so its "100%" will move. The lag is about timing, not size. If non-tech keeps climbing, its halfway point shifts later, so two years is, if anything, a lower bound.

## Fig 5: What "AI" means keeps changing (`fig05_ai_vocabulary_waves.png`)

This is the S&P 493 version of the Mag 7 topic storyline. It shows the share of AI sentences that name each topic.

- **Machine learning was the AI word before ChatGPT.** Outside tech it was 18–28% of AI sentences each quarter of 2021; now it's under 2%.
- **Generative AI and LLMs peaked in 2023,** at 27% of tech's AI sentences and 22% of everyone else's. They've faded to about 7%.
- **Agents are the 2025 wave.** Their share went from under 1% in 2023 to 13% in tech and 10% elsewhere, and it started rising in late 2024 in both groups at once.
- **AI-washing angle:** the share of AI sentences that only say "AI", without naming any technology, rose from 56% (2023) to 73% outside tech. AI talk is getting more generic. That's exactly what the specificity part of the classifier is meant to measure. Say it as an observation, not a conclusion.

## Fig 6: AI lives in the script (`fig06_script_vs_qa.png`)

- **Over the last four quarters,** a clear AI term appears in:
  - outside tech, 1.88% of prepared-remark sentences vs 1.12% in the Q&A;
  - in tech, 12.6% vs 5.2%.
- **Prepared remarks are written in advance,** so this is what management *chooses* to say. That's the side of the call where AI washing would show up.
- **Be honest that the gap isn't new:** prepared remarks were already ahead before ChatGPT. And the Q&A is catching up in relative terms; in tech the ratio fell from about 3.6× to 2.4×. So analysts are asking about AI more too.
- **Caveat:** the Q&A includes executives' answers, not just analysts' questions. Splitting those would need speaker roles, which is a possible next step.

## Fig 8: Who outside tech talks about AI most (`fig08_top_nontech_ai_talkers.png`)

- The top three are **FactSet (10.1%), Verisk (9.9%) and IQVIA (8.9%)**, then C.H. Robinson, Booking, Airbnb and Moody's.
- **The pattern is the story:**
  - **data and information businesses:** FactSet, Verisk, Moody's, S&P Global, Equifax, FIS;
  - **online travel:** Booking, Airbnb, Expedia;
  - **health-care data:** IQVIA, Veeva;
  - **logistics:** C.H. Robinson.
  - These are firms whose product *is* data or matching, which is where today's AI applies most directly.
- **Almost all of them were near zero before ChatGPT.**
- **Be careful:** say "talks about AI the most", never "AI washes". The coded sample and the classifier are what can test washing. The media team will want names, so this figure is where that line matters most.

## Fig 9: The "model" problem (`fig09_model_problem.png`)

This is the methods-honesty slide. Use it when he asks why we report core terms.

- **Before ChatGPT, 86% of the sentences our filter flagged as AI outside tech had only a weak word.** Mostly "model", as in a bank's credit model. After ChatGPT that fell to 46%.
- **Counting weak words inflates the pre-ChatGPT baseline and makes the rise look smaller.** That's why the headline uses core terms.
- **It leads straight into the coding plan:** weak-only sentences are 30% of the 900-sentence sample, so his coders will tell us how many "model" hits are really about AI.

---

## Questions he's likely to ask

- **"Is this just the transcript sources changing?"** No. The brief's section 3 shows the same jump within each source (company, Motley Fool, ROIC/MarketBeat), and the agreement test gives the same AI share from official and third-party text of the same call (1.67% vs 1.68%).
- **"Are these keyword counts validated?"** Not yet. That's the 900-sentence sample. Core terms are conservative: we'd rather miss some AI talk than count bank credit models.
- **"Can you say anything causal?"** No, and we shouldn't. ChatGPT is a timing marker, not a treatment. All claims are descriptive.
- **"Why GICS Information Technology as 'tech'?"** It's the standard classification and it's reproducible. Some data-heavy firms in other sectors (FactSet, Veeva, FIS) behave like tech, which fig 8 shows. Excluding them would make the non-tech rise *smaller*, so mention it as a robustness check we can run.
