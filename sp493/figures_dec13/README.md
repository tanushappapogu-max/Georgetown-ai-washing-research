# Dec 13 figures: is the AI talk about results or about the future?

The v2 model (run 1 plus a future / present / past head), retrained Dec 13 on Prof. Schloetzer's 888 coded sentences and
our 175-sentence tone sample, scored on all 10,490 S&P 493 calls. Redraw with `python3 sp493/figures_dec13/make_figures.py`
(reads `sp493/model/results_v2/call_scores.csv` and `strict_tone.csv`; numbers behind each chart are in `data/`).

**How far to trust each part**
- About AI or not: F1 0.920 against his codes, same as run 1.
- Tone and actuality (realized / planned / hypothetical): moderate agreement with human codes (kappa about 0.32), so read
  levels loosely and changes more than levels. Details in `sp493/model/results_v2/eval_report.md`.
- Future / present / past: trained on word rules only. Its one human check: on his upbeat AI sentences it separates the
  ones his strict rule calls aims from the rest, AUC 0.73 (95% 0.61 to 0.83; 0.5 = chance). Exploratory until we code time.

**00 At a glance.** The four headline numbers on one page.

**01 Future talk.** Share of sentences about the future, AI talk vs the rest of the call. AI talk is about the future a bit
more often (19% vs 15% after ChatGPT), and that barely moved when ChatGPT came out (20% before).

**02 Future talk, tech vs non-tech.** The same for AI talk only, split by firm type. Non-tech AI talk is a little more
about the future; the two converge after 2023. Non-tech quarters before 2023 rest on few sentences.

**03 Upbeat about what?** Upbeat AI talk split into talk about things already done vs plans or possibilities. Upbeat talk
about things already done fell from 34% to 26% of AI talk right at ChatGPT; upbeat talk about plans stayed flat at
26 to 27%. So the upbeat part shifted toward promises. Corrected for the model's errors (`tone_time.md`), the share of
upbeat AI talk that is planned or hypothetical went from 28% to 39% (tech 23% to 40%; no interval on these yet).

**04 Strict tone (human codes only, no model).** Prof. Schloetzer's new strict_tone column: of the AI sentences he coded
positive, the share that is about an aim rather than a result. 58% before ChatGPT, 84% in the two years right after, 51%
from 2024 Q4 on. Same direction as Fig 3 from completely separate evidence, but few sentences per bar (n on each bar),
so the 95% ranges are wide.

**05 Hype and future talk.** Calls sorted into tenths by how much upbeat AI talk they have, against how much of the rest
of the call is about the future. Calls with more upbeat AI talk are not more future-focused elsewhere (correlation
-0.13; -0.08 within the same firm), so the upbeat AI talk is not just a generally forward-looking call. Those two
numbers are over the 3,826 calls with 3 or more AI sentences; over all 10,490 calls `tone_time.md` gives -0.11 and -0.06.

**06 Proof vs promises (corrected for model errors).** Upbeat AI talk as a share of AI talk, stacked: about things
already done fell from 50% to 41%, about plans rose from 20% to 26%, and the total barely moved (70% to 66%). All the
95% ranges overlap, so this is a direction, not yet a significant change. Fig 3's 34% to 26% are the model's raw shares;
these are corrected with our hand codes, which is why the levels differ.

**07 Promises by firm type (corrected).** Share of upbeat AI talk that is about plans: all firms 28% to 39%, tech 23% to
40%, non-tech 35% to 38%. No interval yet (one corrected share divided by another).

**08 Three measures agree.** Share of upbeat AI talk about plans or aims, before vs after ChatGPT: our hand codes 25% to
36%, the corrected model 28% to 39%, Prof. Schloetzer's strict codes 58% to 70%. All rise by 11 to 12 points. Levels
differ because the rules differ; the model is corrected with our hand codes, so those two rows share data, while his
codes are a separate sample. Every row's ranges overlap.
