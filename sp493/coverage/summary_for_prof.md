# S&P 493 transcript coverage (ledger as of this commit)

**10,509 of 10,536 eligible company-quarters (99.7%) have a complete transcript; 27 are open.**

The panel is 493 firms × 22 calendar quarters (2021 Q1 to 2026 Q2), which is 10,846 slots. 310 slots are not eligible: 185 pre ipo, 103 not applicable, 22 not yet public.

## Complete transcripts by source

| Source | Transcripts | Share |
|---|---:|---:|
| Motley Fool | 3,661 | 34.8% |
| MarketBeat | 2,516 | 23.9% |
| ROIC | 2,841 | 27.0% |
| Other secondary | 253 | 2.4% |
| Official company text | 1,193 | 11.4% |
| Machine (official audio) | 45 | 0.4% |

Most MarketBeat, ROIC and stockanalysis text traces back to one provider, Quartr. Machine transcripts are reported separately and never counted as verbatim.

## By year

| Year | Eligible | Complete | Open | Motley Fool | MarketBeat | ROIC | Other secondary | Official company text | Machine (official audio) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 1,891 | 1,885 | 6 | 1,522 | 115 | 152 | 23 | 71 | 2 |
| 2022 | 1,897 | 1,891 | 6 | 800 | 415 | 482 | 41 | 142 | 11 |
| 2023 | 1,911 | 1,906 | 5 | 620 | 477 | 549 | 48 | 203 | 9 |
| 2024 | 1,930 | 1,929 | 1 | 710 | 456 | 520 | 40 | 194 | 9 |
| 2025 | 1,938 | 1,934 | 4 | 9 | 702 | 758 | 70 | 388 | 7 |
| 2026 | 969 | 964 | 5 | 0 | 351 | 380 | 31 | 195 | 7 |

**The source mix shifts over time.** Fool supplies most of 2021 and almost nothing after 2024, so any change in measured AI talk around 2025 has to be checked within source tiers.

![Source mix by quarter](figures/source_mix_by_quarter.png)

## The 27 open slots, grouped by reason

**No open transcript found anywhere searched: 18**

CRH (7), AES (3), WMB (3), AWK, CEG, ECHO, EXC, VST

**Partial transcript only (e.g. prepared remarks or Q&A missing): 7**

HSY (2), KHC (2), BSX, ERIE, MCHP

**Only candidate file quarantined (wrong company or rewritten text): 1**

CBOE

**Needs a human decision: 1**

DOC

Every open slot, with what was searched and the next step, is in `manual_obtainment_queue.csv` and `transcripts_missing_by_quarter.md`.
