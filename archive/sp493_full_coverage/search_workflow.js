export const meta = {
  name: 'sp493-transcript-search',
  description: 'One agent per S&P 493 firm: find complete earnings-call transcripts (official IR first, then public secondary sources) for 2021 Q1-2026 Q2 gaps',
  phases: [{ title: 'Search', detail: 'one agent per firm; writes raw files + results/<ticker>.json' }],
}

const RESULT_SCHEMA = {
  type: 'object',
  properties: {
    ticker: { type: 'string' },
    first_public_date: { type: 'string', description: 'IPO/listing date YYYY-MM-DD, or "before 2021" if public before 2021-01-01, or "unknown"' },
    first_public_evidence: { type: 'string' },
    ir_site: { type: 'string', description: 'company IR URL used, or "none found"' },
    ir_has_transcripts: { type: 'string', enum: ['yes_text', 'yes_audio_only', 'prepared_remarks_only', 'no', 'gated'] },
    new_files: { type: 'integer', description: 'number of raw transcript files written' },
    resolved: { type: 'integer', description: 'quarters now covered by a complete transcript (new files only)' },
    unresolved: { type: 'integer' },
    audio_urls_found: { type: 'integer', description: 'quarters with openly available official audio/video but no transcript' },
    notes: { type: 'string', description: 'one or two sentences: anything the coordinator must know' },
  },
  required: ['ticker', 'first_public_date', 'ir_has_transcripts', 'new_files', 'resolved', 'unresolved', 'notes'],
}

const PROMPT = (t) => `You are collecting earnings-call transcripts for ONE company, ${t}, as part of the S&P 493 corpus in the repository at C:\\Users\\advik\\Downloads\\gtown_research (Windows; use the Bash tool with the repo's .venv/Scripts/python for scripts).

FIRST read, in this order: sp493/docs/FULL_COVERAGE_PROMPT.md (the task rules; they are binding), then run:
  .venv/Scripts/python sp493/full_coverage/firm_brief.py ${t}
which lists every calendar quarter 2021 Q1 - 2026 Q2 for this firm and what we already hold.

YOUR JOB
For each slot marked NEED or FALLBACK ONLY, find the full text of the main quarterly earnings-results call, if one is openly available. Slots marked HAVE are done: do not touch them.

STEPS
1. Determine when the company first became publicly listed (SEC filings, IR site, exchange profile). If it listed after 2021 Q1, slots before its first reported quarter are pre_ipo, not missing; record the evidence. If it listed before 2021, say "before 2021".
2. Find the company's investor-relations site and its earnings/events archive. Check for: transcript pages or PDFs, event pages with transcript downloads, captions, SEC 8-K exhibits that contain a full call transcript. Many IR sites use a Q4/Notified/GlobeNewswire feed; Event.svc/GetEventList or the "events" archive often lists every call with attached files.
3. For slots still unresolved, search public secondary sources for the full text: web search with the company name, ticker, quarter and call date; check sources that publish complete transcripts (for example MarketBeat, StockAnalysis, roic.ai, Investing.com, StockTitan, Quartr, AlphaStreet, Seeking Alpha). Advik has approved using these sites, including signing in with the saved free account to see content a site gates behind login, one page at a time at a human pace. Before using a site for the first time, read its terms of service; if they EXPLICITLY forbid automated or scripted access or copying, do not use that site: log it as "terms forbid automated access" in "searches" and move on. A login never overrides such a ban, and never work around a paywall. Record in the results file, per slot, which site you used and "tos_note" (one line on what its terms say, or "terms not found"). Do NOT use fool.com: the Fool pull is already complete for this firm.
4. Where an official audio or video webcast is openly available but there is no transcript or captions, record its direct URL in the results file (do not transcribe it; a separate phase does that).
5. Save each transcript you find that is COMPLETE (substantive prepared remarks and/or Q&A of the actual call) as a new file, exactly as published, without editing the wording. Path: sp493/full_coverage/raw/<source_tier>/${t.toLowerCase()}/<ticker>_<fiscal period label>_<source_tier>.md where source_tier is one of official_text, official_captions, secondary_verbatim. Never overwrite an existing file. The file must start with a metadata block (company name, ticker, CIK, fiscal period reported, calendar quarter assigned, exact call date, IPO date if relevant, source tier, source publisher, direct source URL, retrieval date, verbatim/caption-derived, any limitation such as "Q&A unavailable in source"), then a line containing only --- , then the unmodified transcript body. For a PDF, extract text with a tool and keep the extracted text unmodified; say so in the limitations.
6. Assign the calendar quarter by this rule: the reported fiscal quarter goes to the calendar quarter holding most of its months (the middle month of the fiscal quarter). Check it against the call date and fiscal year end; do not trust labels for non-calendar fiscal years.
7. Press-release-only pages, earnings summaries, AI recaps, excerpts and snippets are NOT coverage. A source with only prepared remarks is partial: save it only if clearly labelled partial in the metadata limitation.
8. Write sp493/full_coverage/results/${t}.json containing a JSON list with one object per slot you worked on: {calendar_year, calendar_quarter, fiscal_period_label, call_date, outcome (one of new_complete, partial_only, pre_ipo, unavailable_online, audio_available, requires_review), transcript_quality (official_verbatim, secondary_verbatim, official_caption, partial, none), file (path or ""), source_publisher, source_url, audio_url, tos_note, searches (list of short strings: each query or URL checked, with what you found)}. Every unresolved slot needs real search evidence in "searches": the queries you ran and the domains/URLs you checked. Also include a first object {"first_public_date": ..., "evidence": ...}.

RULES
- Other agents run at the same time and share this machine. NEVER use a shared or generic temp path (/tmp/x.pdf, out.txt, temp.txt). Put every download and intermediate file in your own folder cache/sp493_sources/tmp_${t.toLowerCase()}/ (create it; delete it when done), and after extracting text, check that the first lines name ${t}'s company before saving the file. If a file's text names a different company, discard it and refetch.
- Be polite: one request at a time, at least 4 seconds between requests to the same host, descriptive User-Agent, respect robots.txt and terms of service. Do not bypass paywalls, logins or technical controls, and do not use leaked or dubious repost sites.
- If a page requires a login you may use the account saved in cache/sp493_sources/.site_login (read that file only when a transcript page asks you to sign in; never print it, never write it into any file or result). If it fails, create an account only when the site's terms allow it; otherwise log the slot as gated and move on.
- Never modify or delete anything outside sp493/full_coverage/raw/${t.toLowerCase()}-prefixed paths and sp493/full_coverage/results/${t}.json. Never edit existing transcripts or scripts. Do not commit or push.
- Do not analyze or summarize the content of calls.
- Budget your effort: stop after a thorough but bounded search (roughly 40 tool calls). Unresolved slots are fine if documented.

Return the structured summary.`

const tickers = args.tickers
phase('Search')
const out = await pipeline(
  tickers,
  (t) => agent(PROMPT(t), { label: `search:${t}`, phase: 'Search', schema: RESULT_SCHEMA }),
)
const done = out.filter(Boolean)
log(`${done.length}/${tickers.length} firms returned`)
return done
