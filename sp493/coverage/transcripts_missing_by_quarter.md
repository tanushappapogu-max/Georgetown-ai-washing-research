# S&P 493 earnings-call transcripts: missing by quarter (2021 Q1 - 2026 Q2)

Built 2026-11-04 by `sp493/full_coverage/build_final_ledger.py` from `sp493/coverage/full_transcript_coverage.csv`.

## Method and source hierarchy

Expected panel: the 493 firms in `sp493/universe.csv` x 22 calendar quarters (2021 Q1 - 2026 Q2) = 10,846 slots. A slot is the firm's main quarterly results call whose fiscal quarter maps to that calendar quarter (mapping as recorded by the Fool pull and the agent logs, which used the call date and fiscal year-end).

Eligibility: `pre_ipo` / `not_yet_public` for quarters before a firm's first reported quarter as a listed company (listing evidence in the results-log headers and `first_public_evidence.csv`); `not_applicable` where the company holds no earnings call (Berkshire Hathaway, NVR, Expeditors; Vivmark Residential 2026 Q2). Ineligible slots are never called missing.

One canonical transcript per eligible slot, in this order: (1) official company transcript text; (2) official captions or official machine transcript; (3) complete public secondary verbatim transcript (existing Motley Fool Tier A first, then MarketBeat/Quartr, ROIC and similar); (4) none. Fool Tier B (LLM-layout) pages, summaries and excerpts never count as complete. Other copies of the same call are kept as alternates, not counted twice.

**"Missing" means no complete, publicly accessible transcript was found after the documented search** (official IR site and feeds, SEC 8-K exhibits, web search, then public secondary sites whose terms allow access). Sources behind logins, paywalls or terms that forbid automated access were not used. Full search text for every slot below is in `sp493/coverage/transcript_source_search_log.csv`.

Groups: **Needs manual obtainment** (`unavailable_online`, `needs_manual_obtainment`), **Partial only**, **Audio available** (official audio, no text), **Requires review** (`requires_review`, `quarantined`: defective, contaminated, encoding-damaged or quarantined candidate files, or unclear completeness/period mapping).

## Totals by quarter

| Quarter | Eligible | Complete | Partial | Audio | Review | Manual | Pre-IPO / not yet public | No call held |
|---|---|---|---|---|---|---|---|---|
| 2021 Q1 | 472 | 470 | 1 | 0 | 0 | 1 | 16 | 5 |
| 2021 Q2 | 473 | 473 | 0 | 0 | 0 | 0 | 15 | 5 |
| 2021 Q3 | 473 | 472 | 0 | 0 | 0 | 1 | 15 | 5 |
| 2021 Q4 | 473 | 470 | 1 | 0 | 0 | 2 | 15 | 5 |
| 2022 Q1 | 474 | 473 | 1 | 0 | 0 | 0 | 14 | 5 |
| 2022 Q2 | 474 | 473 | 0 | 0 | 0 | 1 | 14 | 5 |
| 2022 Q3 | 474 | 472 | 1 | 0 | 0 | 1 | 14 | 5 |
| 2022 Q4 | 475 | 473 | 0 | 0 | 0 | 2 | 13 | 5 |
| 2023 Q1 | 476 | 475 | 0 | 0 | 0 | 1 | 13 | 4 |
| 2023 Q2 | 477 | 475 | 0 | 0 | 1 | 1 | 12 | 4 |
| 2023 Q3 | 479 | 477 | 0 | 0 | 1 | 1 | 10 | 4 |
| 2023 Q4 | 479 | 479 | 0 | 0 | 0 | 0 | 10 | 4 |
| 2024 Q1 | 481 | 481 | 0 | 0 | 0 | 0 | 7 | 5 |
| 2024 Q2 | 483 | 483 | 0 | 0 | 0 | 0 | 6 | 4 |
| 2024 Q3 | 483 | 483 | 0 | 0 | 0 | 0 | 6 | 4 |
| 2024 Q4 | 483 | 482 | 0 | 0 | 0 | 1 | 6 | 4 |
| 2025 Q1 | 484 | 484 | 0 | 0 | 0 | 0 | 5 | 4 |
| 2025 Q2 | 483 | 483 | 0 | 0 | 0 | 0 | 5 | 5 |
| 2025 Q3 | 486 | 485 | 0 | 0 | 0 | 1 | 3 | 4 |
| 2025 Q4 | 485 | 482 | 1 | 0 | 0 | 2 | 3 | 5 |
| 2026 Q1 | 485 | 482 | 1 | 0 | 0 | 2 | 3 | 5 |
| 2026 Q2 | 484 | 482 | 1 | 0 | 0 | 1 | 2 | 7 |
| **All** | 10536 | 10509 | 7 | 0 | 2 | 18 | 207 | 103 |

## 2021 Q1

Eligible 472 · complete 470 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 16 · no call held 5

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| VST | Vistra Corp . | 2021_Q1 | unknown | unavailable_online | WebSearch 'Vistra Q1 2021 earnings call transcript May 2021': GuruFocus index lists Q4'21 (Feb 25 2022) and Q2'21 (Aug 5 2021) plus a 'Business Update Call' Apr 26 2021 but no May 2021 earnings call / roic.ai transcript list for VST has 2021 entries only for Q2, Q3, Q4 (no Q1 2021) / investor.vistracorp.com events archive page does not list a Q1 2021 call (shows 2024Q3 onward) / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/VST/transcripts HTTP 200: 37 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/VST/earnings/ HTTP 200: 19 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/VST/transcripts HTTP 200: 37 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/VST/earnings/ HTTP 200: 19 report links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/vst/transcripts/ HTTP 200: 50 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/VST/transcripts HTTP 200: 37 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/vst/transcripts/ HTTP 200: 50 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/VST/earnings/ HTTP 200: 19 report links / 2026-11-10 recovery-5 ROIC listing (VST): https://www.roic.ai/quote/VST/transcripts HTTP 200: 38 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/vst/transcripts/ HTTP 200: 52 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/VST/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/VST/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/VST/transcripts; https://www.marketbeat.com/stocks/NYSE/VST/earnings/; https://stockanalysis.com/stocks/vst/transcripts/; https://www.marketbeat.com/stocks/NASDAQ/VST/earnings/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched |

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| ERIE | Erie Indemnity | 2021_Q1 | 2021-04-30 | partial_only | web search 'Erie Indemnity Q1 2021 earnings call transcript': only gurufocus (paywalled/truncated) and allmind.ai (partial/garbled) found / stockanalysis.com/stocks/erie/transcripts/ index starts at Q3 2021 / erieinsurance.com IR URL guess returned 404; not located / 2026-11-05 https://www.roic.ai/quote/ERIE/transcripts/2021-year/1-quarter: HTTP 200, ROIC text begins '[Call Starts Abruptly]' mid-introduction (1,657 words); the opening of the recorded discussion is missing / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/ERIE/transcripts HTTP 200: 69 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/ERIE/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/ERIE/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/erie/transcripts/ HTTP 200: 42 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/ERIE/transcripts HTTP 200: 69 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/erie/transcripts/ HTTP 200: 42 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/ERIE/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/ERIE/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (ERIE): https://www.roic.ai/quote/ERIE/transcripts HTTP 200: 69 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/erie/transcripts/ HTTP 200: 42 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/ERIE/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/ERIE/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/ERIE/transcripts/2021-year/1-quarter; https://www.roic.ai/quote/ERIE/transcripts; https://www.marketbeat.com/stocks/NYSE/ERIE/earnings/; https://www.marketbeat.com/stocks/NASDAQ/ERIE/earnings/; https://stockanalysis.com/stocks/erie/transcripts/; https://www.gurufocus.com/stock/ERIE/transcripts/2195680 | only partial material found: 2026-11-05 https://www.roic.ai/quote/ERIE/transcripts/2021-year/1-quarter: HTTP 200, ROIC text begins '[Call Starts Abruptly]' mid-introduction (1,657 words); the opening of the recorded discussion is missing |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (21)

BRK.B (not_applicable), CEG (pre_ipo), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), HOOD (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2021 Q2

Eligible 473 · complete 473 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 15 · no call held 5

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (20)

BRK.B (not_applicable), CEG (pre_ipo), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2021 Q3

Eligible 473 · complete 472 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 15 · no call held 5

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2021_Q3 | 2021-11-23 | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (20)

BRK.B (not_applicable), CEG (pre_ipo), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2021 Q4

Eligible 473 · complete 470 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 2 · pre-IPO/not yet public 15 · no call held 5

### Needs manual obtainment (2)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| EXC | Exelon | 2021_Q4 | unknown | unavailable_online | investors.exeloncorp.com: HTTP 403 to scripted fetch; exeloncorp.com/investor-relations/earnings: 404 / SEC submissions JSON: no 8-K Item 2.02 in recent list for Feb 2022 / marketbeat.com/earnings/reports/2022-2-7..2022-2-16-exelon-co-stock: no page (fallback listing page returned) / web search 'Exelon investor relations earnings conference call transcript': only Seeking Alpha, GuruFocus, Equibles, Quartr, MarketBeat; MarketBeat has no Q4 2021 page / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/EXC/transcripts HTTP 200: 81 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/exc/transcripts/ HTTP 200: 68 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/EXC/transcripts HTTP 200: 81 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/exc/transcripts/ HTTP 200: 68 quarterly links / 2026-11-10 recovery-5 ROIC listing (EXC): https://www.roic.ai/quote/EXC/transcripts HTTP 200: 81 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/exc/transcripts/ HTTP 200: 68 quarterly links | https://www.roic.ai/quote/EXC/transcripts; https://stockanalysis.com/stocks/exc/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 1 source(s) skipped as gated or terms-restricted |
| WMB | Williams Companies | 2021_Q4 | 2022-02-22 | unavailable_online | investor.williams.com robots.txt: User-agent * allows these paths, no Crawl-delay / investor.williams.com/financials/quarterly-earnings-and-annual-reports: earnings presentation, webcast and release links per quarter; no transcript links on this page / investor.williams.com/events-and-presentations, archived events filtered by year 2021-2026: each earnings event lists a 'Transcript' PDF from 1Q 2022 onward; 2021 earnings events list no transcript / No separate 4Q 2021 earnings call in the IR events archive: 4Q'21 results released 2022-02-21 (press release title: 'Williams Reports Record 4Q and Full-Year 2021 Results; Analyst Day Set for Feb. 22') / Official transcript exists for event 'Williams 2022 Analyst Day' (2022-02-22), PDF header 'EDITED TRANSCRIPT 2022 Analyst Day' (34,536 words); it reviews the fourth-quarter/full-year results but is an investor/analyst day, so not saved under the earnings-call-only rule; temp copy deleted / Decision needed: whether this Analyst Day (which took the place of the Q4 call) should count as the Q4 earnings call for this firm; if yes, the official PDF above can be saved as-is / WebSearch 'Williams Companies WMB Q4 2021 earnings call transcript February 2022': no separate Q4 call found (MarketBeat placeholder page, GuruFocus/Reportify only other quarters); Business Wire release confirms Analyst Day the next day / WebSearch 2026-11-05 'Williams fourth quarter 2021 results ... Analyst Day': https://www.businesswire.com/news/home/20220221005363/en / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-10 recovery-5 ROIC listing (WMB): https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links | https://www.businesswire.com/news/home/20220221005363/en; https://www.roic.ai/quote/WMB/transcripts; https://www.marketbeat.com/stocks/NYSE/WMB/earnings/; https://stockanalysis.com/stocks/wmb/transcripts/; https://investor.williams.com/static-files/af0d15bc-7b17-465c-89de-09116c3b00d7 | no complete, publicly accessible transcript found in the official IR and secondary sources searched |

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| KHC | Kraft Heinz | 2021_Q4 | 2022-02-16 | partial_only | Searched ir.kraftheinzcompany.com/news-events/events (event list lists Prepared Remarks and Q&A transcripts for 2026 events) / Fetched ir.kraftheinzcompany.com/financials/quarterly-results (transcript PDFs listed per quarter, 2021-2026) / robots.txt on ir.kraftheinzcompany.com allows all user agents / No Q&A transcript linked on quarterly-results page for this call; official audio is of prepared remarks only (not transcribed here) / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/KHC/transcripts HTTP 200: 0 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/KHC/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/khc/transcripts/ HTTP 200: 20 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/KHC/transcripts HTTP 200: 0 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/khc/transcripts/ HTTP 200: 20 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/KHC/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (KHC): https://www.roic.ai/quote/KHC/transcripts HTTP 200: 0 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/khc/transcripts/ HTTP 200: 20 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/KHC/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/KHC/transcripts; https://www.marketbeat.com/stocks/NYSE/KHC/earnings/; https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/; https://stockanalysis.com/stocks/khc/transcripts/; https://ir.kraftheinzcompany.com/media/document/2a8236bf-7a40-4436-9bc6-5156bff8589d/assets/991d1901-d1fa-496e-b569-335258699d5f.pdf; https://ir.kraftheinzcompany.com/media/document/bf283b7e-2932-49a2-a153-02fe983d0c14/assets/Kraft%20Heinz%20Fourth%20Quarter%202021%20Pre-recorded%20Management%20Discussion.mp3?disposition=inline | only partial material found: PARTIAL: only the pre-recorded Prepared Remarks PDF is published on the IR site; no Q&A transcript is linked for this call. Text extracted with pdftotext -layout, unmodified. |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (20)

BRK.B (not_applicable), CEG (pre_ipo), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2022 Q1

Eligible 474 · complete 473 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 14 · no call held 5

### Needs manual obtainment (0)

None.

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| KHC | Kraft Heinz | 2022_Q1 | 2022-04-27 | partial_only | Searched ir.kraftheinzcompany.com/news-events/events (event list lists Prepared Remarks and Q&A transcripts for 2026 events) / Fetched ir.kraftheinzcompany.com/financials/quarterly-results (transcript PDFs listed per quarter, 2021-2026) / robots.txt on ir.kraftheinzcompany.com allows all user agents / No Q&A transcript linked on quarterly-results page for this call; official audio is of prepared remarks only (not transcribed here) / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/KHC/transcripts HTTP 200: 0 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/KHC/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/khc/transcripts/ HTTP 200: 20 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/KHC/transcripts HTTP 200: 0 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/khc/transcripts/ HTTP 200: 20 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/KHC/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (KHC): https://www.roic.ai/quote/KHC/transcripts HTTP 200: 0 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/khc/transcripts/ HTTP 200: 20 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/KHC/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/KHC/transcripts; https://www.marketbeat.com/stocks/NYSE/KHC/earnings/; https://www.marketbeat.com/stocks/NASDAQ/KHC/earnings/; https://stockanalysis.com/stocks/khc/transcripts/; https://ir.kraftheinzcompany.com/media/document/ce42f371-bca0-408c-b07d-ced71187c329/assets/5aee119d-6932-40f8-a9e4-0b44acb03331.pdf; https://ir.kraftheinzcompany.com/media/document/2d21149b-eb6b-44a2-853a-61e10127df86/assets/Kraft%20Heinz%20First%20Quarter%202022%20Pre-recorded%20Management%20Discussion.mp3?disposition=inline | only partial material found: PARTIAL: only the pre-recorded Prepared Remarks PDF is published on the IR site; no Q&A transcript is linked for this call. Text extracted with pdftotext -layout, unmodified. |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (19)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2022 Q2

Eligible 474 · complete 473 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 14 · no call held 5

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2022_Q2 | 2022-08-25 | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (19)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2022 Q3

Eligible 474 · complete 472 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 14 · no call held 5

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2022_Q3 | unknown | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| MCHP | Microchip Technology | FY23_Q2 | 2022-11-03 | partial_only | ir.microchip.com ir-calendar, sitemap, presentations: no transcripts, only webcast registration links / web search 'Microchip MCHP earnings call transcript': found marketbeat, stockanalysis, seekingalpha, yahoo / fetched https://www.marketbeat.com/earnings/reports/2022-11-3-microchip-technology-incorporated-stock/ / 2026-11-04 https://www.roic.ai/quote/MCHP/transcripts/2023-year/2-quarter: HTTP 200, 16 turns, operator lines only [CORRECTED 2026-11-04: extractor bug; page has full text, 10,232 words, starting mid-CFO after "[Technical Difficulty]"] / notes: source begins mid-CFO remarks / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/MCHP/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/mchp/transcripts/ HTTP 200: 76 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/MCHP/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/mchp/transcripts/ HTTP 200: 76 quarterly links / 2026-11-10 recovery-5 ROIC listing (MCHP): https://www.roic.ai/quote/MCHP/transcripts HTTP 200: 79 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/mchp/transcripts/ HTTP 200: 76 quarterly links | https://www.marketbeat.com/earnings/reports/2022-11-3-microchip-technology-incorporated-stock/; https://www.roic.ai/quote/MCHP/transcripts/2023-year/2-quarter; https://www.roic.ai/quote/MCHP/transcripts; https://stockanalysis.com/stocks/mchp/transcripts/ | only partial material found: Source transcript begins mid-CFO remarks (opening operator intro missing). Page lists each speaker turn with name, title and timestamp; the extraction reproduces the turn text unmodified and prints each turn as 'Speaker (title) [timestamp]' followed by the text. Transcript is Quartr-produced and not company-official. |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (19)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEHC (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2022 Q4

Eligible 475 · complete 473 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 2 · pre-IPO/not yet public 13 · no call held 5

### Needs manual obtainment (2)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2022_Q4 | unknown | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |
| WMB | Williams Companies | 2022_Q4 | 2023-02-21 | unavailable_online | investor.williams.com robots.txt: User-agent * allows these paths, no Crawl-delay / investor.williams.com/financials/quarterly-earnings-and-annual-reports: earnings presentation, webcast and release links per quarter; no transcript links on this page / investor.williams.com/events-and-presentations, archived events filtered by year 2021-2026: each earnings event lists a 'Transcript' PDF from 1Q 2022 onward; 2021 earnings events list no transcript / No separate 4Q 2022 earnings call in the IR events archive: 4Q'22 earnings release and presentation are attached to the 2023 Analyst Day event / Official transcript exists for event 'Williams 2023 Analyst Day' (2023-02-21), PDF header 'EDITED TRANSCRIPT 2023 Analyst Day' (35,395 words); it reviews the fourth-quarter/full-year results but is an investor/analyst day, so not saved under the earnings-call-only rule; temp copy deleted / Decision needed: whether this Analyst Day (which took the place of the Q4 call) should count as the Q4 earnings call for this firm; if yes, the official PDF above can be saved as-is / Secondary sources not pursued: the company held no separate Q4 call to transcribe / WebSearch 2026-11-05 'Williams fourth quarter 2022 results ... Analyst Day': https://www.businesswire.com/news/home/20230130005060/en / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-10 recovery-5 ROIC listing (WMB): https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links | https://www.businesswire.com/news/home/20230130005060/en; https://www.roic.ai/quote/WMB/transcripts; https://www.marketbeat.com/stocks/NYSE/WMB/earnings/; https://stockanalysis.com/stocks/wmb/transcripts/; https://investor.williams.com/static-files/f57d7a83-49bb-4620-97b3-e5bb463f27ba | no complete, publicly accessible transcript found in the official IR and secondary sources searched |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (18)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), TROW (not_applicable), VLTO (pre_ipo), VYLR (not_yet_public)

## 2023 Q1

Eligible 476 · complete 475 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 13 · no call held 4

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2023_Q1 | unknown | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (17)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), KVUE (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), VLTO (pre_ipo), VYLR (not_yet_public)

## 2023 Q2

Eligible 477 · complete 475 · partial 0 · audio only 0 · requires review 1 · unavailable/manual 1 · pre-IPO/not yet public 12 · no call held 4

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2023_Q2 | 2023-08-24 | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CBOE | Cboe Global Markets | Q2 2023 | 2023-08-04 | quarantined | ir.cboe.com Event.svc feed: only prepared-remarks script PDF (no Q&A) for this call / web search: transcripts on seekingalpha.com (terms forbid scraping, not used), gurufocus, alpharesearch, equibles (Cloudflare-blocked, not used) / roic.ai transcript page: full text with Q&A found / https://www.roic.ai/quote/CBOE/transcripts/2023-year/2-quarter: rejected 2026-11-05, ROIC text contains a language model's transcription instructions ('Rules: - Identify speakers: begin each speaking turn ...') inside the first speaker turn: publisher LLM output, not verbatim / 2026-11-10 recovery-5 ROIC listing (CBOE): https://www.roic.ai/quote/CBOE/transcripts HTTP 200: 62 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/cboe/transcripts/ HTTP 200: 70 quarterly links | https://www.roic.ai/quote/CBOE/transcripts/2023-year/2-quarter; https://www.roic.ai/quote/CBOE/transcripts; https://stockanalysis.com/stocks/cboe/transcripts/ | only candidate file is quarantined |

### Ineligible, not missing (16)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), TKO (pre_ipo), VLTO (pre_ipo), VYLR (not_yet_public)

## 2023 Q3

Eligible 479 · complete 477 · partial 0 · audio only 0 · requires review 1 · unavailable/manual 1 · pre-IPO/not yet public 10 · no call held 4

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CRH | CRH plc | 2023_Q3 | 2023-11-21 | unavailable_online | crh.com/investors/results-presentations and /archive: results/presentation PDFs, 4 trading-update mp3s (2019-2022), no transcripts / roic.ai/quote/CRH/transcripts: no 2021Q3-2023Q3 call listed except FY2021 (2022-03-03) and FY2023 (2024-02-29) / web search 'CRH interim results 2022/2023 conference call transcript': hits only on Yahoo (Thomson edited), Seeking Alpha, Gurufocus, Insider Monkey, Alacra, MarketScreener / insidermonkey.com: terms forbid robots/spiders/data mining - not used / marketscreener.com transcript page: login required, terms page not found - gated, not used / equibles.com / news.alphastreet.com: bot challenge or 403 - not bypassed / earningscalls.dev: AI-written summaries, terms state transcripts are not verbatim and restrict bulk scraping - not used / marketbeat.com: only 2025+ transcripts and terms bar copying - not used; seekingalpha/yahoo/gurufocus: copyrighted/subscription, not scraped / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CRH): https://www.roic.ai/quote/CRH/transcripts HTTP 200: 26 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/crh/transcripts/ HTTP 200: 8 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CRH/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CRH/transcripts; https://www.marketbeat.com/stocks/NYSE/CRH/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CRH/earnings/; https://stockanalysis.com/stocks/crh/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 5 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| DOC | Healthpeak Properties | 2023_Q3 | unknown | requires_review | ir.healthpeak.com Q4 Event.svc GetEventList: 36 events, no transcript attachments; Presentation.svc list empty; quarterly-results page has transcript widget but no items / ir.healthpeak.com robots.txt crawl-delay 10s respected / marketbeat.com 2023-10-30 and 2023-11-1 pages: Q3 2023 results page with no call transcript / IR event list shows only 10/30/2023 Merger Conference Call (Physicians Realty merger); no standalone Q3 2023 earnings call found / stockanalysis lists it as 'M&A announcement' (not scraped) / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/DOC/transcripts HTTP 200: 60 transcript links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/DOC/transcripts HTTP 200: 60 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/doc/transcripts/ HTTP 200: 68 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/DOC/transcripts HTTP 200: 60 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/doc/transcripts/ HTTP 200: 68 quarterly links / 2026-11-10 recovery-5 ROIC listing (DOC): https://www.roic.ai/quote/DOC/transcripts HTTP 200: 60 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/doc/transcripts/ HTTP 200: 68 quarterly links | https://www.roic.ai/quote/DOC/transcripts; https://stockanalysis.com/stocks/doc/transcripts/ | stockanalysis lists it as 'M&A announcement' (not scraped) |

### Ineligible, not missing (14)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), VYLR (not_yet_public)

## 2023 Q4

Eligible 479 · complete 479 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 10 · no call held 4

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (14)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), GEV (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), RDDT (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (pre_ipo), SW (pre_ipo), VYLR (not_yet_public)

## 2024 Q1

Eligible 481 · complete 481 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 7 · no call held 5

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (12)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), SOLV (not_applicable), SW (pre_ipo), VYLR (not_yet_public)

## 2024 Q2

Eligible 483 · complete 483 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 6 · no call held 4

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (10)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), VYLR (not_yet_public)

## 2024 Q3

Eligible 483 · complete 483 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 6 · no call held 4

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (10)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), VYLR (not_yet_public)

## 2024 Q4

Eligible 483 · complete 482 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 6 · no call held 4

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| CEG | Constellation Energy | 2024_Q4 | unknown | unavailable_online | investors.constellationenergy.com events/robots.txt via curl and WebFetch: HTTP 403 Access Denied (Akamai); not bypassed / web search: Constellation Energy CEG earnings call transcript (results: gurufocus partial/paywalled, seekingalpha, allmind.ai, stockanalysis.com, pulse.bot recaps) / stockanalysis.com: terms forbid automated access; skipped / marketbeat.com: no CEG transcript page found; terms page not found / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CEG/transcripts HTTP 200: 32 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CEG/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CEG/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/ceg/transcripts/ HTTP 200: 32 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/CEG/transcripts HTTP 200: 32 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/ceg/transcripts/ HTTP 200: 32 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CEG/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CEG/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (CEG): https://www.roic.ai/quote/CEG/transcripts HTTP 200: 33 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/ceg/transcripts/ HTTP 200: 34 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/CEG/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/CEG/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/CEG/transcripts; https://www.marketbeat.com/stocks/NYSE/CEG/earnings/; https://www.marketbeat.com/stocks/NASDAQ/CEG/earnings/; https://stockanalysis.com/stocks/ceg/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 4 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (10)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), SKYD (pre_ipo), SNDK (pre_ipo), VYLR (not_yet_public)

## 2025 Q1

Eligible 484 · complete 484 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 5 · no call held 4

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (9)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NVR (not_applicable), Q (pre_ipo), SKYD (pre_ipo), VYLR (not_yet_public)

## 2025 Q2

Eligible 483 · complete 483 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 0 · pre-IPO/not yet public 5 · no call held 5

### Needs manual obtainment (0)

None.

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (10)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NSC (not_applicable), NVR (not_applicable), Q (pre_ipo), SKYD (pre_ipo), VYLR (not_yet_public)

## 2025 Q3

Eligible 486 · complete 485 · partial 0 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 3 · no call held 4

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| AWK | American Water Works | 2025_Q3 | 2025-10-30 | unavailable_online | IR site ir.amwater.com (robots ok, crawl-delay 10): quarterly-results and events pages are JS-rendered, no transcript links in static HTML; Q4 Event.svc feed returned empty list; no official transcript found / WebSearch: American Water Works AWK earnings call transcript (results: investing.com, seekingalpha, stockanalysis, marketbeat, fool) / stockanalysis.com: terms forbid automated access (bots/scripts); listing page fetched once before ToS read, no content saved; not used / fool.com: excluded by instruction / investing.com and seekingalpha.com: terms text could not be retrieved by script and pages bot-gated/paywalled; not used / marketbeat 2025-10-29 page exists (call 2025-10-30) but has no transcript block; investing.com article snippet only, not used / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/AWK/transcripts HTTP 200: 63 transcript links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AWK/transcripts HTTP 200: 63 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/awk/transcripts/ HTTP 200: 64 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AWK/transcripts HTTP 200: 63 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/awk/transcripts/ HTTP 200: 64 quarterly links / 2026-11-10 recovery-5 ROIC listing (AWK): https://www.roic.ai/quote/AWK/transcripts HTTP 200: 63 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/awk/transcripts/ HTTP 200: 64 quarterly links | https://www.roic.ai/quote/AWK/transcripts; https://stockanalysis.com/stocks/awk/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 2 source(s) skipped as gated or terms-restricted |

### Partial only (0)

None.

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (7)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), NVR (not_applicable), VYLR (not_yet_public)

## 2025 Q4

Eligible 485 · complete 482 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 2 · pre-IPO/not yet public 3 · no call held 5

### Needs manual obtainment (2)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| AES | AES Corporation | 2025_Q4 | unknown | unavailable_online | WebSearch: AES earnings call transcript (several quarters): hits only on seekingalpha.com, gurufocus.com, insidermonkey.com, investing.com, alphaspread.com, reportify.cn, marketbeat.com, stockanalysis.com / aes.com/investors, /investors/presentations-and-webcasts, /investors/events fetched: no transcript links in server HTML (event list not exposed); investors.aes.com does not resolve; s202.q4cdn.com search: only press releases/media advisories / SEC 8-K exhibits (WebSearch): earnings releases only, no call transcripts / stockanalysis.com: terms forbid automated access (listing page was read once before terms were checked; no transcript text collected); insidermonkey.com: terms forbid robots/retrieval; seekingalpha.com: terms forbid scraping/robots; marketbeat.com: TOS bars access by any means other than the provided interface, treated as forbidding scripted access; alphaspread.com q1-2025 page fetched, transcript text not in served HTML (lazy-loaded), no ToS page found; gurufocus: paywalled; investing.com terms page not retrievable / Call cancelled: AES announced agreement to be acquired by GIP/EQT consortium and cancelled the 4Q/FY2025 call set for 2026-03-03 (aes.com energy-insights) / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/AES/earnings/ HTTP 200: 15 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links / 2026-11-10 recovery-5 ROIC listing (AES): https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links | https://www.roic.ai/quote/AES/transcripts; https://www.marketbeat.com/stocks/NYSE/AES/earnings/; https://stockanalysis.com/stocks/aes/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 1 source(s) skipped as gated or terms-restricted |
| WMB | Williams Companies | 2025_Q4 | 2026-02-10 | unavailable_online | investor.williams.com robots.txt: User-agent * allows these paths, no Crawl-delay / investor.williams.com/financials/quarterly-earnings-and-annual-reports: earnings presentation, webcast and release links per quarter; no transcript links on this page / investor.williams.com/events-and-presentations, archived events filtered by year 2021-2026: each earnings event lists a 'Transcript' PDF from 1Q 2022 onward; 2021 earnings events list no transcript / No separate 4Q 2025 earnings call in the IR events archive: IR quarterly-results page footnote: 'The Company's Q4 2025 earnings webcast was replaced by the 2026 Analyst Day presentation.' / Official transcript exists for event 'Williams 2026 Analyst Day' (2026-02-10), PDF header 'EDITED TRANSCRIPT 2026 Analyst Day' (22,091 words); it reviews the fourth-quarter/full-year results but is an investor/analyst day, so not saved under the earnings-call-only rule; temp copy deleted / Decision needed: whether this Analyst Day (which took the place of the Q4 call) should count as the Q4 earnings call for this firm; if yes, the official PDF above can be saved as-is / Secondary sources not pursued: the company held no separate Q4 call to transcribe / WebSearch 2026-11-05 'Williams fourth quarter 2025 results ... Analyst Day': https://investor.williams.com/news-releases/news-release-details/williams-delivers-another-year-record-results-company-host-0 / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/WMB/earnings/ HTTP 200: 22 report links / 2026-11-10 recovery-5 ROIC listing (WMB): https://www.roic.ai/quote/WMB/transcripts HTTP 200: 79 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/wmb/transcripts/ HTTP 200: 62 quarterly links | https://investor.williams.com/news-releases/news-release-details/williams-delivers-another-year-record-results-company-host-0; https://www.roic.ai/quote/WMB/transcripts; https://www.marketbeat.com/stocks/NYSE/WMB/earnings/; https://stockanalysis.com/stocks/wmb/transcripts/; https://investor.williams.com/static-files/794bad2b-10c3-467a-83ec-13c9f0bcdfe4 | no complete, publicly accessible transcript found in the official IR and secondary sources searched |

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| BSX | Boston Scientific | 2025_Q4 | 2026-02-04 | partial_only | WebSearch 'Boston Scientific earnings call transcript marketbeat' found MarketBeat report URLs / GET https://www.marketbeat.com/earnings/reports/2026-2-4-boston-scientific-co-stock/ -> 200, full Quartr transcript present (page header date February 4, 2026) / investors.bostonscientific.com blocked by Cloudflare 403 (not bypassed) / Source text starts mid-remarks (opening missing); saved labelled partial; WebSearch noted Q4 2025 may only be SEC excerpts on MarketBeat / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/BSX/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/bsx/transcripts/ HTTP 200: 70 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/BSX/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/bsx/transcripts/ HTTP 200: 70 quarterly links / 2026-11-10 recovery-5 ROIC listing (BSX): https://www.roic.ai/quote/BSX/transcripts HTTP 200: 78 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/bsx/transcripts/ HTTP 200: 70 quarterly links | https://www.marketbeat.com/earnings/reports/2026-2-4-boston-scientific-co-stock/; https://www.roic.ai/quote/BSX/transcripts; https://stockanalysis.com/stocks/bsx/transcripts/; https://www.fool.com/earnings/call-transcripts/2026/02/04/boston-scientific-bsx-earnings-transcript/ | only partial material found: PARTIAL: source transcript begins mid-CFO remarks (operator intro, IR intro and CEO opening missing; starts at '$0.06, grew 22%'); Q&A present. Verbatim Quartr transcript as displayed on MarketBeat (prepared remarks and Q&A; speaker list appended). MarketBeat's AI-generated 'Key Takeaways' box excluded. Text extracted from HTML, wording unmodified. MarketBeat page header date: February 4, 2026; call date taken from MarketBeat report URL/earnings date. |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (8)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), KVUE (not_applicable), NVR (not_applicable), VYLR (not_yet_public)

## 2026 Q1

Eligible 485 · complete 482 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 2 · pre-IPO/not yet public 3 · no call held 5

### Needs manual obtainment (2)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| AES | AES Corporation | 2026_Q1 | unknown | unavailable_online | WebSearch: AES earnings call transcript (several quarters): hits only on seekingalpha.com, gurufocus.com, insidermonkey.com, investing.com, alphaspread.com, reportify.cn, marketbeat.com, stockanalysis.com / aes.com/investors, /investors/presentations-and-webcasts, /investors/events fetched: no transcript links in server HTML (event list not exposed); investors.aes.com does not resolve; s202.q4cdn.com search: only press releases/media advisories / SEC 8-K exhibits (WebSearch): earnings releases only, no call transcripts / stockanalysis.com: terms forbid automated access (listing page was read once before terms were checked; no transcript text collected); insidermonkey.com: terms forbid robots/retrieval; seekingalpha.com: terms forbid scraping/robots; marketbeat.com: TOS bars access by any means other than the provided interface, treated as forbidding scripted access; alphaspread.com q1-2025 page fetched, transcript text not in served HTML (lazy-loaded), no ToS page found; gurufocus: paywalled; investing.com terms page not retrievable / No 2026 earnings call transcript surfaced in searches; company pending acquisition; calls may not have been held / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/AES/earnings/ HTTP 200: 15 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links / 2026-11-10 recovery-5 ROIC listing (AES): https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links | https://www.roic.ai/quote/AES/transcripts; https://www.marketbeat.com/stocks/NYSE/AES/earnings/; https://stockanalysis.com/stocks/aes/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 1 source(s) skipped as gated or terms-restricted |
| ECHO | EchoStar | 2026_Q1 | unknown | unavailable_online | web search 'EchoStar first quarter 2026 results conference call': results report company said it would not host a live call for Q1 2026 (May 11, 2026 release) / roic.ai ECHO 2026-year/1-quarter: 404; roic transcript list has no Q1 2026 / marketbeat 2026-5-8/2026-5-9 pages surfaced as 'Free Trial' gated; quartr Q1 2026 'earnings summary' not a transcript; marketbeat direct fetch returned 404 to scripted client / ir.echostar.com blocked 403 / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/ECHO/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/ECHO/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/ECHO/earnings/ HTTP 403 refused, not searched / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/echo/transcripts/ HTTP 200: 50 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/ECHO/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/echo/transcripts/ HTTP 200: 50 quarterly links / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/ECHO/earnings/ HTTP -1 refused, not searched / 2026-11-05 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/ECHO/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 ROIC listing (ECHO): https://www.roic.ai/quote/ECHO/transcripts HTTP 200: 78 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/echo/transcripts/ HTTP 200: 50 quarterly links / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/ECHO/earnings/ HTTP -1 refused, not searched / 2026-11-10 recovery-5 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NASDAQ/ECHO/earnings/ HTTP -1 refused, not searched | https://www.roic.ai/quote/ECHO/transcripts; https://www.marketbeat.com/stocks/NYSE/ECHO/earnings/; https://www.marketbeat.com/stocks/NASDAQ/ECHO/earnings/; https://stockanalysis.com/stocks/echo/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 2 source(s) skipped as gated or terms-restricted |

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| HSY | Hershey Company (The) | 2026_Q1 | 2026-04-30 | partial_only | WebSearch: Hershey IR transcript archive: no official transcript page / investors.thehersheycompany.com home/news-and-events/calendar-of-events: no transcript links; webcasts only via viavid.webcasts.com / SEC 8-K Ex.99.1 are press releases only / equibles.com: terms forbid scraping outside API; not used / roic.ai: terms forbid scraping beyond plan access; not used (one page fetched before terms read, discarded) / MarketBeat page: prepared remarks only; separate counterpart part not found on marketbeat / seekingalpha.com/gurufocus appear in search; not fetched (terms not reviewed within budget) / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/HSY/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/hsy/transcripts/ HTTP 200: 18 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/HSY/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/hsy/transcripts/ HTTP 200: 18 quarterly links / 2026-11-10 recovery-5 ROIC listing (HSY): https://www.roic.ai/quote/HSY/transcripts HTTP 200: 78 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/hsy/transcripts/ HTTP 200: 18 quarterly links | https://www.roic.ai/quote/HSY/transcripts; https://stockanalysis.com/stocks/hsy/transcripts/; https://www.marketbeat.com/earnings/reports/2026-4-30-the-hershey-company-stock/; https://www.fool.com/earnings/call-transcripts/2026/04/30/hershey-hsy-q1-2026-earnings-transcript/ | only partial material found: PARTIAL. Source page contains only the prerecorded prepared remarks; the separate live analyst Q&A session was not available in a permitted source. |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (8)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), HONA (pre_ipo), KVUE (not_applicable), NVR (not_applicable), VYLR (not_yet_public)

## 2026 Q2

Eligible 484 · complete 482 · partial 1 · audio only 0 · requires review 0 · unavailable/manual 1 · pre-IPO/not yet public 2 · no call held 7

### Needs manual obtainment (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| AES | AES Corporation | 2026_Q2 | unknown | unavailable_online | WebSearch: AES earnings call transcript (several quarters): hits only on seekingalpha.com, gurufocus.com, insidermonkey.com, investing.com, alphaspread.com, reportify.cn, marketbeat.com, stockanalysis.com / aes.com/investors, /investors/presentations-and-webcasts, /investors/events fetched: no transcript links in server HTML (event list not exposed); investors.aes.com does not resolve; s202.q4cdn.com search: only press releases/media advisories / SEC 8-K exhibits (WebSearch): earnings releases only, no call transcripts / stockanalysis.com: terms forbid automated access (listing page was read once before terms were checked; no transcript text collected); insidermonkey.com: terms forbid robots/retrieval; seekingalpha.com: terms forbid scraping/robots; marketbeat.com: TOS bars access by any means other than the provided interface, treated as forbidding scripted access; alphaspread.com q1-2025 page fetched, transcript text not in served HTML (lazy-loaded), no ToS page found; gurufocus: paywalled; investing.com terms page not retrievable / No 2026 earnings call transcript surfaced in searches; company pending acquisition; calls may not have been held / 2026-11-04 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-04 recovery-3 MarketBeat earnings listing: https://www.marketbeat.com/stocks/NYSE/AES/earnings/ HTTP 200: 15 report links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links / 2026-11-10 recovery-5 ROIC listing (AES): https://www.roic.ai/quote/AES/transcripts HTTP 200: 62 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/aes/transcripts/ HTTP 200: 46 quarterly links | https://www.roic.ai/quote/AES/transcripts; https://www.marketbeat.com/stocks/NYSE/AES/earnings/; https://stockanalysis.com/stocks/aes/transcripts/ | no complete, publicly accessible transcript found in the official IR and secondary sources searched; 1 source(s) skipped as gated or terms-restricted |

### Partial only (1)

| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |
|---|---|---|---|---|---|---|---|
| HSY | Hershey Company (The) | 2026_Q2 | 2026-07-30 | partial_only | WebSearch: Hershey IR transcript archive: no official transcript page / investors.thehersheycompany.com home/news-and-events/calendar-of-events: no transcript links; webcasts only via viavid.webcasts.com / SEC 8-K Ex.99.1 are press releases only / equibles.com: terms forbid scraping outside API; not used / roic.ai: terms forbid scraping beyond plan access; not used (one page fetched before terms read, discarded) / MarketBeat page: prepared remarks only; separate counterpart part not found on marketbeat / seekingalpha.com/gurufocus appear in search; not fetched (terms not reviewed within budget) / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/HSY/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/hsy/transcripts/ HTTP 200: 18 quarterly links / 2026-11-05 recovery-3 ROIC listing: https://www.roic.ai/quote/HSY/transcripts HTTP 200: 78 transcript links / 2026-11-05 recovery-3 stockanalysis listing: https://stockanalysis.com/stocks/hsy/transcripts/ HTTP 200: 18 quarterly links / 2026-11-10 recovery-5 ROIC listing (HSY): https://www.roic.ai/quote/HSY/transcripts HTTP 200: 78 transcript links / 2026-11-10 recovery-5 stockanalysis listing: https://stockanalysis.com/stocks/hsy/transcripts/ HTTP 200: 18 quarterly links | https://www.roic.ai/quote/HSY/transcripts; https://stockanalysis.com/stocks/hsy/transcripts/; https://www.marketbeat.com/earnings/reports/2026-7-30-the-hershey-company-stock/; https://www.fool.com/earnings/call-transcripts/2026/07/30/hershey-hsy-q2-2026-earnings-call-transcript/ | only partial material found: PARTIAL. Source page contains only the prerecorded prepared remarks; the separate live analyst Q&A session was not available in a permitted source. |

### Audio available (0)

None.

### Requires review (0)

None.

### Ineligible, not missing (9)

BRK.B (not_applicable), ED (not_applicable), EXPD (not_applicable), FDXF (pre_ipo), KVUE (not_applicable), NVR (not_applicable), TECH (not_applicable), VMRK (not_applicable), VYLR (not_yet_public)

## Ranked manual-acquisition queue

Ordered by number of unresolved eligible quarters, then by the most recent unresolved quarter. Action per status: manual = institutional database or company IR request; audio = local machine transcription of the official replay; partial = obtain the missing part; review = re-fetch or adjudicate the named file.

| Rank | Ticker | Company | Unresolved | Manual | Partial | Audio | Review | Quarters |
|---|---|---|---|---|---|---|---|---|
| 1 | CRH | CRH plc | 7 | 7 | 0 | 0 | 0 | 2023Q3, 2023Q2, 2023Q1, 2022Q4, 2022Q3, 2022Q2, 2021Q3 |
| 2 | AES | AES Corporation | 3 | 3 | 0 | 0 | 0 | 2026Q2, 2026Q1, 2025Q4 |
| 3 | WMB | Williams Companies | 3 | 3 | 0 | 0 | 0 | 2025Q4, 2022Q4, 2021Q4 |
| 4 | HSY | Hershey Company (The) | 2 | 0 | 2 | 0 | 0 | 2026Q2, 2026Q1 |
| 5 | KHC | Kraft Heinz | 2 | 0 | 2 | 0 | 0 | 2022Q1, 2021Q4 |
| 6 | ECHO | EchoStar | 1 | 1 | 0 | 0 | 0 | 2026Q1 |
| 7 | BSX | Boston Scientific | 1 | 0 | 1 | 0 | 0 | 2025Q4 |
| 8 | AWK | American Water Works | 1 | 1 | 0 | 0 | 0 | 2025Q3 |
| 9 | CEG | Constellation Energy | 1 | 1 | 0 | 0 | 0 | 2024Q4 |
| 10 | DOC | Healthpeak Properties | 1 | 0 | 0 | 0 | 1 | 2023Q3 |
| 11 | CBOE | Cboe Global Markets | 1 | 0 | 0 | 0 | 1 | 2023Q2 |
| 12 | MCHP | Microchip Technology | 1 | 0 | 1 | 0 | 0 | 2022Q3 |
| 13 | EXC | Exelon | 1 | 1 | 0 | 0 | 0 | 2021Q4 |
| 14 | ERIE | Erie Indemnity | 1 | 0 | 1 | 0 | 0 | 2021Q1 |
| 15 | VST | Vistra Corp . | 1 | 1 | 0 | 0 | 0 | 2021Q1 |

## Manual-obtainment queue by action

Per-slot queue with exact missing material, best known URL and priority score: `sp493/coverage/manual_obtainment_queue.csv`. Priority score = 2 x (firm's unresolved quarters / 22) + 1 if the quarter is 2022 Q4 or later (post-ChatGPT period central to the research question) + 0.5 if an official replay exists.

| Action | Slots |
|---|---|
| company IR request | 25 |
| human review decision | 2 |
