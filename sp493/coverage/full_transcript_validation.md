# S&P 493 transcript corpus: final validation

Built 2026-11-04 by `sp493/full_coverage/build_final_ledger.py` (after `reconcile_results.py` and `encoding_repair.py`).

## Verdict

Unclassified eligible slots: 0. Every eligible slot is classified: 10,509 have a canonical complete transcript and 27 carry a documented unresolved status with search evidence. **The corpus is not complete**: those 27 slots still need manual obtainment, transcription, the missing part, or review (see `transcripts_missing_by_quarter.md` and the queue at its end).

## Panel

| | Slots |
|---|---|
| Expected (493 firms x 22 quarters) | 10,846 |
| Eligible | 10,536 |
| Pre-IPO | 185 |
| Not yet public (VYLR, listed after the window) | 22 |
| Not applicable (no earnings call held) | 103 |

The agent logs marked 207 slots `pre_ipo`. Reconciled against listing evidence: 206 kept as ineligible (185 `pre_ipo` + 22 `not_yet_public` for VYLR) and 1 reclassified as eligible (GEHC 2022 Q4: first standalone call held 2023-01-30, after the 2023-01-04 listing). CEG 2021 Q4 was checked and stays `pre_ipo` (no standalone call found; reported under Exelon). Reorganised successor registrants whose predecessor was already listed (APA, APO, BG, FERG, XOM, VMRK) stay eligible for the whole window. 103 slots are `not_applicable`: BRK.B, NVR and EXPD (22 each) hold no earnings calls, and VMRK 2026 Q2 held none (merger quarter).

## Complete transcripts by quality tier

| Coverage status | Quality | Slots |
|---|---|---|
| existing_complete | secondary_verbatim | 3,658 |
| new_complete | official_machine_transcript | 45 |
| new_complete | official_verbatim | 1,193 |
| new_complete | secondary_verbatim | 5,613 |
| **all complete** | | **10,509** |

Official text: 1,193; secondary verbatim: 9,271; official captions: 0; official machine transcripts: 45 (faster-whisper small.en on openly served official recordings; reported separately, never called verbatim).

Machine-transcribed calls counted as complete:

- AEP 2021 Q4 (2021_Q4): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2021_Q4_official_machine_transcript.md
- AEP 2022 Q1 (2022_Q1): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2022_Q1_official_machine_transcript.md
- AEP 2022 Q2 (2022_Q2): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2022_Q2_official_machine_transcript.md
- AEP 2022 Q3 (2022_Q3): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2022_Q3_official_machine_transcript.md
- AEP 2022 Q4 (2022_Q4): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2022_Q4_official_machine_transcript.md
- AEP 2023 Q1 (2023_Q1): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2023_Q1_official_machine_transcript.md
- AEP 2023 Q2 (2023_Q2): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2023_Q2_official_machine_transcript.md
- AEP 2023 Q3 (2023_Q3): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2023_Q3_official_machine_transcript.md
- AEP 2023 Q4 (2023_Q4): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2023_Q4_official_machine_transcript.md
- AEP 2024 Q1 (2024_Q1): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2024_Q1_official_machine_transcript.md
- AEP 2024 Q2 (2024_Q2): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2024_Q2_official_machine_transcript.md
- AEP 2024 Q3 (2024_Q3): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2024_Q3_official_machine_transcript.md
- AEP 2024 Q4 (2024_Q4): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2024_Q4_official_machine_transcript.md
- AEP 2025 Q1 (2025_Q1): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2025_Q1_official_machine_transcript.md
- AEP 2025 Q2 (2025_Q2): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2025_Q2_official_machine_transcript.md
- AEP 2025 Q3 (2025_Q3): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2025_Q3_official_machine_transcript.md
- AEP 2025 Q4 (2025_Q4): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2025_Q4_official_machine_transcript.md
- AEP 2026 Q1 (2026_Q1): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2026_Q1_official_machine_transcript.md
- AEP 2026 Q2 (2026_Q2): sp493/full_coverage/raw/official_machine_transcript/aep/AEP_2026_Q2_official_machine_transcript.md
- CRH 2022 Q1 (2022_Q1): sp493/full_coverage/raw/official_machine_transcript/crh/CRH_2022_Q1_official_machine_transcript.md
- FOXA 2021 Q4 (FY22_Q2): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY22_Q2_official_machine_transcript.md
- FOXA 2022 Q1 (FY22_Q3): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY22_Q3_official_machine_transcript.md
- FOXA 2022 Q2 (FY22_Q4): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY22_Q4_official_machine_transcript.md
- FOXA 2022 Q3 (FY23_Q1): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY23_Q1_official_machine_transcript.md
- FOXA 2022 Q4 (FY23_Q2): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY23_Q2_official_machine_transcript.md
- FOXA 2023 Q1 (FY23_Q3): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY23_Q3_official_machine_transcript.md
- FOXA 2023 Q2 (FY23_Q4): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY23_Q4_official_machine_transcript.md
- FOXA 2023 Q3 (FY24_Q1): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY24_Q1_official_machine_transcript.md
- FOXA 2023 Q4 (FY24_Q2): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY24_Q2_official_machine_transcript.md
- FOXA 2024 Q1 (FY24_Q3): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY24_Q3_official_machine_transcript.md
- FOXA 2024 Q2 (FY24_Q4): sp493/full_coverage/raw/official_machine_transcript/foxa/FOXA_FY24_Q4_official_machine_transcript.md
- NSC 2022 Q3 (2022_Q3): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2022_Q3_official_machine_transcript.md
- NSC 2024 Q2 (2024_Q2): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2024_Q2_official_machine_transcript.md
- NSC 2024 Q3 (2024_Q3): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2024_Q3_official_machine_transcript.md
- NSC 2024 Q4 (2024_Q4): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2024_Q4_official_machine_transcript.md
- NSC 2025 Q1 (2025_Q1): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2025_Q1_official_machine_transcript.md
- NSC 2026 Q1 (2026_Q1): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2026_Q1_official_machine_transcript.md
- NSC 2026 Q2 (2026_Q2): sp493/full_coverage/raw/official_machine_transcript/nsc/NSC_2026_Q2_official_machine_transcript.md
- PSA 2023 Q2 (2023_Q2): sp493/full_coverage/raw/official_machine_transcript/psa/PSA_2023_Q2_official_machine_transcript.md
- PWR 2026 Q2 (2026_Q2): sp493/full_coverage/raw/official_machine_transcript/pwr/PWR_2026_Q2_official_machine_transcript.md
- ZBRA 2022 Q1 (2022_Q1): sp493/full_coverage/raw/official_machine_transcript/zbra/ZBRA_2022_Q1_official_machine_transcript.md
- ZBRA 2025 Q1 (2025_Q1): sp493/full_coverage/raw/official_machine_transcript/zbra/ZBRA_2025_Q1_official_machine_transcript.md
- ZBRA 2025 Q3 (2025_Q3): sp493/full_coverage/raw/official_machine_transcript/zbra/ZBRA_2025_Q3_official_machine_transcript.md
- ZBRA 2026 Q1 (2026_Q1): sp493/full_coverage/raw/official_machine_transcript/zbra/ZBRA_2026_Q1_official_machine_transcript.md
- ZBRA 2026 Q2 (2026_Q2): sp493/full_coverage/raw/official_machine_transcript/zbra/ZBRA_2026_Q2_official_machine_transcript.md

## Unresolved eligible slots by status

| Status | Slots |
|---|---|
| unavailable_online | 18 |
| needs_manual_obtainment | 0 |
| partial_only | 7 |
| audio_available | 0 |
| requires_review | 1 |
| quarantined | 1 |
| **all unresolved** | **27** |

Of the unresolved slots, 0 have only a Fool Tier B (LLM-layout) page and 6 have partial material on disk. Across all eligible slots, 1,802 Fool Tier B pages exist; none is counted as complete (where a slot also has a complete transcript, the Tier B page is listed as an alternate).

## Coverage by quarter

| Quarter | Eligible | Complete | % | Official | Secondary | Unresolved |
|---|---|---|---|---|---|---|
| 2021 Q1 | 472 | 470 | 99.6 | 17 | 453 | 2 |
| 2021 Q2 | 473 | 473 | 100.0 | 12 | 461 | 0 |
| 2021 Q3 | 473 | 472 | 99.8 | 13 | 459 | 1 |
| 2021 Q4 | 473 | 470 | 99.4 | 29 | 439 | 3 |
| 2022 Q1 | 474 | 473 | 99.8 | 34 | 435 | 1 |
| 2022 Q2 | 474 | 473 | 99.8 | 29 | 442 | 1 |
| 2022 Q3 | 474 | 472 | 99.6 | 38 | 431 | 2 |
| 2022 Q4 | 475 | 473 | 99.6 | 41 | 430 | 2 |
| 2023 Q1 | 476 | 475 | 99.8 | 59 | 414 | 1 |
| 2023 Q2 | 477 | 475 | 99.6 | 49 | 423 | 2 |
| 2023 Q3 | 479 | 477 | 99.6 | 48 | 427 | 2 |
| 2023 Q4 | 479 | 479 | 100.0 | 47 | 430 | 0 |
| 2024 Q1 | 481 | 481 | 100.0 | 51 | 428 | 0 |
| 2024 Q2 | 483 | 483 | 100.0 | 51 | 429 | 0 |
| 2024 Q3 | 483 | 483 | 100.0 | 45 | 436 | 0 |
| 2024 Q4 | 483 | 482 | 99.8 | 47 | 433 | 1 |
| 2025 Q1 | 484 | 484 | 100.0 | 97 | 384 | 0 |
| 2025 Q2 | 483 | 483 | 100.0 | 97 | 385 | 0 |
| 2025 Q3 | 486 | 485 | 99.8 | 100 | 383 | 1 |
| 2025 Q4 | 485 | 482 | 99.4 | 94 | 387 | 3 |
| 2026 Q1 | 485 | 482 | 99.4 | 99 | 380 | 3 |
| 2026 Q2 | 484 | 482 | 99.6 | 96 | 382 | 2 |

## Companies with zero complete transcripts (0)

None.

Firms with no eligible slot at all: BRK.B, ED, EXPD, FDXF, NVR, VYLR.

## Companies with incomplete coverage (15)

| Ticker | Company | Eligible | Complete | Unresolved |
|---|---|---|---|---|
| CRH | CRH plc | 22 | 15 | 7 |
| AES | AES Corporation | 22 | 19 | 3 |
| WMB | Williams Companies | 22 | 19 | 3 |
| HSY | Hershey Company (The) | 22 | 20 | 2 |
| KHC | Kraft Heinz | 22 | 20 | 2 |
| AWK | American Water Works | 22 | 21 | 1 |
| BSX | Boston Scientific | 22 | 21 | 1 |
| CBOE | Cboe Global Markets | 22 | 21 | 1 |
| CEG | Constellation Energy | 18 | 17 | 1 |
| DOC | Healthpeak Properties | 22 | 21 | 1 |
| ECHO | EchoStar | 22 | 21 | 1 |
| ERIE | Erie Indemnity | 22 | 21 | 1 |
| EXC | Exelon | 22 | 21 | 1 |
| MCHP | Microchip Technology | 22 | 21 | 1 |
| VST | Vistra Corp . | 22 | 21 | 1 |

## Coverage by company (all 493)

| Ticker | Eligible | Complete | Official | Secondary | Unresolved | Pre-IPO / not yet public | No call |
|---|---|---|---|---|---|---|---|
| A | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ABBV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ABNB | 22 | 22 | 9 | 13 | 0 | 0 | 0 |
| ABT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ACGL | 22 | 22 | 1 | 21 | 0 | 0 | 0 |
| ACN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ADBE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ADI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ADM | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| ADP | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| ADSK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AEE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| AEP | 22 | 22 | 0 | 3 | 0 | 0 | 0 |
| AES | 22 | 19 | 0 | 19 | 3 | 0 | 0 |
| AFL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AIG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AIZ | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| AJG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AKAM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALGN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ALLE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMAT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMCR | 22 | 22 | 17 | 5 | 0 | 0 | 0 |
| AMD | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| AME | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMGN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AMT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ANET | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AON | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| AOS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APO | 22 | 22 | 8 | 14 | 0 | 0 | 0 |
| APP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| APTV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ARE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ARES | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ATO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AVGO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AVY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AWK | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| AXON | 22 | 22 | 9 | 13 | 0 | 0 | 0 |
| AXP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| AZO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BA | 22 | 22 | 10 | 12 | 0 | 0 | 0 |
| BAC | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| BALL | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| BAX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BBY | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| BDX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BEN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BF.B | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BIIB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BKNG | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| BKR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BLK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BMY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BNY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BRK.B | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| BRO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| BSX | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| BX | 22 | 22 | 8 | 14 | 0 | 0 | 0 |
| BXP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| C | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| CAH | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| CARR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CASY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CAT | 22 | 22 | 20 | 2 | 0 | 0 | 0 |
| CB | 22 | 22 | 17 | 5 | 0 | 0 | 0 |
| CBOE | 22 | 21 | 1 | 20 | 1 | 0 | 0 |
| CBRE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| CCI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CCL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CDNS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CDW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CEG | 18 | 17 | 0 | 17 | 1 | 4 | 0 |
| CF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CFG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CHD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CHRW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CHTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CI | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| CIEN | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| CINF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CLX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CMCSA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CME | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CMG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CMI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CMS | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| CNC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CNP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| COF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| COHR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| COIN | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| COO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| COP | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| COR | 22 | 22 | 1 | 21 | 0 | 0 | 0 |
| COST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CPAY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CPRT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CPT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CRH | 22 | 15 | 0 | 14 | 7 | 0 | 0 |
| CRL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CRM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CRWD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CSCO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CSGP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CSX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CTAS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CTSH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CVNA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| CVS | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| CVX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| D | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DAL | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| DASH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DDOG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DE | 22 | 22 | 18 | 4 | 0 | 0 | 0 |
| DECK | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| DELL | 22 | 22 | 22 | 0 | 0 | 0 | 0 |
| DG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DGX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DHI | 22 | 22 | 3 | 19 | 0 | 0 | 0 |
| DHR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DIS | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| DLR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DLTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DOC | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| DOV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DOW | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| DPZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DRI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DTE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| DUK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DVA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| DVN | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| DXCM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EBAY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ECHO | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| ECL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ED | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| EFX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EIX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EL | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| ELV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EME | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EMR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EOG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EQIX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EQT | 22 | 22 | 10 | 12 | 0 | 0 | 0 |
| ERIE | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| ES | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ESS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ETN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ETR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EVRG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EXC | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| EXE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| EXPD | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| EXPE | 22 | 22 | 8 | 14 | 0 | 0 | 0 |
| EXR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| F | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| FANG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FAST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FCX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FDS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FDX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FDXF | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| FE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FERG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FFIV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FICO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FIS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FISV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FITB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FIX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FLEX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FOXA | 22 | 22 | 8 | 3 | 0 | 0 | 0 |
| FRT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FSLR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FTNT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| FTV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GDDY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GE | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| GEHC | 15 | 15 | 0 | 15 | 0 | 7 | 0 |
| GEN | 22 | 22 | 21 | 1 | 0 | 0 | 0 |
| GEV | 10 | 10 | 10 | 0 | 0 | 12 | 0 |
| GILD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GIS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GL | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| GLW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GNRC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GPC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GPN | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| GRMN | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| GS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| GWW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HAL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HAS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HBAN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HCA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HIG | 22 | 22 | 15 | 7 | 0 | 0 | 0 |
| HII | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HLT | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| HON | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HONA | 1 | 1 | 0 | 1 | 0 | 21 | 0 |
| HOOD | 21 | 21 | 0 | 21 | 0 | 1 | 0 |
| HPE | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| HPQ | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| HRL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HSIC | 22 | 22 | 10 | 12 | 0 | 0 | 0 |
| HST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HSY | 22 | 20 | 0 | 20 | 2 | 0 | 0 |
| HUBB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HUM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| HWM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IBKR | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| IBM | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| ICE | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| IDXX | 22 | 22 | 11 | 11 | 0 | 0 | 0 |
| IEX | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| IFF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ILMN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INCY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INTC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INTU | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| INVH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IQV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IRM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ISRG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ITW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| IVZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| J | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| JBHT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| JBL | 22 | 22 | 15 | 7 | 0 | 0 | 0 |
| JCI | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| JKHY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| JNJ | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| JPM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KDP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KEY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KEYS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KHC | 22 | 20 | 15 | 5 | 2 | 0 | 0 |
| KIM | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| KKR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KLAC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KMB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KMI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| KO | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| KR | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| KVUE | 10 | 10 | 4 | 6 | 0 | 9 | 3 |
| L | 22 | 22 | 15 | 7 | 0 | 0 | 0 |
| LDOS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LEN | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| LH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LHX | 22 | 22 | 17 | 5 | 0 | 0 | 0 |
| LII | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LIN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LITE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LLY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LMT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LNT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LOW | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| LRCX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LULU | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LUV | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| LVS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LYB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| LYV | 22 | 22 | 13 | 9 | 0 | 0 | 0 |
| MA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MAA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MAR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MAS | 22 | 22 | 14 | 8 | 0 | 0 | 0 |
| MCD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MCHP | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| MCK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MCO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MDLZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MDT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MET | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MGM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MKC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MLM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MMM | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| MNST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MOS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MPC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MPWR | 22 | 22 | 11 | 11 | 0 | 0 | 0 |
| MRK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MRNA | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| MRSH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MRVL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MSCI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MSI | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| MTB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MTD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| MU | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NCLH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NDAQ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NDSN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NEE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NEM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NFLX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NKE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NOC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NOW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NRG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NSC | 21 | 21 | 7 | 7 | 0 | 0 | 1 |
| NTAP | 22 | 22 | 20 | 2 | 0 | 0 | 0 |
| NTRS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NUE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NVR | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| NWSA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| NXPI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| O | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ODFL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| OKE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| OMC | 22 | 22 | 15 | 7 | 0 | 0 | 0 |
| ON | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ORCL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ORLY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| OTIS | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| OXY | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| P | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PANW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PAYX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PCAR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PCG | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| PEG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PEP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PFE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PFG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PGR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PHM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PKG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PLD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PLTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PNC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PNR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PNW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PODD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PPG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PPL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PRU | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| PSA | 22 | 22 | 3 | 18 | 0 | 0 | 0 |
| PSX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PTC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| PWR | 22 | 22 | 0 | 21 | 0 | 0 | 0 |
| PYPL | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| Q | 4 | 4 | 0 | 4 | 0 | 18 | 0 |
| QCOM | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| RCL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RDDT | 10 | 10 | 5 | 5 | 0 | 12 | 0 |
| REG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| REGN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RF | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| RJF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RMD | 22 | 22 | 16 | 6 | 0 | 0 | 0 |
| ROK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ROL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ROP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ROST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RSG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RTX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| RVTY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SBAC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SBUX | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| SCHW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SHW | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| SJM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SKYD | 4 | 4 | 0 | 4 | 0 | 18 | 0 |
| SLB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SMCI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SNA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SNDK | 6 | 6 | 0 | 6 | 0 | 16 | 0 |
| SNPS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SOLV | 9 | 9 | 9 | 0 | 0 | 12 | 1 |
| SPG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SPGI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SRE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STE | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STLD | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| STX | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| STZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SW | 9 | 9 | 0 | 9 | 0 | 13 | 0 |
| SWK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SWKS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SYF | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SYK | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| SYY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| T | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TDG | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TDY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TECH | 21 | 21 | 0 | 21 | 0 | 0 | 1 |
| TEL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TER | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TFC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TGT | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| TJX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TKO | 12 | 12 | 0 | 12 | 0 | 10 | 0 |
| TMO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TMUS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TPL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TPR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TRGP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TRMB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TROW | 14 | 14 | 0 | 14 | 0 | 0 | 8 |
| TRV | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| TSCO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TSN | 22 | 22 | 1 | 21 | 0 | 0 | 0 |
| TT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TTWO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TWLO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TXN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TXT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| TYL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UAL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UBER | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| UDR | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| UHS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ULTA | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UNH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UNP | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| UPS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| URI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| USB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| V | 22 | 22 | 7 | 15 | 0 | 0 | 0 |
| VEEV | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VICI | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VLO | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VLTO | 12 | 12 | 0 | 12 | 0 | 10 | 0 |
| VMC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VMRK | 21 | 21 | 0 | 21 | 0 | 0 | 1 |
| VRSK | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| VRSN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VRT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VRTX | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VST | 22 | 21 | 0 | 21 | 1 | 0 | 0 |
| VTR | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VTRS | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| VYLR | 0 | 0 | 0 | 0 | 0 | 22 | 0 |
| VZ | 22 | 22 | 17 | 5 | 0 | 0 | 0 |
| WAB | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WAT | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WDAY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WDC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WEC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WELL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WFC | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WM | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| WMB | 22 | 19 | 15 | 4 | 3 | 0 | 0 |
| WMT | 22 | 22 | 6 | 16 | 0 | 0 | 0 |
| WRB | 22 | 22 | 19 | 3 | 0 | 0 | 0 |
| WSM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WST | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WTW | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WY | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| WYNN | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| XEL | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| XOM | 22 | 22 | 5 | 17 | 0 | 0 | 0 |
| XYL | 22 | 22 | 2 | 20 | 0 | 0 | 0 |
| XYZ | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| YUM | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ZBH | 22 | 22 | 0 | 22 | 0 | 0 | 0 |
| ZBRA | 22 | 22 | 0 | 17 | 0 | 0 | 0 |
| ZTS | 22 | 22 | 6 | 16 | 0 | 0 | 0 |

## Quarantined files (67)

All in `sp493/full_coverage/quarantine/` (kept locally, not committed); none is counted as complete. Manifest with hashes: `sp493/coverage/quarantine_manifest.csv`.

| Quarantined file | Slot | Problem | Replaced by (different hash) |
|---|---|---|---|
| BDX_FY25_Q1_secondary_verbatim.md | 2024 Q4 | text is another company (cross-agent temp-file collision): Boston Scientific call | sp493/full_coverage/raw/secondary_verbatim/bdx/BDX_FY25_Q1_secondary_verbatim.md |
| CBOE_Q2-2023_secondary_verbatim.md | 2023 Q2 | LLM-processed text: ROIC text contains a language model's transcription instructions ('Rules: - Identify speakers: begin each speaking turn ...') inside the first speaker turn: publisher LLM output, not verbatim | not replaced |
| CMI_2021_Q4_secondary_verbatim.md | 2021 Q4 | text is another company: ROIC page carries the Meritor Inc. Q1 FY2022 call, not Cummins | sp493/full_coverage/raw/secondary_verbatim/cmi/CMI_2021_Q4_secondary_verbatim.md |
| CMS_2021_Q4_official_text.md | 2021 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2021_Q4_official_text.md |
| CMS_2022_Q1_official_text.md | 2022 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2022_Q1_official_text.md |
| CMS_2022_Q2_official_text.md | 2022 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2022_Q2_official_text.md |
| CMS_2022_Q3_official_text.md | 2022 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2022_Q3_official_text.md |
| CMS_2023_Q1_official_text.md | 2023 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q1_official_text.md |
| CMS_2023_Q2_official_text.md | 2023 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q2_official_text.md |
| CMS_2023_Q3_official_text.md | 2023 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q3_official_text.md |
| CMS_2023_Q4_official_text.md | 2023 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2023_Q4_official_text.md |
| CMS_2024_Q1_official_text.md | 2024 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q1_official_text.md |
| CMS_2024_Q2_official_text.md | 2024 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q2_official_text.md |
| CMS_2024_Q3_official_text.md | 2024 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q3_official_text.md |
| CMS_2024_Q4_official_text.md | 2024 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2024_Q4_official_text.md |
| CMS_2025_Q1_official_text.md | 2025 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q1_official_text.md |
| CMS_2025_Q2_official_text.md | 2025 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q2_official_text.md |
| CMS_2025_Q3_official_text.md | 2025 Q3 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q3_official_text.md |
| CMS_2025_Q4_official_text.md | 2025 Q4 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2025_Q4_official_text.md |
| CMS_2026_Q1_official_text.md | 2026 Q1 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2026_Q1_official_text.md |
| CMS_2026_Q2_official_text.md | 2026 Q2 | text is another company (cross-agent temp-file collision): Ameren/Best Buy call | sp493/full_coverage/raw/official_text/cms/CMS_2026_Q2_official_text.md |
| MS_2021_Q1_secondary_verbatim_roic.md | 2021 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2021_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2021_Q2_secondary_verbatim_roic.md | 2021 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2021_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2021_Q3_secondary_verbatim_roic.md | 2021 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2021_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2021_Q4_secondary_verbatim_roic.md | 2021 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2021_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2022_Q1_secondary_verbatim_roic.md | 2022 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2022_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2022_Q2_secondary_verbatim_roic.md | 2022 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2022_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2022_Q3_secondary_verbatim_roic.md | 2022 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2022_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2022_Q4_secondary_verbatim_roic.md | 2022 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2022_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2023_Q1_secondary_verbatim_roic.md | 2023 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2023_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2023_Q2_secondary_verbatim_roic.md | 2023 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2023_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2023_Q3_secondary_verbatim_roic.md | 2023 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2023_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2023_Q4_secondary_verbatim_roic.md | 2023 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2023_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2024_Q1_secondary_verbatim_roic.md | 2024 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2024_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2024_Q2_secondary_verbatim_marketbeat.md | 2024 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2024_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2024_Q3_secondary_verbatim_roic.md | 2024 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2024_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2024_Q4_secondary_verbatim_roic.md | 2024 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2024_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2025_Q1_secondary_verbatim_roic.md | 2025 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2025_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2025_Q2_secondary_verbatim_marketbeat.md | 2025 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2025_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2025_Q3_secondary_verbatim_roic.md | 2025 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2025_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2025_Q4_secondary_verbatim_roic.md | 2025 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2025_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2026_Q1_secondary_verbatim_roic.md | 2026 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2026_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| MS_2026_Q2_secondary_verbatim_roic.md | 2026 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/ms/MS_2026_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| VST_2025_Q4_secondary_verbatim.md | 2025 Q4 | LLM-processed text: ROIC text contains a language model's reasoning and instructions ('{thought Let's double-check all details ...') inside the operator turn: publisher LLM output, not verbatim | sp493/full_coverage/raw/secondary_verbatim/vst/VST_2025_Q4_secondary_verbatim.md |
| WST_2023_Q3_secondary_verbatim.md | 2023 Q3 | text is another company: ROIC page carries the Westrock Coffee Q3 2023 call, not West Pharmaceutical Services | sp493/full_coverage/raw/secondary_verbatim/wst/WST_2023_Q3_secondary_verbatim.md |
| WTW_2021_Q1_secondary_verbatim_roic.md | 2021 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2021_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2021_Q2_secondary_verbatim_roic.md | 2021 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2021_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2021_Q3_secondary_verbatim_roic.md | 2021 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2021_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2021_Q4_secondary_verbatim_roic.md | 2021 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2021_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2022_Q1_secondary_verbatim_roic.md | 2022 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2022_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2022_Q2_secondary_verbatim_roic.md | 2022 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2022_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2022_Q3_secondary_verbatim_roic.md | 2022 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2022_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2022_Q4_secondary_verbatim_roic.md | 2022 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2022_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2023_Q1_secondary_verbatim_roic.md | 2023 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2023_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2023_Q2_secondary_verbatim_roic.md | 2023 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2023_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2023_Q3_secondary_verbatim_roic.md | 2023 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2023_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2023_Q4_secondary_verbatim_roic.md | 2023 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2023_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2024_Q1_secondary_verbatim_roic.md | 2024 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2024_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2024_Q2_secondary_verbatim_roic.md | 2024 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2024_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2024_Q3_secondary_verbatim_roic.md | 2024 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2024_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2024_Q4_secondary_verbatim_roic.md | 2024 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2024_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2025_Q1_secondary_verbatim_roic.md | 2025 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2025_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2025_Q2_secondary_verbatim_roic.md | 2025 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2025_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2025_Q3_secondary_verbatim_roic.md | 2025 Q3 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2025_Q3_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2025_Q4_secondary_verbatim_roic.md | 2025 Q4 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2025_Q4_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2026_Q1_secondary_verbatim_roic.md | 2026 Q1 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2026_Q1_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |
| WTW_2026_Q2_secondary_verbatim_roic.md | 2026 Q2 | exact duplicate of sp493/full_coverage/raw/secondary_verbatim/wtw/WTW_2026_Q2_secondary_verbatim.md (same body; written by a repeated sweep run) | not replaced |

The 18 CMS files were re-fetched (batch 3 commit 6843c595): the raw files now hold CMS Energy text and differ in hash from the quarantined copies. BDX FY25 Q1 was re-fetched from its MarketBeat URL by `recover_phase1.py` (new file, different hash).

## Integrity exceptions and dispositions (139 rows in `sp493/full_coverage/integrity_dispositions.csv`)

The baseline `integrity_check.py` run flagged 35 files. Each was opened and checked by hand:

| File | Flag | Disposition | Ledger effect |
|---|---|---|---|
| COR_FY23_Q3_official_text.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY21_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY22_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COR_FY23_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| CCL_FY26_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COST_FY21_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COST_FY21_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2022_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2022_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2023_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2023_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2024_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2025_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2025_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2025_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2026_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MDLZ_2026_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SKYD_Q32025_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SKYD_Q42025_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY22_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY22_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY22_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY24_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY26_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SMCI_FY26_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SNA_2025_Q1_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | partial source; slot partial_only (as logged) |
| AMGN_2025_Q1_secondary_verbatim.md | no body | invalid_empty | rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md |
| AMGN_2025_Q3_secondary_verbatim.md | no body | invalid_empty | rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md |
| AMGN_2026_Q1_secondary_verbatim.md | short 309 words | invalid_truncated | rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md |
| CPRT_FY26_Q4_secondary_verbatim.md | manual: stray non-transcript line | contaminated | rejected (kept on disk); replaced by the MarketBeat/Quartr transcript (recover_phase1.py) |
| MCHP_FY23_Q2_secondary_verbatim.md | header: source begins mid-CFO remarks | truncated_start | partial material; slot partial_only (recover_phase1.py) |
| TEL_FY23_Q2_official_text.md | orphan file (no log names it) | partial_official_script | kept as an alternate; the complete MarketBeat file is canonical |
| AMCR_FY25_Q4_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | canonical (results log corrected) |
| AMCR_FY26_Q2_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | canonical (results log corrected) |
| AMCR_FY25_Q2_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| AMCR_FY25_Q3_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| AMCR_FY26_Q1_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| AMCR_FY26_Q3_secondary_verbatim.md | orphan file (no log names it) | valid_unlogged_file | alternate only (official transcript is canonical) |
| COHR_FY22_Q2_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COHR_FY22_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| COHR_FY22_Q4_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| MPWR_2024_Q3_secondary_verbatim.md | company name absent from first 6,000 characters | false_positive_name_check | valid transcript; no change |
| SNA_2025_Q1_secondary_verbatim_roic.md | no call opening in first 1,500 characters | truncated_start | partial material; slot partial_only (fix_screen_defects.py) |
| AMGN_2025_Q4_secondary_verbatim.md | no call opening in first 1,500 characters | truncated_start | partial material; slot partial_only (fix_screen_defects.py) |
| AMGN_2026_Q2_secondary_verbatim.md | manual: opening screen review | truncated_start | partial material; slot partial_only (fix_screen_defects.py) |
| IRM_2025_Q1_secondary_verbatim.md | no call opening in first 1,500 characters | truncated_start | partial material; slot partial_only (fix_screen_defects.py) |
| BSX_2025_Q4_secondary_verbatim.md | no call opening in first 1,500 characters | truncated_start | partial material; slot partial_only (as logged) |
| LDOS_2025_Q2_secondary_verbatim.md | no call opening in first 1,500 characters | false_positive_opening_check | valid transcript; no change |
| PEG_2022_Q2_secondary_verbatim.md | encoding markers remain after repair | accepted_with_encoding_note | canonical; encoding_status stays requires_review in the ledger as a visible note |
| RVTY_2024_Q3_secondary_verbatim.md | encoding markers remain after repair | accepted_with_encoding_note | canonical; encoding_status stays requires_review in the ledger as a visible note |

Summary: 32 of 35 flags are false positives of the name check (COR x7, CCL, COST x2, MDLZ x13, SKYD x2, SMCI x6, SNA). SNA 2025 Q1 is the right company but its source begins at the Q&A and was already logged `partial_only`. The other 3 (AMGN 2025 Q1, 2025 Q3, 2026 Q1) are invalid: empty or truncated bodies logged as complete; the logs were corrected, and the slots were then re-fetched (see Recovery changes). Aliases for COR, SMCI and SKYD were added to the checker. The VRSN orphan rows (16) and the 19 quarantine rows are in the CSV, not repeated here.

## Results-log corrections

Made by `reconcile_results.py`; each corrected row keeps its earlier values under `reconciliation`:

- VRSN: `results/VRSN.json` written from the 16 raw file headers (its log was never saved); 16 slots `new_complete`.
- BDX 2024 Q4 / FY25 Q1: `new_complete` -> `requires_review`; the file is quarantined (Boston Scientific text). Ledger: `quarantined`.
- AMGN 2025 Q1, 2025 Q3, 2026 Q1: `new_complete` -> `requires_review` (empty / 309-word bodies).
- CPRT 2026 Q2 / FY26 Q4: `new_complete` -> `requires_review` (agent tool-call line inside the body).
- MCHP 2022 Q3 / FY23 Q2: `new_complete` -> `requires_review` (source begins mid-sentence in the CFO's remarks).
- AMCR 2025 Q2 and 2025 Q4: `unavailable_online` -> `new_complete` (complete MarketBeat files found on disk).

## Recovery changes (after the reconciliation)

Every source checked and every status change since the reconciliation is a row in `sp493/coverage/recovery_log.csv`; each changed results row keeps its previous values in a `history` list.

| Phase | Sources checked / actions logged | Status changes |
|---|---|---|
| recovery-1 | 13 | 9 |
| recovery-2 | 170 | 45 |
| recovery-3 | 2842 | 1664 |
| recovery-3-fix | 46 | 46 |
| recovery-4-decisions | 34 | 27 |
| recovery-4-screen | 11 | 6 |
| recovery-5 | 130 | 19 |
| recovery-audit | 3010 | 54 |

| Slot | Phase | Was | Now | Reason |
|---|---|---|---|---|
| ACGL 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7261 words, opening and Q&A present, call date 2022-02-10 maps to 2021 Q4); previous status unavailable_online |
| ACGL 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9409 words, opening and Q&A present, call date 2022-04-28 maps to 2022 Q1); previous status unavailable_online |
| ACGL 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6357 words, opening and Q&A present, call date 2022-07-28 maps to 2022 Q2); previous status unavailable_online |
| ACGL 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9246 words, opening and Q&A present, call date 2022-10-27 maps to 2022 Q3); previous status unavailable_online |
| ACGL 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8512 words, opening and Q&A present, call date 2023-02-14 maps to 2022 Q4); previous status unavailable_online |
| ACGL 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8981 words, opening and Q&A present, call date 2023-04-27 maps to 2023 Q1); previous status unavailable_online |
| ACGL 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9090 words, opening and Q&A present, call date 2023-07-27 maps to 2023 Q2); previous status unavailable_online |
| ACGL 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8718 words, opening and Q&A present, call date 2023-10-31 maps to 2023 Q3); previous status unavailable_online |
| ACGL 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7840 words, opening and Q&A present, call date 2024-04-30 maps to 2024 Q1); previous status unavailable_online |
| ACGL 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8390 words, opening and Q&A present, call date 2024-07-31 maps to 2024 Q2); previous status unavailable_online |
| ACGL 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9174 words, opening and Q&A present, call date 2024-10-31 maps to 2024 Q3); previous status unavailable_online |
| ACGL 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10400 words, opening and Q&A present, call date 2025-02-11 maps to 2024 Q4); previous status unavailable_online |
| ACGL 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8809 words, opening and Q&A present, call date 2025-04-30 maps to 2025 Q1); previous status unavailable_online |
| ACGL 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9377 words, opening and Q&A present, call date 2025-07-30 maps to 2025 Q2); previous status unavailable_online |
| ACGL 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8906 words, opening and Q&A present, call date 2025-10-28 maps to 2025 Q3); previous status unavailable_online |
| ACGL 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7763 words, opening and Q&A present, call date 2026-02-10 maps to 2025 Q4); previous status unavailable_online |
| ACGL 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8407 words, opening and Q&A present, call date 2026-04-29 maps to 2026 Q1); previous status unavailable_online |
| ACGL 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8174 words, opening and Q&A present, call date 2026-07-29 maps to 2026 Q2); previous status unavailable_online |
| ACN 2022 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9154 words, opening and Q&A present, call date 2022-03-17 maps to 2022 Q1); previous status requires_review |
| ACN 2022 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8537 words, opening and Q&A present, call date 2022-06-23 maps to 2022 Q2); previous status requires_review |
| ACN 2022 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8946 words, opening and Q&A present, call date 2022-09-22 maps to 2022 Q3); previous status requires_review |
| ACN 2022 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9059 words, opening and Q&A present, call date 2022-12-16 maps to 2022 Q4); previous status requires_review |
| ACN 2023 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9562 words, opening and Q&A present, call date 2023-03-23 maps to 2023 Q1); previous status requires_review |
| ACN 2023 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9581 words, opening and Q&A present, call date 2023-06-22 maps to 2023 Q2); previous status requires_review |
| ACN 2023 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9756 words, opening and Q&A present, call date 2023-09-28 maps to 2023 Q3); previous status requires_review |
| ACN 2023 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10227 words, opening and Q&A present, call date 2023-12-19 maps to 2023 Q4); previous status requires_review |
| ACN 2024 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9171 words, opening and Q&A present, call date 2024-03-21 maps to 2024 Q1); previous status requires_review |
| ACN 2024 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9404 words, opening and Q&A present, call date 2024-06-20 maps to 2024 Q2); previous status requires_review |
| ACN 2024 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9707 words, opening and Q&A present, call date 2024-09-26 maps to 2024 Q3); previous status requires_review |
| ACN 2024 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9277 words, opening and Q&A present, call date 2024-12-19 maps to 2024 Q4); previous status requires_review |
| ACN 2025 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9659 words, opening and Q&A present, call date 2025-03-20 maps to 2025 Q1); previous status requires_review |
| ACN 2025 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8175 words, opening and Q&A present, call date 2025-06-20 maps to 2025 Q2); previous status requires_review |
| ACN 2025 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8770 words, opening and Q&A present, call date 2025-09-25 maps to 2025 Q3); previous status requires_review |
| ACN 2025 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8876 words, opening and Q&A present, call date 2025-12-18 maps to 2025 Q4); previous status requires_review |
| ACN 2026 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8936 words, opening and Q&A present, call date 2026-03-19 maps to 2026 Q1); previous status requires_review |
| ACN 2026 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8662 words, opening and Q&A present, call date 2026-06-18 maps to 2026 Q2); previous status requires_review |
| ADI 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6138 words, opening and Q&A present, call date 2022-02-16 maps to 2021 Q4); previous status unavailable_online |
| ADI 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5902 words, opening and Q&A present, call date 2022-05-18 maps to 2022 Q1); previous status unavailable_online |
| ADI 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5972 words, opening and Q&A present, call date 2022-08-17 maps to 2022 Q2); previous status unavailable_online |
| ADI 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6541 words, opening and Q&A present, call date 2022-11-22 maps to 2022 Q3); previous status unavailable_online |
| ADI 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6528 words, opening and Q&A present, call date 2023-02-15 maps to 2022 Q4); previous status unavailable_online |
| ADI 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6589 words, opening and Q&A present, call date 2023-05-24 maps to 2023 Q1); previous status unavailable_online |
| ADI 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6686 words, opening and Q&A present, call date 2023-08-23 maps to 2023 Q2); previous status unavailable_online |
| ADI 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6316 words, opening and Q&A present, call date 2023-11-21 maps to 2023 Q3); previous status unavailable_online |
| ADI 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6097 words, opening and Q&A present, call date 2024-02-21 maps to 2023 Q4); previous status unavailable_online |
| ADI 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5824 words, opening and Q&A present, call date 2024-05-22 maps to 2024 Q1); previous status unavailable_online |
| ADI 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5045 words, opening and Q&A present, call date 2024-08-21 maps to 2024 Q2); previous status unavailable_online |
| ADI 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6508 words, opening and Q&A present, call date 2024-11-26 maps to 2024 Q3); previous status unavailable_online |
| ADI 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5519 words, opening and Q&A present, call date 2025-02-19 maps to 2024 Q4); previous status unavailable_online |
| ADI 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5794 words, opening and Q&A present, call date 2025-05-22 maps to 2025 Q1); previous status unavailable_online |
| ADI 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5730 words, opening and Q&A present, call date 2025-08-20 maps to 2025 Q2); previous status unavailable_online |
| ADI 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at MarketBeat (transcript provided by Quartr) (6434 words, opening and Q&A present, call date 2025-11-25 maps to 2025 Q3); previous status unavailable_online |
| ADI 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5926 words, opening and Q&A present, call date 2026-02-18 maps to 2025 Q4); previous status unavailable_online |
| ADI 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5903 words, opening and Q&A present, call date 2026-05-20 maps to 2026 Q1); previous status unavailable_online |
| ADI 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6391 words, opening and Q&A present, call date 2026-08-19 maps to 2026 Q2); previous status unavailable_online |
| AEE 2022 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8307 words, opening and Q&A present, call date 2023-02-16 maps to 2022 Q4); previous status requires_review |
| AEE 2026 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6299 words, opening and Q&A present, call date 2026-05-06 maps to 2026 Q1); previous status requires_review |
| AEP 2021 Q4 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 70.1, 'words': 8955, 'wpm': 127.8, 'coverage': 0.997, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; meet |
| AEP 2022 Q1 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 63.3, 'words': 10156, 'wpm': 160.4, 'coverage': 0.998, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; mee |
| AEP 2022 Q2 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 73.8, 'words': 9280, 'wpm': 125.7, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2022 Q3 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 50.6, 'words': 8325, 'wpm': 164.4, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; meet |
| AEP 2022 Q4 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 54.5, 'words': 8925, 'wpm': 163.8, 'coverage': 0.997, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2023 Q1 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 57.1, 'words': 9633, 'wpm': 168.8, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2023 Q2 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 63.6, 'words': 10671, 'wpm': 167.9, 'coverage': 1.0, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; meets |
| AEP 2023 Q3 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 66.5, 'words': 10145, 'wpm': 152.5, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; mee |
| AEP 2023 Q4 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 60.2, 'words': 8652, 'wpm': 143.6, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; meet |
| AEP 2024 Q1 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 55.1, 'words': 8170, 'wpm': 148.2, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; meet |
| AEP 2024 Q2 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 54.6, 'words': 7925, 'wpm': 145.1, 'coverage': 0.998, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2024 Q3 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 70.0, 'words': 9958, 'wpm': 142.3, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2024 Q4 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 65.7, 'words': 9757, 'wpm': 148.5, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2025 Q1 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 63.2, 'words': 9208, 'wpm': 145.6, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2025 Q2 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 64.3, 'words': 9385, 'wpm': 145.9, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2025 Q3 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 61.2, 'words': 8937, 'wpm': 145.9, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; meet |
| AEP 2025 Q4 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 58.2, 'words': 8451, 'wpm': 145.3, 'coverage': 0.993, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AEP 2026 Q1 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 75.0, 'words': 10698, 'wpm': 142.6, 'coverage': 0.993, 'named': True, 'qa': True, 'call': True, 'max_repeat': 2}; mee |
| AEP 2026 Q2 | recovery-2 | audio_available | new_complete | official recording transcribed locally (faster-whisper 1.2.1, model small.en (CTranslate2 int8, CPU), {'beam_size': 5, 'language': 'en', 'vad_filter': True}); checks {'duration_min': 60.9, 'words': 8202, 'wpm': 134.7, 'coverage': 0.999, 'named': True, 'qa': True, 'call': True, 'max_repeat': 1}; meet |
| AES 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7957 words, opening and Q&A present, call date 2022-02-25 maps to 2021 Q4); previous status unavailable_online |
| AES 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9528 words, opening and Q&A present, call date 2022-05-06 maps to 2022 Q1); previous status unavailable_online |
| AES 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7549 words, opening and Q&A present, call date 2022-08-05 maps to 2022 Q2); previous status unavailable_online |
| AES 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7667 words, opening and Q&A present, call date 2022-11-04 maps to 2022 Q3); previous status unavailable_online |
| AES 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8339 words, opening and Q&A present, call date 2023-02-27 maps to 2022 Q4); previous status unavailable_online |
| AES 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7102 words, opening and Q&A present, call date 2023-05-05 maps to 2023 Q1); previous status unavailable_online |
| AES 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8799 words, opening and Q&A present, call date 2023-08-04 maps to 2023 Q2); previous status unavailable_online |
| AES 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8806 words, opening and Q&A present, call date 2023-11-03 maps to 2023 Q3); previous status unavailable_online |
| AES 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7623 words, opening and Q&A present, call date 2024-02-27 maps to 2023 Q4); previous status unavailable_online |
| AES 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at MarketBeat (transcript provided by Quartr) (9136 words, opening and Q&A present, call date 2024-05-03 maps to 2024 Q1); previous status unavailable_online |
| AES 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9064 words, opening and Q&A present, call date 2024-08-02 maps to 2024 Q2); previous status unavailable_online |
| AES 2024 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9170 words, opening and Q&A present, call date 2024-11-01 maps to 2024 Q3); previous status requires_review |
| AES 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8902 words, opening and Q&A present, call date 2025-02-28 maps to 2024 Q4); previous status unavailable_online |
| AES 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7761 words, opening and Q&A present, call date 2025-05-02 maps to 2025 Q1); previous status unavailable_online |
| AES 2025 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8041 words, opening and Q&A present, call date 2025-08-01 maps to 2025 Q2); previous status requires_review |
| AES 2025 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6807 words, opening and Q&A present, call date 2025-11-05 maps to 2025 Q3); previous status requires_review |
| AIG 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9294 words, opening and Q&A present, call date 2022-11-02 maps to 2022 Q3); previous status unavailable_online |
| AIG 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9452 words, opening and Q&A present, call date 2023-02-16 maps to 2022 Q4); previous status unavailable_online |
| AIG 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9055 words, opening and Q&A present, call date 2023-05-05 maps to 2023 Q1); previous status unavailable_online |
| AIG 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9006 words, opening and Q&A present, call date 2023-08-02 maps to 2023 Q2); previous status unavailable_online |
| AIG 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9128 words, opening and Q&A present, call date 2023-11-02 maps to 2023 Q3); previous status unavailable_online |
| AIG 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9168 words, opening and Q&A present, call date 2024-02-14 maps to 2023 Q4); previous status unavailable_online |
| AIG 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8885 words, opening and Q&A present, call date 2024-05-02 maps to 2024 Q1); previous status unavailable_online |
| AIG 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9401 words, opening and Q&A present, call date 2024-08-01 maps to 2024 Q2); previous status unavailable_online |
| AIG 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9206 words, opening and Q&A present, call date 2024-11-05 maps to 2024 Q3); previous status unavailable_online |
| AIG 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8909 words, opening and Q&A present, call date 2025-02-12 maps to 2024 Q4); previous status unavailable_online |
| AIG 2025 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9004 words, opening and Q&A present, call date 2025-05-02 maps to 2025 Q1); previous status audio_available |
| AIG 2025 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8838 words, opening and Q&A present, call date 2025-08-07 maps to 2025 Q2); previous status audio_available |
| AIG 2025 Q3 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9005 words, opening and Q&A present, call date 2025-11-05 maps to 2025 Q3); previous status audio_available |
| AIG 2025 Q4 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8844 words, opening and Q&A present, call date 2026-02-11 maps to 2025 Q4); previous status audio_available |
| AIG 2026 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9177 words, opening and Q&A present, call date 2026-05-01 maps to 2026 Q1); previous status audio_available |
| AIG 2026 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9605 words, opening and Q&A present, call date 2026-08-07 maps to 2026 Q2); previous status audio_available |
| AJG 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9307 words, opening and Q&A present, call date 2022-01-27 maps to 2021 Q4); previous status unavailable_online |
| AJG 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10101 words, opening and Q&A present, call date 2022-04-28 maps to 2022 Q1); previous status unavailable_online |
| AJG 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8011 words, opening and Q&A present, call date 2022-08-01 maps to 2022 Q2); previous status unavailable_online |
| AJG 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10421 words, opening and Q&A present, call date 2022-10-27 maps to 2022 Q3); previous status unavailable_online |
| AJG 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6727 words, opening and Q&A present, call date 2023-01-26 maps to 2022 Q4); previous status unavailable_online |
| AJG 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9244 words, opening and Q&A present, call date 2023-04-27 maps to 2023 Q1); previous status unavailable_online |
| AJG 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10883 words, opening and Q&A present, call date 2023-07-28 maps to 2023 Q2); previous status unavailable_online |
| AJG 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8921 words, opening and Q&A present, call date 2023-10-26 maps to 2023 Q3); previous status unavailable_online |
| AJG 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9195 words, opening and Q&A present, call date 2024-01-26 maps to 2023 Q4); previous status unavailable_online |
| AJG 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8718 words, opening and Q&A present, call date 2024-04-25 maps to 2024 Q1); previous status unavailable_online |
| AJG 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9680 words, opening and Q&A present, call date 2024-07-25 maps to 2024 Q2); previous status unavailable_online |
| AJG 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8945 words, opening and Q&A present, call date 2024-10-24 maps to 2024 Q3); previous status unavailable_online |
| AJG 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9159 words, opening and Q&A present, call date 2025-01-30 maps to 2024 Q4); previous status unavailable_online |
| AJG 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8528 words, opening and Q&A present, call date 2025-05-01 maps to 2025 Q1); previous status unavailable_online |
| AJG 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7151 words, opening and Q&A present, call date 2025-07-31 maps to 2025 Q2); previous status unavailable_online |
| AJG 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11290 words, opening and Q&A present, call date 2025-10-30 maps to 2025 Q3); previous status unavailable_online |
| AJG 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (12674 words, opening and Q&A present, call date 2026-01-29 maps to 2025 Q4); previous status unavailable_online |
| AJG 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7549 words, opening and Q&A present, call date 2026-04-30 maps to 2026 Q1); previous status unavailable_online |
| AJG 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10472 words, opening and Q&A present, call date 2026-07-30 maps to 2026 Q2); previous status unavailable_online |
| AMCR 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7780 words, opening and Q&A present, call date 2022-05-03 maps to 2022 Q1); previous status unavailable_online |
| AME 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7522 words, opening and Q&A present, call date 2022-02-03 maps to 2021 Q4); previous status unavailable_online |
| AME 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5461 words, opening and Q&A present, call date 2022-05-03 maps to 2022 Q1); previous status unavailable_online |
| AME 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6502 words, opening and Q&A present, call date 2022-08-02 maps to 2022 Q2); previous status unavailable_online |
| AME 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6964 words, opening and Q&A present, call date 2022-11-01 maps to 2022 Q3); previous status unavailable_online |
| AME 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6755 words, opening and Q&A present, call date 2023-02-02 maps to 2022 Q4); previous status unavailable_online |
| AME 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6685 words, opening and Q&A present, call date 2023-05-02 maps to 2023 Q1); previous status unavailable_online |
| AME 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5131 words, opening and Q&A present, call date 2023-08-01 maps to 2023 Q2); previous status unavailable_online |
| AME 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7077 words, opening and Q&A present, call date 2023-10-31 maps to 2023 Q3); previous status unavailable_online |
| AME 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8330 words, opening and Q&A present, call date 2024-02-06 maps to 2023 Q4); previous status unavailable_online |
| AME 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6693 words, opening and Q&A present, call date 2024-05-02 maps to 2024 Q1); previous status unavailable_online |
| AME 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7974 words, opening and Q&A present, call date 2024-08-01 maps to 2024 Q2); previous status unavailable_online |
| AME 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7498 words, opening and Q&A present, call date 2024-10-31 maps to 2024 Q3); previous status unavailable_online |
| AME 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7531 words, opening and Q&A present, call date 2025-02-04 maps to 2024 Q4); previous status unavailable_online |
| AME 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9167 words, opening and Q&A present, call date 2025-05-01 maps to 2025 Q1); previous status unavailable_online |
| AME 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7784 words, opening and Q&A present, call date 2025-07-31 maps to 2025 Q2); previous status unavailable_online |
| AME 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7860 words, opening and Q&A present, call date 2025-10-30 maps to 2025 Q3); previous status unavailable_online |
| AME 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9274 words, opening and Q&A present, call date 2026-02-03 maps to 2025 Q4); previous status unavailable_online |
| AME 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7535 words, opening and Q&A present, call date 2026-04-30 maps to 2026 Q1); previous status unavailable_online |
| AME 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7758 words, opening and Q&A present, call date 2026-08-04 maps to 2026 Q2); previous status unavailable_online |
| AMGN 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (31160 words, opening and Q&A present, call date 2022-02-08 maps to 2021 Q4); previous status unavailable_online |
| AMGN 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9842 words, opening and Q&A present, call date 2022-04-27 maps to 2022 Q1); previous status unavailable_online |
| AMGN 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10033 words, opening and Q&A present, call date 2022-08-04 maps to 2022 Q2); previous status unavailable_online |
| AMGN 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7793 words, opening and Q&A present, call date 2022-11-03 maps to 2022 Q3); previous status unavailable_online |
| AMGN 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10199 words, opening and Q&A present, call date 2023-01-31 maps to 2022 Q4); previous status unavailable_online |
| AMGN 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10526 words, opening and Q&A present, call date 2023-04-27 maps to 2023 Q1); previous status unavailable_online |
| AMGN 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10170 words, opening and Q&A present, call date 2023-08-03 maps to 2023 Q2); previous status unavailable_online |
| AMGN 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11687 words, opening and Q&A present, call date 2023-10-31 maps to 2023 Q3); previous status unavailable_online |
| AMGN 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11293 words, opening and Q&A present, call date 2024-02-06 maps to 2023 Q4); previous status unavailable_online |
| AMGN 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9158 words, opening and Q&A present, call date 2024-05-01 maps to 2024 Q1); previous status unavailable_online |
| AMGN 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9044 words, opening and Q&A present, call date 2024-08-06 maps to 2024 Q2); previous status unavailable_online |
| AMGN 2025 Q1 | recovery-1 | requires_review | new_complete | earlier file empty or truncated (kept, rejected); page re-fetched and checked |
| AMGN 2025 Q3 | recovery-1 | requires_review | new_complete | earlier file empty or truncated (kept, rejected); page re-fetched and checked |
| AMGN 2025 Q4 | recovery-4-screen | new_complete | new_complete | stricter opening screen (2026-11-05): MarketBeat/Quartr text begins mid-Q&A at 00:52:27 (1,953 words); opening, prepared remarks and most of the Q&A are missing; partial |
| AMGN 2025 Q4 | recovery-3 | partial_only | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9009 words, opening and Q&A present, call date 2026-02-03 maps to 2025 Q4); previous status partial_only |
| AMGN 2026 Q1 | recovery-1 | requires_review | new_complete | earlier file empty or truncated (kept, rejected); page re-fetched and checked |
| AMGN 2026 Q2 | recovery-4-screen | new_complete | new_complete | stricter opening screen (2026-11-05): MarketBeat/Quartr text begins mid-Q&A at about 00:32 (4,819 words); opening and prepared remarks are missing; partial |
| AMGN 2026 Q2 | recovery-3 | partial_only | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8572 words, opening and Q&A present, call date 2026-08-04 maps to 2026 Q2); previous status partial_only |
| AMP 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9910 words, opening and Q&A present, call date 2022-01-27 maps to 2021 Q4); previous status unavailable_online |
| AMP 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8031 words, opening and Q&A present, call date 2022-04-26 maps to 2022 Q1); previous status unavailable_online |
| AMP 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7342 words, opening and Q&A present, call date 2022-07-27 maps to 2022 Q2); previous status unavailable_online |
| AMP 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9513 words, opening and Q&A present, call date 2022-10-26 maps to 2022 Q3); previous status unavailable_online |
| AMP 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8435 words, opening and Q&A present, call date 2023-01-26 maps to 2022 Q4); previous status unavailable_online |
| AMP 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9427 words, opening and Q&A present, call date 2023-04-25 maps to 2023 Q1); previous status unavailable_online |
| AMP 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8836 words, opening and Q&A present, call date 2023-07-27 maps to 2023 Q2); previous status unavailable_online |
| AMP 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6628 words, opening and Q&A present, call date 2023-10-26 maps to 2023 Q3); previous status unavailable_online |
| AMP 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7414 words, opening and Q&A present, call date 2024-01-25 maps to 2023 Q4); previous status unavailable_online |
| AMP 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7365 words, opening and Q&A present, call date 2024-04-23 maps to 2024 Q1); previous status unavailable_online |
| AMP 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6996 words, opening and Q&A present, call date 2024-07-25 maps to 2024 Q2); previous status unavailable_online |
| AMP 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9578 words, opening and Q&A present, call date 2024-10-24 maps to 2024 Q3); previous status unavailable_online |
| AMP 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6982 words, opening and Q&A present, call date 2025-01-30 maps to 2024 Q4); previous status unavailable_online |
| AMP 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7036 words, opening and Q&A present, call date 2025-04-24 maps to 2025 Q1); previous status unavailable_online |
| AMP 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7627 words, opening and Q&A present, call date 2025-07-24 maps to 2025 Q2); previous status unavailable_online |
| AMP 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7473 words, opening and Q&A present, call date 2025-10-30 maps to 2025 Q3); previous status unavailable_online |
| AMP 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7773 words, opening and Q&A present, call date 2026-01-29 maps to 2025 Q4); previous status unavailable_online |
| AMP 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9328 words, opening and Q&A present, call date 2026-04-23 maps to 2026 Q1); previous status unavailable_online |
| AMP 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8015 words, opening and Q&A present, call date 2026-07-23 maps to 2026 Q2); previous status unavailable_online |
| AMT 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10546 words, opening and Q&A present, call date 2023-04-26 maps to 2023 Q1); previous status unavailable_online |
| AMT 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10059 words, opening and Q&A present, call date 2025-04-29 maps to 2025 Q1); previous status unavailable_online |
| AMT 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9252 words, opening and Q&A present, call date 2025-07-29 maps to 2025 Q2); previous status unavailable_online |
| AMT 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9202 words, opening and Q&A present, call date 2025-10-28 maps to 2025 Q3); previous status unavailable_online |
| AMT 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9461 words, opening and Q&A present, call date 2026-02-24 maps to 2025 Q4); previous status unavailable_online |
| AMT 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9611 words, opening and Q&A present, call date 2026-04-28 maps to 2026 Q1); previous status unavailable_online |
| AMT 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9389 words, opening and Q&A present, call date 2026-07-28 maps to 2026 Q2); previous status unavailable_online |
| AON 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8934 words, opening and Q&A present, call date 2026-01-30 maps to 2025 Q4); previous status unavailable_online |
| AOS 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9405 words, opening and Q&A present, call date 2022-01-27 maps to 2021 Q4); previous status unavailable_online |
| AOS 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7623 words, opening and Q&A present, call date 2022-04-28 maps to 2022 Q1); previous status unavailable_online |
| AOS 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8192 words, opening and Q&A present, call date 2022-07-28 maps to 2022 Q2); previous status unavailable_online |
| AOS 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7738 words, opening and Q&A present, call date 2022-10-27 maps to 2022 Q3); previous status unavailable_online |
| AOS 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7918 words, opening and Q&A present, call date 2023-01-31 maps to 2022 Q4); previous status unavailable_online |
| AOS 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6841 words, opening and Q&A present, call date 2023-04-27 maps to 2023 Q1); previous status unavailable_online |
| AOS 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6724 words, opening and Q&A present, call date 2023-07-27 maps to 2023 Q2); previous status unavailable_online |
| AOS 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3922 words, opening and Q&A present, call date 2023-10-26 maps to 2023 Q3); previous status unavailable_online |
| AOS 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6667 words, opening and Q&A present, call date 2024-01-30 maps to 2023 Q4); previous status unavailable_online |
| AOS 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6688 words, opening and Q&A present, call date 2024-04-25 maps to 2024 Q1); previous status unavailable_online |
| AOS 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6966 words, opening and Q&A present, call date 2024-07-23 maps to 2024 Q2); previous status unavailable_online |
| AOS 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8803 words, opening and Q&A present, call date 2024-10-22 maps to 2024 Q3); previous status unavailable_online |
| AOS 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10329 words, opening and Q&A present, call date 2025-01-30 maps to 2024 Q4); previous status unavailable_online |
| AOS 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7817 words, opening and Q&A present, call date 2025-04-29 maps to 2025 Q1); previous status unavailable_online |
| AOS 2025 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9868 words, opening and Q&A present, call date 2025-07-24 maps to 2025 Q2); previous status requires_review |
| AOS 2025 Q3 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6859 words, opening and Q&A present, call date 2025-10-28 maps to 2025 Q3); previous status requires_review |
| AOS 2025 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8899 words, opening and Q&A present, call date 2026-01-29 maps to 2025 Q4); previous status requires_review |
| AOS 2026 Q1 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6827 words, opening and Q&A present, call date 2026-04-30 maps to 2026 Q1); previous status requires_review |
| AOS 2026 Q2 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9047 words, opening and Q&A present, call date 2026-07-30 maps to 2026 Q2); previous status requires_review |
| ARE 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9149 words, opening and Q&A present, call date 2022-02-01 maps to 2021 Q4); previous status unavailable_online |
| ARE 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10030 words, opening and Q&A present, call date 2022-04-26 maps to 2022 Q1); previous status unavailable_online |
| ARE 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (12505 words, opening and Q&A present, call date 2022-07-26 maps to 2022 Q2); previous status unavailable_online |
| ARE 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (12019 words, opening and Q&A present, call date 2022-10-25 maps to 2022 Q3); previous status unavailable_online |
| ARE 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10839 words, opening and Q&A present, call date 2023-01-31 maps to 2022 Q4); previous status unavailable_online |
| ARE 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (12151 words, opening and Q&A present, call date 2023-04-25 maps to 2023 Q1); previous status unavailable_online |
| ARE 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11356 words, opening and Q&A present, call date 2023-07-25 maps to 2023 Q2); previous status unavailable_online |
| ARE 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10949 words, opening and Q&A present, call date 2023-10-24 maps to 2023 Q3); previous status unavailable_online |
| ARE 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10096 words, opening and Q&A present, call date 2024-01-30 maps to 2023 Q4); previous status unavailable_online |
| ARE 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9667 words, opening and Q&A present, call date 2024-04-23 maps to 2024 Q1); previous status unavailable_online |
| ARE 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11185 words, opening and Q&A present, call date 2024-07-23 maps to 2024 Q2); previous status unavailable_online |
| ARE 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9503 words, opening and Q&A present, call date 2024-10-22 maps to 2024 Q3); previous status unavailable_online |
| ARE 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10471 words, opening and Q&A present, call date 2025-01-28 maps to 2024 Q4); previous status unavailable_online |
| ARE 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11691 words, opening and Q&A present, call date 2025-04-29 maps to 2025 Q1); previous status unavailable_online |
| ARE 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8946 words, opening and Q&A present, call date 2025-07-22 maps to 2025 Q2); previous status unavailable_online |
| ARE 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (12138 words, opening and Q&A present, call date 2025-10-28 maps to 2025 Q3); previous status unavailable_online |
| ARE 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9242 words, opening and Q&A present, call date 2026-01-27 maps to 2025 Q4); previous status unavailable_online |
| ARE 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11250 words, opening and Q&A present, call date 2026-04-28 maps to 2026 Q1); previous status unavailable_online |
| ARE 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9838 words, opening and Q&A present, call date 2026-08-04 maps to 2026 Q2); previous status unavailable_online |
| ATO 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7170 words, opening and Q&A present, call date 2022-11-10 maps to 2022 Q3); previous status unavailable_online |
| ATO 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3519 words, opening and Q&A present, call date 2023-02-08 maps to 2022 Q4); previous status unavailable_online |
| ATO 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3113 words, opening and Q&A present, call date 2023-05-04 maps to 2023 Q1); previous status unavailable_online |
| ATO 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (2548 words, opening and Q&A present, call date 2023-08-03 maps to 2023 Q2); previous status unavailable_online |
| ATO 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5348 words, opening and Q&A present, call date 2023-11-09 maps to 2023 Q3); previous status unavailable_online |
| ATO 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (4185 words, opening and Q&A present, call date 2024-02-07 maps to 2023 Q4); previous status unavailable_online |
| ATO 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (2934 words, opening and Q&A present, call date 2024-05-09 maps to 2024 Q1); previous status unavailable_online |
| ATO 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (2571 words, opening and Q&A present, call date 2024-08-08 maps to 2024 Q2); previous status unavailable_online |
| ATO 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5230 words, opening and Q&A present, call date 2024-11-07 maps to 2024 Q3); previous status unavailable_online |
| ATO 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3779 words, opening and Q&A present, call date 2025-02-05 maps to 2024 Q4); previous status unavailable_online |
| ATO 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (4044 words, opening and Q&A present, call date 2025-05-08 maps to 2025 Q1); previous status unavailable_online |
| ATO 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3010 words, opening and Q&A present, call date 2025-08-07 maps to 2025 Q2); previous status unavailable_online |
| ATO 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (4544 words, opening and Q&A present, call date 2025-11-06 maps to 2025 Q3); previous status unavailable_online |
| ATO 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3754 words, opening and Q&A present, call date 2026-02-04 maps to 2025 Q4); previous status unavailable_online |
| ATO 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (3583 words, opening and Q&A present, call date 2026-05-07 maps to 2026 Q1); previous status unavailable_online |
| ATO 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (2830 words, opening and Q&A present, call date 2026-08-06 maps to 2026 Q2); previous status unavailable_online |
| AWK 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6758 words, opening and Q&A present, call date 2022-02-17 maps to 2021 Q4); previous status unavailable_online |
| AWK 2022 Q3 | recovery-3 | new_complete | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10213 words, opening and Q&A present, call date 2022-11-01 maps to 2022 Q3); previous status requires_review |
| AWK 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (4947 words, opening and Q&A present, call date 2023-02-16 maps to 2022 Q4); previous status unavailable_online |
| AWK 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8742 words, opening and Q&A present, call date 2024-02-15 maps to 2023 Q4); previous status unavailable_online |
| BAX 2021 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at MarketBeat (transcript provided by Quartr) (9049 words, opening and Q&A present, call date 2021-10-27 maps to 2021 Q3); previous status unavailable_online |
| BAX 2024 Q4 | recovery-3 | requires_review | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9997 words, opening and Q&A present, call date 2025-02-20 maps to 2024 Q4); previous status requires_review |
| BDX 2024 Q4 | recovery-1 | requires_review | new_complete | earlier file (Boston Scientific text) is quarantined; page re-fetched and checked: BD named, first quarter fiscal 2025, prepared remarks and Q&A |
| BEN 2021 Q2 | recovery-1 | absent | new_complete | Fool Tier A page for this slot was never written (filename collision with the 2021 Q1 call); rebuilt from the cached page as ben_FY21_Q3_call2021-08-03.md (8057 words) |
| BF.B 2021 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9094 words, opening and Q&A present, call date 2021-06-09 maps to 2021 Q1); previous status unavailable_online |
| BF.B 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (10141 words, opening and Q&A present, call date 2022-03-03 maps to 2021 Q4); previous status unavailable_online |
| BF.B 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (10319 words, opening and Q&A present, call date 2022-06-08 maps to 2022 Q1); previous status unavailable_online |
| BF.B 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9861 words, opening and Q&A present, call date 2022-08-31 maps to 2022 Q2); previous status unavailable_online |
| BF.B 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9496 words, opening and Q&A present, call date 2022-12-07 maps to 2022 Q3); previous status unavailable_online |
| BF.B 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9809 words, opening and Q&A present, call date 2023-03-08 maps to 2022 Q4); previous status unavailable_online |
| BF.B 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9206 words, opening and Q&A present, call date 2023-06-07 maps to 2023 Q1); previous status unavailable_online |
| BF.B 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9761 words, opening and Q&A present, call date 2023-08-30 maps to 2023 Q2); previous status unavailable_online |
| BF.B 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9773 words, opening and Q&A present, call date 2023-12-06 maps to 2023 Q3); previous status unavailable_online |
| BF.B 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9983 words, opening and Q&A present, call date 2024-03-06 maps to 2023 Q4); previous status unavailable_online |
| BF.B 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9936 words, opening and Q&A present, call date 2024-06-05 maps to 2024 Q1); previous status unavailable_online |
| BF.B 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10011 words, opening and Q&A present, call date 2024-08-29 maps to 2024 Q2); previous status unavailable_online |
| BF.B 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9339 words, opening and Q&A present, call date 2024-12-05 maps to 2024 Q3); previous status unavailable_online |
| BF.B 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9915 words, opening and Q&A present, call date 2025-03-05 maps to 2024 Q4); previous status unavailable_online |
| BF.B 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9957 words, opening and Q&A present, call date 2025-06-05 maps to 2025 Q1); previous status unavailable_online |
| BF.B 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9501 words, opening and Q&A present, call date 2025-08-28 maps to 2025 Q2); previous status unavailable_online |
| BF.B 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8851 words, opening and Q&A present, call date 2025-12-04 maps to 2025 Q3); previous status unavailable_online |
| BF.B 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9521 words, opening and Q&A present, call date 2026-03-04 maps to 2025 Q4); previous status unavailable_online |
| BF.B 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8372 words, opening and Q&A present, call date 2026-06-04 maps to 2026 Q1); previous status unavailable_online |
| BF.B 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10085 words, opening and Q&A present, call date 2026-09-02 maps to 2026 Q2); previous status unavailable_online |
| BLK 2022 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8314 words, opening and Q&A present, call date 2022-04-13 maps to 2022 Q1); previous status audio_available |
| BLK 2023 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7981 words, opening and Q&A present, call date 2023-04-14 maps to 2023 Q1); previous status audio_available |
| BLK 2025 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9065 words, opening and Q&A present, call date 2025-04-11 maps to 2025 Q1); previous status audio_available |
| BLK 2025 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9232 words, opening and Q&A present, call date 2025-07-15 maps to 2025 Q2); previous status audio_available |
| BLK 2025 Q3 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9320 words, opening and Q&A present, call date 2025-10-14 maps to 2025 Q3); previous status audio_available |
| BLK 2025 Q4 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8927 words, opening and Q&A present, call date 2026-01-15 maps to 2025 Q4); previous status audio_available |
| BLK 2026 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8564 words, opening and Q&A present, call date 2026-04-14 maps to 2026 Q1); previous status audio_available |
| BLK 2026 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8845 words, opening and Q&A present, call date 2026-07-15 maps to 2026 Q2); previous status audio_available |
| BMY 2023 Q1 | recovery-audit | new_complete | new_complete | saved file held 69/120 source paragraphs (coverage 0.57); replaced by a fresh extraction |
| BMY 2025 Q1 | recovery-audit | new_complete | new_complete | saved file held 104/154 source paragraphs (coverage 0.68); replaced by a fresh extraction |
| BMY 2025 Q2 | recovery-audit | new_complete | new_complete | saved file held 81/127 source paragraphs (coverage 0.64); replaced by a fresh extraction |
| BMY 2025 Q3 | recovery-audit | new_complete | new_complete | saved file held 84/171 source paragraphs (coverage 0.49); replaced by a fresh extraction |
| BMY 2025 Q4 | recovery-audit | new_complete | new_complete | saved file held 80/122 source paragraphs (coverage 0.66); replaced by a fresh extraction |
| BMY 2026 Q1 | recovery-audit | new_complete | new_complete | saved file held 78/124 source paragraphs (coverage 0.63); replaced by a fresh extraction |
| BMY 2026 Q2 | recovery-audit | new_complete | new_complete | saved file held 81/122 source paragraphs (coverage 0.66); replaced by a fresh extraction |
| CBOE 2023 Q2 | recovery-4-screen | new_complete | unavailable_online | LLM-processed text: ROIC text contains a language model's transcription instructions ('Rules: - Identify speakers: begin each speaking turn ...') inside the first speaker turn: publisher LLM output, not verbatim; file quarantined, status restored |
| CEG 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8703 words, opening and Q&A present, call date 2022-11-08 maps to 2022 Q3); previous status unavailable_online |
| CEG 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9071 words, opening and Q&A present, call date 2023-02-16 maps to 2022 Q4); previous status unavailable_online |
| CEG 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5184 words, opening and Q&A present, call date 2023-05-05 maps to 2023 Q1); previous status unavailable_online |
| CEG 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6933 words, opening and Q&A present, call date 2023-08-06 maps to 2023 Q2); previous status unavailable_online |
| CEG 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7202 words, opening and Q&A present, call date 2023-11-06 maps to 2023 Q3); previous status unavailable_online |
| CEG 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (12351 words, opening and Q&A present, call date 2024-02-27 maps to 2023 Q4); previous status unavailable_online |
| CEG 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7687 words, opening and Q&A present, call date 2024-05-09 maps to 2024 Q1); previous status unavailable_online |
| CEG 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8818 words, opening and Q&A present, call date 2024-08-06 maps to 2024 Q2); previous status unavailable_online |
| CEG 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9745 words, opening and Q&A present, call date 2025-05-06 maps to 2025 Q1); previous status unavailable_online |
| CEG 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9339 words, opening and Q&A present, call date 2025-08-07 maps to 2025 Q2); previous status unavailable_online |
| CEG 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8645 words, opening and Q&A present, call date 2025-11-07 maps to 2025 Q3); previous status unavailable_online |
| CEG 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11301 words, opening and Q&A present, call date 2026-03-31 maps to 2025 Q4); previous status unavailable_online |
| CEG 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7930 words, opening and Q&A present, call date 2026-05-11 maps to 2026 Q1); previous status unavailable_online |
| CEG 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8338 words, opening and Q&A present, call date 2026-08-06 maps to 2026 Q2); previous status unavailable_online |
| CHRW 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10151 words, opening and Q&A present, call date 2022-02-02 maps to 2021 Q4); previous status unavailable_online |
| CHRW 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10203 words, opening and Q&A present, call date 2022-04-27 maps to 2022 Q1); previous status unavailable_online |
| CHRW 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9876 words, opening and Q&A present, call date 2022-07-27 maps to 2022 Q2); previous status unavailable_online |
| CHRW 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8929 words, opening and Q&A present, call date 2022-11-02 maps to 2022 Q3); previous status unavailable_online |
| CHRW 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8736 words, opening and Q&A present, call date 2023-02-01 maps to 2022 Q4); previous status unavailable_online |
| CHRW 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8827 words, opening and Q&A present, call date 2023-04-26 maps to 2023 Q1); previous status unavailable_online |
| CHRW 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9219 words, opening and Q&A present, call date 2023-08-02 maps to 2023 Q2); previous status unavailable_online |
| CHRW 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8523 words, opening and Q&A present, call date 2023-11-01 maps to 2023 Q3); previous status unavailable_online |
| CHRW 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8185 words, opening and Q&A present, call date 2024-01-31 maps to 2023 Q4); previous status unavailable_online |
| CHRW 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8441 words, opening and Q&A present, call date 2024-05-01 maps to 2024 Q1); previous status unavailable_online |
| CHRW 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8962 words, opening and Q&A present, call date 2024-07-31 maps to 2024 Q2); previous status unavailable_online |
| CHRW 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8925 words, opening and Q&A present, call date 2024-10-30 maps to 2024 Q3); previous status unavailable_online |
| CHRW 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7169 words, opening and Q&A present, call date 2025-01-29 maps to 2024 Q4); previous status unavailable_online |
| CHRW 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8611 words, opening and Q&A present, call date 2025-04-30 maps to 2025 Q1); previous status unavailable_online |
| CHRW 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9180 words, opening and Q&A present, call date 2025-07-30 maps to 2025 Q2); previous status unavailable_online |
| CHRW 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11014 words, opening and Q&A present, call date 2025-10-29 maps to 2025 Q3); previous status unavailable_online |
| CHRW 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9252 words, opening and Q&A present, call date 2026-01-28 maps to 2025 Q4); previous status unavailable_online |
| CHRW 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8880 words, opening and Q&A present, call date 2026-04-29 maps to 2026 Q1); previous status unavailable_online |
| CHRW 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10305 words, opening and Q&A present, call date 2026-07-29 maps to 2026 Q2); previous status unavailable_online |
| CL 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10077 words, opening and Q&A present, call date 2022-01-28 maps to 2021 Q4); previous status unavailable_online |
| CL 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9277 words, opening and Q&A present, call date 2022-04-29 maps to 2022 Q1); previous status unavailable_online |
| CL 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7342 words, opening and Q&A present, call date 2022-07-29 maps to 2022 Q2); previous status unavailable_online |
| CL 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8157 words, opening and Q&A present, call date 2022-10-28 maps to 2022 Q3); previous status unavailable_online |
| CL 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (11533 words, opening and Q&A present, call date 2023-01-27 maps to 2022 Q4); previous status unavailable_online |
| CL 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9436 words, opening and Q&A present, call date 2023-04-28 maps to 2023 Q1); previous status unavailable_online |
| CL 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7316 words, opening and Q&A present, call date 2023-07-28 maps to 2023 Q2); previous status unavailable_online |
| CL 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6388 words, opening and Q&A present, call date 2023-10-27 maps to 2023 Q3); previous status unavailable_online |
| CL 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8191 words, opening and Q&A present, call date 2024-01-26 maps to 2023 Q4); previous status unavailable_online |
| CL 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6997 words, opening and Q&A present, call date 2024-04-26 maps to 2024 Q1); previous status unavailable_online |
| CL 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7488 words, opening and Q&A present, call date 2024-07-26 maps to 2024 Q2); previous status unavailable_online |
| CL 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8475 words, opening and Q&A present, call date 2024-10-25 maps to 2024 Q3); previous status unavailable_online |
| CL 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10769 words, opening and Q&A present, call date 2025-01-31 maps to 2024 Q4); previous status unavailable_online |
| CL 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10672 words, opening and Q&A present, call date 2025-04-25 maps to 2025 Q1); previous status unavailable_online |
| CL 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8127 words, opening and Q&A present, call date 2025-08-01 maps to 2025 Q2); previous status unavailable_online |
| CL 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9345 words, opening and Q&A present, call date 2025-10-31 maps to 2025 Q3); previous status unavailable_online |
| CL 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8994 words, opening and Q&A present, call date 2026-01-30 maps to 2025 Q4); previous status unavailable_online |
| CL 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (6181 words, opening and Q&A present, call date 2026-05-01 maps to 2026 Q1); previous status unavailable_online |
| CL 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9863 words, opening and Q&A present, call date 2026-07-31 maps to 2026 Q2); previous status unavailable_online |
| CMG 2021 Q4 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10220 words, opening and Q&A present, call date 2022-02-08 maps to 2021 Q4); previous status audio_available |
| CMG 2022 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9952 words, opening and Q&A present, call date 2022-04-26 maps to 2022 Q1); previous status audio_available |
| CMG 2022 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9655 words, opening and Q&A present, call date 2022-07-26 maps to 2022 Q2); previous status audio_available |
| CMG 2022 Q3 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10427 words, opening and Q&A present, call date 2022-10-25 maps to 2022 Q3); previous status audio_available |
| CMG 2022 Q4 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10178 words, opening and Q&A present, call date 2023-02-07 maps to 2022 Q4); previous status audio_available |
| CMG 2023 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10690 words, opening and Q&A present, call date 2023-04-25 maps to 2023 Q1); previous status audio_available |
| CMG 2023 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10504 words, opening and Q&A present, call date 2023-07-26 maps to 2023 Q2); previous status audio_available |
| CMG 2023 Q3 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10212 words, opening and Q&A present, call date 2023-10-27 maps to 2023 Q3); previous status audio_available |
| CMG 2023 Q4 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10573 words, opening and Q&A present, call date 2024-02-06 maps to 2023 Q4); previous status audio_available |
| CMG 2024 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9752 words, opening and Q&A present, call date 2024-04-24 maps to 2024 Q1); previous status audio_available |
| CMG 2024 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10544 words, opening and Q&A present, call date 2024-07-24 maps to 2024 Q2); previous status audio_available |
| CMG 2025 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9901 words, opening and Q&A present, call date 2025-04-23 maps to 2025 Q1); previous status audio_available |
| CMG 2025 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10500 words, opening and Q&A present, call date 2025-07-23 maps to 2025 Q2); previous status audio_available |
| CMG 2025 Q3 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9329 words, opening and Q&A present, call date 2025-10-29 maps to 2025 Q3); previous status audio_available |
| CMG 2025 Q4 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9936 words, opening and Q&A present, call date 2026-02-03 maps to 2025 Q4); previous status audio_available |
| CMG 2026 Q1 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10091 words, opening and Q&A present, call date 2026-04-29 maps to 2026 Q1); previous status audio_available |
| CMG 2026 Q2 | recovery-3 | audio_available | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (10164 words, opening and Q&A present, call date 2026-07-29 maps to 2026 Q2); previous status audio_available |
| CMI 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5643 words, opening and Q&A present, call date 2022-02-03 maps to 2021 Q4); previous status unavailable_online |
| CMI 2021 Q4 | recovery-3-fix | new_complete | new_complete | wrong company: ROIC page carries the Meritor Inc. Q1 FY2022 call, not Cummins; file quarantined, status restored |
| CMI 2021 Q4 | recovery-5 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9774 words, opening and Q&A present, call date 2022-02-03 maps to 2021 Q4); previous status quarantined |
| CMI 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at StockAnalysis.com (Quartr data) (9755 words, opening and Q&A present, call date 2022-05-03 maps to 2022 Q1); previous status unavailable_online |
| CMI 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8443 words, opening and Q&A present, call date 2022-08-02 maps to 2022 Q2); previous status unavailable_online |
| CMI 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8772 words, opening and Q&A present, call date 2022-11-03 maps to 2022 Q3); previous status unavailable_online |
| CMI 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8517 words, opening and Q&A present, call date 2023-02-06 maps to 2022 Q4); previous status unavailable_online |
| CMI 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8577 words, opening and Q&A present, call date 2023-05-02 maps to 2023 Q1); previous status unavailable_online |
| CMI 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8696 words, opening and Q&A present, call date 2023-08-03 maps to 2023 Q2); previous status unavailable_online |
| CMI 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8670 words, opening and Q&A present, call date 2023-11-02 maps to 2023 Q3); previous status unavailable_online |
| CMI 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8583 words, opening and Q&A present, call date 2024-02-06 maps to 2023 Q4); previous status unavailable_online |
| CMI 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7682 words, opening and Q&A present, call date 2024-05-02 maps to 2024 Q1); previous status unavailable_online |
| CMI 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7534 words, opening and Q&A present, call date 2024-08-01 maps to 2024 Q2); previous status unavailable_online |
| CMI 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8472 words, opening and Q&A present, call date 2024-11-05 maps to 2024 Q3); previous status unavailable_online |
| CMI 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8451 words, opening and Q&A present, call date 2025-02-04 maps to 2024 Q4); previous status unavailable_online |
| CMI 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8684 words, opening and Q&A present, call date 2025-05-05 maps to 2025 Q1); previous status unavailable_online |
| CMI 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8578 words, opening and Q&A present, call date 2025-08-05 maps to 2025 Q2); previous status unavailable_online |
| CMI 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9181 words, opening and Q&A present, call date 2025-11-06 maps to 2025 Q3); previous status unavailable_online |
| CMI 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8766 words, opening and Q&A present, call date 2026-02-05 maps to 2025 Q4); previous status unavailable_online |
| CMI 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8612 words, opening and Q&A present, call date 2026-05-05 maps to 2026 Q1); previous status unavailable_online |
| CMI 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8187 words, opening and Q&A present, call date 2026-08-04 maps to 2026 Q2); previous status unavailable_online |
| CNP 2021 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7852 words, opening and Q&A present, call date 2022-02-22 maps to 2021 Q4); previous status unavailable_online |
| CNP 2022 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8591 words, opening and Q&A present, call date 2022-05-03 maps to 2022 Q1); previous status unavailable_online |
| CNP 2022 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9081 words, opening and Q&A present, call date 2022-08-02 maps to 2022 Q2); previous status unavailable_online |
| CNP 2022 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8148 words, opening and Q&A present, call date 2022-11-01 maps to 2022 Q3); previous status unavailable_online |
| CNP 2022 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7377 words, opening and Q&A present, call date 2023-02-17 maps to 2022 Q4); previous status unavailable_online |
| CNP 2023 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (5742 words, opening and Q&A present, call date 2023-04-27 maps to 2023 Q1); previous status unavailable_online |
| CNP 2023 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9013 words, opening and Q&A present, call date 2023-07-27 maps to 2023 Q2); previous status unavailable_online |
| CNP 2023 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8920 words, opening and Q&A present, call date 2023-10-26 maps to 2023 Q3); previous status unavailable_online |
| CNP 2023 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9283 words, opening and Q&A present, call date 2024-02-20 maps to 2023 Q4); previous status unavailable_online |
| CNP 2024 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8223 words, opening and Q&A present, call date 2024-04-30 maps to 2024 Q1); previous status unavailable_online |
| CNP 2024 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7136 words, opening and Q&A present, call date 2024-07-30 maps to 2024 Q2); previous status unavailable_online |
| CNP 2024 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8113 words, opening and Q&A present, call date 2024-10-28 maps to 2024 Q3); previous status unavailable_online |
| CNP 2024 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9580 words, opening and Q&A present, call date 2025-02-20 maps to 2024 Q4); previous status unavailable_online |
| CNP 2025 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (9257 words, opening and Q&A present, call date 2025-04-24 maps to 2025 Q1); previous status unavailable_online |
| CNP 2025 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (8482 words, opening and Q&A present, call date 2025-07-24 maps to 2025 Q2); previous status unavailable_online |
| CNP 2025 Q3 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (4919 words, opening and Q&A present, call date 2025-10-23 maps to 2025 Q3); previous status unavailable_online |
| CNP 2025 Q4 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7365 words, opening and Q&A present, call date 2026-02-19 maps to 2025 Q4); previous status unavailable_online |
| CNP 2026 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7097 words, opening and Q&A present, call date 2026-04-23 maps to 2026 Q1); previous status unavailable_online |
| CNP 2026 Q2 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7774 words, opening and Q&A present, call date 2026-07-28 maps to 2026 Q2); previous status unavailable_online |
| COHR 2021 Q1 | recovery-3 | unavailable_online | new_complete | sweep found a complete transcript at ROIC AI (roic.ai) (7377 words, opening and Q&A present, call date 2021-05-06 maps to 2021 Q1); previous status unavailable_online |
| ... | | | | 1470 more rows in the results logs |

Out-of-window log rows ignored: CAT 2026Q3 (plus ARES and LYB rows without a quarter, which are site notes).

## Encoding decisions

`encoding_repair.py` logged 1016 files in `sp493/coverage/encoding_repair_log.csv`: the 454 files `mojibake_scan.py` flags (>= 3 markers), 513 with 1-2 markers and 49 official PDF-extracted files that contain single cp1252 bytes.

Evidence: the cached MarketBeat pages for ALL 2024 Q2 and 2025 Q1 (`cache/tmp_all/mbpages2/`) contain the same mojibake sequences as the saved files, so the fault is in the published page, and the raw files faithfully copy it. Raw files were therefore left byte-identical. The repair is a separate, reproducible copy: every well-formed UTF-8-as-cp1252 sequence is decoded back (two passes where text was encoded twice). A copy is accepted only if no marker remains and the file's ASCII text is unchanged, so no word changes.

| Decision | Files in scan set | All logged files |
|---|---|---|
| repaired_copy | 449 | 1004 |
| requires_review | 5 | 12 |

`requires_review` files (a byte already lost as U+FFFD, or a no-break space collapsed to a space, so the original character is uncertain):

- AWK_2022_Q3_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- HAL_2025_Q2_secondary_verbatim.md: 6 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- HAL_2026_Q1_secondary_verbatim.md: 6 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- HAS_2025_Q2_secondary_verbatim.md: 16 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- NCLH_2026_Q1_secondary_verbatim.md: 2 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- NRG_2023_Q4_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- ntrs_2025_Q1_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- PEG_2022_Q2_secondary_verbatim.md: 2 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- RVTY_2024_Q3_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- STZ_FY25_Q4_secondary_verbatim.md: 2 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- tmus_2026_Q1_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty
- TWLO_2025_Q1_secondary_verbatim.md: 1 marker(s) remain after deterministic decoding (U+FFFD in body: 0): a byte of the original sequence is missing (e.g. 'â€' + 'â€' for a dash) or a no-break space was saved as a plain space ('vis-Ã -vis'), so the original character cannot be recovered with certainty

Among canonical complete transcripts: 984 have a repaired copy (still canonical; the ledger column `encoding_repaired_file` points to it). Encoding-`requires_review` files are never canonical, except 2 read by hand and accepted because only punctuation or accented letters are affected (PEG_2022_Q2_secondary_verbatim.md: 2 encoding markers left (curly apostrophes, ellipses and 'Ørsted' shown as mojibake); words intact; RVTY_2024_Q3_secondary_verbatim.md: 1 encoding marker left ('vis-à-vis' shown as mojibake); words intact).

Judgment call to confirm: only the 2 ALL files could be compared with cached source bytes. For the other repaired files, the evidence is that the decoding is unambiguous and leaves the ASCII text unchanged. They stay counted as complete. If source-byte confirmation is required for every file, the affected slots are the complete rows with `encoding_status = repaired_copy`, and they would move to `requires_review` until the source pages are re-downloaded.

## Other checks

- Ledger rows: 10,846, one per (ticker, year, quarter); every eligible row has a coverage status.
- Every complete row's canonical file exists, is outside `quarantine/`, does not match any quarantined file's hash, and is not a rejected file. No file is canonical for two slots.
- Same call date on two complete slots of one firm: 0 (none).
- Raw files on disk: 7,116. Files no results row names: 23 before this reconciliation (VRSN x16, AMCR x6, TEL FY23 Q2 partial script); 167 after it (GIS_FY23_Q3_official_text.md, GIS_FY25_Q4_official_text.md, GIS_FY26_Q1_official_text.md, GIS_FY26_Q2_official_text.md, GIS_FY26_Q3_official_text.md, GIS_FY26_Q4_official_text.md, INTU_FY22_Q2_official_text.md, INTU_FY22_Q3_official_text.md, INTU_FY22_Q4_official_text.md, INTU_FY25_Q3_official_text.md, INTU_FY25_Q4_official_text.md, INTU_FY26_Q1_official_text.md, INTU_FY26_Q2_official_text.md, INTU_FY26_Q3_official_text.md, INTU_FY26_Q4_official_text.md, MAA_2021_Q4_4Q21_official_text.md, MAA_2022_Q1_1Q22_official_text.md, MAA_2022_Q2_2Q22_official_text.md, MAA_2022_Q3_3Q22_official_text.md, MAA_2022_Q4_4Q22_official_text.md, MAA_2023_Q1_1Q23_official_text.md, MAA_2023_Q2_2Q23_official_text.md, MAA_2023_Q3_3Q23_official_text.md, MAA_2023_Q4_4Q23_official_text.md, MAA_2024_Q2_2Q24_official_text.md, MAA_2024_Q3_3Q24_official_text.md, MAA_2024_Q4_4Q24_official_text.md, MAA_2025_Q1_1Q25_official_text.md, MAA_2025_Q2_2Q25_official_text.md, MAA_2025_Q3_3Q25_official_text.md, MAA_2025_Q4_4Q25_official_text.md, MAA_2026_Q1_1Q26_official_text.md, MAA_2026_Q2_2Q26_official_text.md, Q_2025_Q3_business_update_official_text.md, Q_2025_Q4_official_text.md, Q_2026_Q1_official_text.md, Q_2026_Q2_official_text.md, SJM_FY23_Q2_official_text.md, SJM_FY23_Q3_official_text.md, SJM_FY23_Q4_official_text.md, SJM_FY24_Q1_official_text.md, SJM_FY24_Q2_official_text.md, SJM_FY24_Q3_official_text.md, SJM_FY24_Q4_official_text.md, SJM_FY25_Q1_official_text.md, SJM_FY25_Q2_official_text.md, SJM_FY25_Q3_official_text.md, SJM_FY25_Q4_official_text.md, SJM_FY26_Q1_official_text.md, SJM_FY26_Q2_official_text.md, SJM_FY26_Q3_official_text.md, SJM_FY26_Q4_official_text.md, SJM_FY27_Q1_official_text.md, TEL_FY23_Q2_official_text.md, TRMB_2022_Q3_official_text.md, TRMB_2022_Q4_official_text.md, TRMB_2023_Q1_official_text.md, TRMB_2023_Q2_official_text.md, TRMB_2024_Q1_official_text.md, TRMB_2024_Q2_official_text.md, TRMB_2024_Q3_official_text.md, TRMB_2024_Q4_official_text.md, TRMB_2025_Q2_official_text.md, TRMB_2025_Q4_official_text.md, TRMB_2026_Q1_official_text.md, TRMB_2026_Q2_official_text.md, AMCR_FY25_Q2_secondary_verbatim.md, AMCR_FY25_Q3_secondary_verbatim.md, AMCR_FY26_Q1_secondary_verbatim.md, AMCR_FY26_Q3_secondary_verbatim.md, AMGN_2025_Q1_secondary_verbatim.md, AMGN_2025_Q3_secondary_verbatim.md, AMGN_2025_Q4_secondary_verbatim.md, AMGN_2026_Q1_secondary_verbatim.md, AMGN_2026_Q2_secondary_verbatim.md, AWK_2022_Q3_secondary_verbatim.md, BAX_2024_Q4_secondary_verbatim.md, BMY_2023_Q1_secondary_verbatim.md, BMY_2025_Q1_secondary_verbatim.md, BMY_2025_Q2_secondary_verbatim.md, BMY_2025_Q3_secondary_verbatim.md, BMY_2025_Q4_secondary_verbatim.md, BMY_2026_Q1_secondary_verbatim.md, BMY_2026_Q2_secondary_verbatim.md, CPRT_FY26_Q4_secondary_verbatim.md, DHR_2021_Q4_secondary_verbatim.md, DHR_2022_Q1_secondary_verbatim.md, DHR_2022_Q2_secondary_verbatim.md, DHR_2022_Q3_secondary_verbatim.md, DHR_2022_Q4_secondary_verbatim.md, DHR_2023_Q1_secondary_verbatim.md, DHR_2023_Q2_secondary_verbatim.md, DHR_2023_Q3_secondary_verbatim.md, DHR_2023_Q4_secondary_verbatim.md, DHR_2024_Q1_secondary_verbatim.md, DHR_2024_Q2_secondary_verbatim.md, DHR_2024_Q3_secondary_verbatim.md, DHR_2024_Q4_secondary_verbatim.md, DHR_2025_Q1_secondary_verbatim.md, DHR_2025_Q2_secondary_verbatim.md, DHR_2025_Q3_secondary_verbatim.md, DHR_2025_Q4_secondary_verbatim.md, DHR_2026_Q1_secondary_verbatim.md, DHR_2026_Q2_secondary_verbatim.md, FSLR_2025_Q1_secondary_verbatim.md, FSLR_2025_Q4_secondary_verbatim.md, GS_2026_Q2_secondary_verbatim.md, HAL_2025_Q2_secondary_verbatim.md, HAL_2026_Q1_secondary_verbatim.md, HAS_2025_Q2_secondary_verbatim.md, HSY_2021_Q4_prepared_secondary_verbatim.md, HSY_2022_Q1_prepared_secondary_verbatim.md, HSY_2022_Q2_prepared_secondary_verbatim.md, HSY_2022_Q3_prepared_secondary_verbatim.md, HSY_2022_Q4_prepared_secondary_verbatim.md, HSY_2023_Q1_prepared_secondary_verbatim.md, HSY_2023_Q2_prepared_secondary_verbatim.md, HSY_2023_Q3_prepared_secondary_verbatim.md, HSY_2023_Q4_prepared_secondary_verbatim.md, HSY_2024_Q1_prepared_secondary_verbatim.md, HSY_2024_Q2_prepared_secondary_verbatim.md, HSY_2024_Q3_prepared_secondary_verbatim.md, HSY_2024_Q4_prepared_secondary_verbatim.md, HSY_2025_Q1_qa_secondary_verbatim.md, HSY_2025_Q2_prepared_secondary_verbatim.md, HSY_2025_Q3_prepared_secondary_verbatim.md, HSY_2025_Q4_prepared_secondary_verbatim.md, IRM_2025_Q1_secondary_verbatim.md, MKC_FY22_Q1_secondary_verbatim.md, MKC_FY23_Q1_secondary_verbatim.md, MKC_FY24_Q1_secondary_verbatim.md, MKC_FY25_Q1_secondary_verbatim.md, MKC_FY25_Q2_secondary_verbatim.md, MKC_FY25_Q3_secondary_verbatim.md, MKC_FY25_Q4_secondary_verbatim.md, MKC_FY26_Q1_secondary_verbatim.md, MKC_FY26_Q2_secondary_verbatim.md, NCLH_2026_Q1_secondary_verbatim.md, NRG_2023_Q4_secondary_verbatim.md, ntrs_2025_Q1_secondary_verbatim.md, SLB_2025_Q3_secondary_verbatim.md, SNA_2025_Q1_secondary_verbatim.md, SNA_2025_Q1_secondary_verbatim_roic.md, STT_2024_Q4_secondary_verbatim.md, STZ_FY25_Q4_secondary_verbatim.md, SYK_2021_Q4_secondary_verbatim.md, SYK_2022_Q1_secondary_verbatim.md, SYK_2022_Q2_secondary_verbatim.md, SYK_2022_Q3_secondary_verbatim.md, SYK_2022_Q4_secondary_verbatim.md, SYK_2023_Q1_secondary_verbatim.md, SYK_2023_Q2_secondary_verbatim.md, SYK_2023_Q3_secondary_verbatim.md, SYK_2023_Q4_secondary_verbatim.md, SYK_2024_Q1_secondary_verbatim.md, SYK_2024_Q2_secondary_verbatim.md, SYK_2024_Q3_secondary_verbatim.md, SYK_2024_Q4_secondary_verbatim.md, SYK_2025_Q1_secondary_verbatim.md, SYK_2025_Q2_secondary_verbatim.md, SYK_2025_Q3_secondary_verbatim.md, SYK_2025_Q4_secondary_verbatim.md, SYK_2026_Q1_secondary_verbatim.md, SYK_2026_Q2_secondary_verbatim.md, tmus_2026_Q1_secondary_verbatim.md, TWLO_2025_Q1_secondary_verbatim.md, ULTA_FY26_Q1_secondary_verbatim.md), all alternates. Each is classified in `integrity_dispositions.csv`.
- Fool Tier A files whose own header names a different call than their slot: 3 (BEN 2021 Q2, JCI 2021 Q2, PH 2021 Q3). The 2021 Q1-Q3 pull named files by Fool's fiscal label, and Fool mislabelled these pages, so each was overwritten by the 2021 Q1 call with the same label. The slots are `requires_review` with the Fool URL to re-download.
- Results logs: 493 for 493 firms (VRSN now included).

## Validator output (rerun after the corrections)

### verify_claims

```
$ python sp493/full_coverage/verify_claims.py  (exit 0)
6934 new_complete rows; 0 with a missing file; 0 pointing into quarantine
493 results logs for 493 firms; firms without a log: []
```

### integrity_check

```
ondary_verbatim/ccl/CCL_FY26_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cohr/COHR_FY22_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cohr/COHR_FY22_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cohr/COHR_FY22_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cost/COST_FY21_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/cost/COST_FY21_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/irm/IRM_2025_Q1_secondary_verbatim.md', 'no call opening in first 1,500 characters (text may start mid-call or at Q&A)') -> truncated_start (partial material; slot partial_only (fix_screen_defects.py))
   ('sp493/full_coverage/raw/secondary_verbatim/ldos/LDOS_2025_Q2_secondary_verbatim.md', 'no call opening in first 1,500 characters (text may start mid-call or at Q&A)') -> false_positive_opening_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mchp/MCHP_FY23_Q2_secondary_verbatim.md', 'no call opening in first 1,500 characters (text may start mid-call or at Q&A)') -> truncated_start (partial material; slot partial_only (recover_phase1.py))
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2023_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2023_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2024_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2025_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2025_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2025_Q4_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2026_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2026_Q2_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/mpwr/MPWR_2024_Q3_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (valid transcript; no change)
   ('sp493/full_coverage/raw/secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim.md', 'company name absent from first 6,000 characters') -> false_positive_name_check (partial source; slot partial_only (as logged))
   ('sp493/full_coverage/raw/secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim.md', 'no call opening in first 1,500 characters (text may start mid-call or at Q&A)') -> false_positive_name_check (partial source; slot partial_only (as logged))
   ('sp493/full_coverage/raw/secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim_roic.md', 'company name absent from first 6,000 characters') -> truncated_start (partial material; slot partial_only (fix_screen_defects.py))
   ('sp493/full_coverage/raw/secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim_roic.md', 'no call opening in first 1,500 characters (text may start mid-call or at Q&A)') -> truncated_start (partial material; slot partial_only (fix_screen_defects.py))
unreviewed suspects 0
duplicate bodies []
credential hits in raw files []
5696 ('new_complete', 'secondary_verbatim')
1193 ('new_complete', 'official_verbatim')
207 ('pre_ipo', 'none')
164 ('unavailable_online', 'none')
45 ('new_complete', 'official_machine_transcript')
10 ('requires_review', 'none')
7 ('partial_only', 'partial')
4 ('audio_available', 'none')
```

### mojibake_scan

```
$ python sp493/full_coverage/mojibake_scan.py  (exit 0)
files with mojibake (>=3 hits): 454 {'secondary_verbatim': 454}
firms: {'afl': 19, 'nem': 18, 'ffiv': 16, 'incy': 15, 'mdlz': 15, 'mco': 11, 'efx': 9, 'kdp': 9, 'chd': 8, 'sw': 7, 'ups': 7, 'so': 7, 'tmus': 6, 'sbac': 6, 'mcd': 6, 'ntrs': 6, 'ndaq': 6, 'ldos': 6, 'lulu': 6, 'nxpi': 5, 'ulta': 5, 'stld': 5, 'phm': 5, 'bxp': 5, 'payx': 5}
139 sp493/full_coverage/raw/secondary_verbatim/kdp/KDP_2023_Q1_secondary_verbatim.md
132 sp493/full_coverage/raw/secondary_verbatim/tdg/TDG_FY25_Q2_secondary_verbatim.md
94 sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q1_secondary_verbatim.md
89 sp493/full_coverage/raw/secondary_verbatim/ffiv/FFIV_FY25_Q1_secondary_verbatim.md
88 sp493/full_coverage/raw/secondary_verbatim/mdlz/MDLZ_2022_Q3_secondary_verbatim.md
flagged files with a decision in sp493/coverage/encoding_repair_log.csv 454 of 454 -> {'repaired_copy': 449, 'requires_review': 5}
```

### tests

```
$ python -m unittest discover -s tests  (exit 0)
............/Users/tanush_appapogu/ai-washing-research/sp493/validation/score.py:47: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/bn/317gtnxs5zxb0zjlv1r10_v00000gn/T/tmp6go0kr30/labels.csv' mode='r' encoding='utf-8'>
  for r in csv.DictReader(open(p, encoding="utf-8")):
ResourceWarning: Enable tracemalloc to get the object allocation traceback
/Users/tanush_appapogu/ai-washing-research/tests/test_validation_score.py:44: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/bn/317gtnxs5zxb0zjlv1r10_v00000gn/T/tmp6go0kr30/key.csv' mode='r' encoding='UTF-8'>
  rows = score.score(list(csv.DictReader(open(self.key))), gold)
ResourceWarning: Enable tracemalloc to get the object allocation traceback
..
----------------------------------------------------------------------
Ran 14 tests in 1.066s

OK
```

## Limitations

- Secondary transcripts (MarketBeat/Quartr, ROIC and others) are checked against the call date and fiscal label, not against audio. A few begin after the operator's opening (DASH 2024 Q1 and 2025 Q2, FAST 2025 Q3; noted per row), and VRTX 2026 Q1 is a machine-generated publisher transcript.
- `raw/secondary_verbatim/`, `raw_encoding_repaired/` and `quarantine/` are local only (git-excluded, terms of the source sites); the ledger points to them by path. Official IR texts and Fool files are in the repository.
- Search dates are the date each firm's results log was first committed; the logs carry no per-search timestamps.
- The VRSN log was rebuilt from file headers, so it records sources found but not the searches tried.
- No new collection was run during this reconciliation. Gated or terms-restricted sources (Seeking Alpha, GuruFocus, Insider Monkey, stockanalysis.com and others named in the logs) were not used, so many `unavailable_online` slots likely have a transcript behind a subscription.
- Fool Tier A files were taken as audited by the earlier half-1/half-2 completeness audits and not re-scanned for encoding here.
- The test suite needed `numpy` (declared in `requirements.txt`), which was installed into `.venv`; the `statsmodels` test is skipped because that optional package is not installed.
