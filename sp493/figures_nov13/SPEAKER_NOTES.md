# Nov 13 meeting: figures and what to say

Show them in this order. Everything is descriptive and pre-validation (the 900-unit hand-coded sample is not scored
yet). Rebuild everything with `python3 sp493/figures_nov13/make_figures.py`; exact plotted numbers are in `data/`.

| # | File | One-line takeaway |
|---|---|---|
| 0 | `00_at_a_glance.png` | 10,491 calls (99.6% coverage). Core-AI share ×11 in tech (0.47% → 5.28%), ×8.5 in non-tech (0.08% → 0.65%). It rose at 90% of non-tech firms individually. |
| 1 | `01_two_waves.png` | AI became a regular talking point in **two waves**: 62 firms in the ChatGPT wave (calls in 2023), then 134 in the 2025–26 wave. 166 firms are not there yet. |
| 2 | `02_ripple.png` | **Answers "rise, plateau or decline?"** The Mag 7 plateaued at ~16% in 2023. Tech today (7.6%) is where the Mag 7 were at ChatGPT's launch, and non-tech today (1.3%) is where tech was. Both gaps are about 3 years. |
| 3 | `03_sector_diffusion.png` | Financials (88%) and Communication Services (94%) have nearly caught up with tech (96%). Utilities (14%) and Materials (12%) have barely moved. |
| 4 | `04_sector_topic_map.png` | The remix of last time's favorite. Before ChatGPT, outside tech "AI" = machine learning. After, it's generative AI and agents. Real Estate's top topic is compute (data-center REITs). Utilities talk about DeepSeek. |
| 5 | `05_vocabulary_relay.png` | "Agents" overtook "generative AI" at S&P tech in 2024 Q4 and at the Mag 7 in 2025 Q1, then at non-tech in 2025 Q3. **The volume of AI talk takes years to spread; new vocabulary spreads in quarters.** |
| 6 | `06_who_talks_ai.png` | Outside tech, the loudest AI talkers sell data: FactSet, Verisk, Moody's, IQVIA. Online travel (Booking, Airbnb) and data-center REITs follow. JPMorgan is at 1.9%. |
| 7 | `07_same_rise_every_source.png` | The rise appears within Fool, Quartr-based and official transcripts separately, so it is not caused by switching sources. This sets up the validation-sample discussion (source is a stratum). |

## Twists Jason will likely like

- **Wave 2 is bigger than wave 1.** It lines up in time with the switch to agent vocabulary (Fig 5). That is timing, not proof of a cause.
- **The 3-year ripple.** If the pattern holds, non-tech is on a path that tech already walked. Say this as a question, not a forecast.
- **The agents shift was led by S&P 493 enterprise software, not the Mag 7.** The tech crossover (2024 Q4) was narrow, though: 8.5% vs 8.3%.
- **The 2025 Q1 dip** (calls in Apr–May 2025) shows up inside a single source, so it is real and not a data artifact. One guess is that tariff news crowded out AI talk. We have not tested that.

## Caveats to say out loud

1. The AI filter is still unvalidated, so these are keyword shares, not hand-checked ones. The 900-unit sample fixes this.
2. "Core" share drops weak-only hits. 79% of pre-ChatGPT "AI" sentences were weak matches, mostly the bare word "model".
3. Topic patterns were written for the Mag 7. Across the S&P they can misfire, so Fig 4 leaves out three topics:
   - Anthropic/Claude: it also matches people named Claude (15 pre-ChatGPT hits in Industrials).
   - Copilot: it matches the aviation sense.
   - AWS: it matches "Nova" and "Alexa".
   "Agents" can also match insurance or real-estate agents if the same sentence has a core-AI term.
4. Onsets in Fig 1 for the last two quarters rest on one or two calls.
5. The Mag 7 series comes from last meeting's corpus: 6 sentence-comparable firms, starting 2021 Q4.
