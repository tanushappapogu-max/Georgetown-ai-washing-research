# S&P 493 AI talk on earnings calls: Nov 13 meeting

10,491 measured earnings calls from 487 firms (S&P 500 minus the Mag 7), calendar 2021 Q1 to 2026 Q2. "Core AI share" is the share of a call's sentences that contain a core AI term, averaged over calls. Before and after mean calls held before and from 2022-11-30.

## Five headline facts

1. **Core AI talk rose about tenfold.** 0.134% to 1.332% of sentences (9.94x; +1.198 points, 95% CI 1.019 to 1.386). [[Fig 1 - Core AI share by quarter]]
2. **It rose in non-tech firms too.** Non-tech 0.076% to 0.647% (8.53x); tech 0.471% to 5.278% (11.2x). [[Fig 1 - Core AI share by quarter]]
3. **Most non-tech firms now mention it.** Non-tech firms with at least one core AI sentence on the call: 15% to 22% before ChatGPT, 68.3% in 2026 Q2. Tech: 51.4% to 97.2%. [[Fig 2 - Firms with a core AI sentence]]
4. **The vocabulary moved from generative to agents.** Generative wording peaked at 21.2% of core AI sentences in 2023 Q3 and is 1.2% in 2026 Q2; agent wording passed it in 2025 Q1 and is 10.8%. [[Fig 3 - Generative vs agent vocabulary]]
5. **Every sector rose.** All 11 GICS sectors, from 5.7x (Health Care) to 18.0x (Real Estate); before and after intervals do not overlap in any sector. [[Fig 4 - Core share by sector]]

Caveat to raise alongside these: the transcript source changes over the period (Motley Fool is 65.3% of pre-ChatGPT calls and ends in 2025 Q1), and no sentence has been hand-coded yet. [[Fig 5 - Source mix by quarter]]

## Figures, in presentation order

- [[Fig 1 - Core AI share by quarter]]
- [[Fig 2 - Firms with a core AI sentence]]
- [[Fig 3 - Generative vs agent vocabulary]]
- [[Fig 4 - Core share by sector]]
- [[Fig 5 - Source mix by quarter]]
- [[Figure 2 - Filter hits by term strength]] (paper version of the "model problem" figure)

Board for the meeting: [[Meeting.canvas]]

## Sector and topic network

Each sector note links to the three topics its core AI sentences use most. In graph view, filter with `path:Sectors OR path:Topics` to see only that network.

Sectors: [[Communication Services]] · [[Consumer Discretionary]] · [[Consumer Staples]] · [[Energy]] · [[Financials]] · [[Health Care]] · [[Industrials]] · [[Information Technology]] · [[Materials]] · [[Real Estate]] · [[Utilities]]

## Where the numbers come from

`sp493/analysis_full/meeting_figures.py` reads `call_measures.csv` and `sp493/universe.csv` and writes every figure and its table to `assets/`. The topic counts behind Fig 3 and the sector notes are stored in that script. Topic counts cover 51,864 of the 51,980 core AI sentences: the transcripts of 18 calls recovered on 2026-11-10 (CMI 2021 Q4, VMRK 2023 Q1 to 2026 Q1, VST 2025 Q4, WST 2023 Q3, ZBRA 2025 Q2 and Q4) are not on the machine that counted them.

Built on the data as of the 2026-11-10 recovery (10,491 measured calls). `REPO_BRIEF_FOR_PAPER.md` describes the earlier 10,470-call version, so its numbers differ slightly from these.
