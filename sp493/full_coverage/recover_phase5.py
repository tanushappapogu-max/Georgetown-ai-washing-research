"""Recovery phase 5 (2026-11-10): one more pass at every open slot left after the 2026-11-09 recheck
(sp493/coverage/transcript_recheck_2026-11-09.csv).

Sources tried, with sweep_secondary.py's own acceptance check (call date maps to the slot, >= 1,500 words, company
named, opening and Q&A present, no LLM text) and writers (new raw file, results-log history, recovery_log.csv):
  1. ROIC          firm listing -> fiscal-quarter pages; VMRK (Vivmark Residential, formerly Equity Residential, same
                   CIK 0000906107) is listed on ROIC under its old ticker EQR
  2. stockanalysis listing -> quarterly pages (sweep_secondary.stockanalysis_firm)
  3. MarketBeat    earnings-report pages for the slot's call date (+/- 1 day); the fetcher's circuit breaker stops all
                   MarketBeat requests if the site refuses twice
Pages already rejected (rejected_source_urls.csv: wrong company, LLM text) are never accepted again.
The Fool was checked offline against the cached 2021-11..2026-10 sitemaps: it has no verbatim page for any of these
slots (its pages for BSX 2025 Q4 and VST 2025 Q4 are 2025 LLM-layout pages, excluded by design).

Not handled here (decisions in build_final_ledger.py, logged below): no-call quarters (NO_CALL_SLOTS) and the two
transcripts accepted with an encoding note (ENCODING_ACCEPTED).
Researcher decisions (DECISIONS below) are applied with --decisions-only (no network).
Usage: python sp493/full_coverage/recover_phase5.py [--tickers A,B] [--source roic,stockanalysis,marketbeat]
       python sp493/full_coverage/recover_phase5.py --decisions-only
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import fetch_tools as ft  # noqa: E402
import sweep_secondary as sw  # noqa: E402

ROOT = ft.ROOT
sw.PH = PH = "recovery-5"
SYMBOLS = {"VMRK": ["EQR", "VMRK"]}            # ROIC symbols to try, in order
sw.FORMER_NAMES.setdefault("VMRK", []).extend(["equity residential"])
NO_CALL = {"ED", ("TROW", 2021), ("TROW", 2022), ("NSC", 2025, 2), ("SOLV", 2024, 1), ("TECH", 2026, 2)}
SKIP_ENCODING = {("PEG", 2022, 2), ("RVTY", 2024, 3)}   # complete files on disk; accepted in build_final_ledger.py


def is_no_call(tk, y, q):
    return tk in NO_CALL or (tk, y) in NO_CALL or (tk, y, q) in NO_CALL


def open_slots(want):
    rows = [r for r in csv.DictReader(open(ROOT / "sp493/coverage/full_transcript_coverage.csv", encoding="utf-8"))
            if r["eligibility_status"] == "eligible" and r["coverage_status"] not in ("new_complete", "existing_complete")]
    by = defaultdict(list)
    for r in rows:
        k = (r["ticker"], int(r["calendar_year"]), int(r["calendar_quarter"]))
        if is_no_call(*k) or k in SKIP_ENCODING or (want and r["ticker"] not in want):
            continue
        by[r["ticker"]].append(r)
    return by


def roic(tk, slots, state):
    """sweep_secondary.roic_firm with an alternate ROIC symbol for renamed firms."""
    fye = int(sw.U[tk]["fye_month"])
    for sym in SYMBOLS.get(tk, [tk.replace(".", "-")]):
        lst = f"https://www.roic.ai/quote/{sym}/transcripts"
        st, page, _ = ft.cached_get(lst)
        links = set(re.findall(rf"/quote/{re.escape(sym)}/transcripts/(\d{{4}})-year/(\d)-quarter", page)) if st == 200 else set()
        ft.log_attempt(PH, tk, "", "", f"ROIC listing ({sym})", lst, st, f"{len(links)} transcript links", "", "")
        for s in slots:
            y, q = int(s["calendar_year"]), int(s["calendar_quarter"])
            if (tk, y, q) in state["done"]:
                continue
            for fy, fq in sw.fiscal_candidates(s["fiscal_period_label"], y, q, fye):
                if (str(fy), str(fq)) not in links:
                    continue
                url = f"https://www.roic.ai/quote/{sym}/transcripts/{fy}-year/{fq}-quarter"
                if url in sw.BLOCKED:
                    continue
                st, page, _ = ft.cached_get(url)
                d = ft.extract_roic(page) if st == 200 else {"title": "", "turns": []}
                if not d["turns"]:
                    ft.log_attempt(PH, tk, y, q, "ROIC page", url, st, "no transcript text", "", d["title"][:150])
                    continue
                cd = sw.parse_date(d["title"])
                body = ft.render_roic(d["turns"])
                qc, maps, fails = sw.accept(body, tk, cd, y, q)
                if fails:
                    ft.log_attempt(PH, tk, y, q, "ROIC page", url, st, "rejected", "",
                                   f"failed {fails}; title '{d['title'][:120]}'; date maps to {maps}; {qc}")
                    continue
                fl = (re.search(r"Q[1-4] FY\d{4}", d["title"]) or [""])[0]
                label = s["fiscal_period_label"]
                if not re.match(r"(FY\d{2}_Q[1-4]|\d{4}_Q[1-4])$", label or ""):   # e.g. VMRK's 'Q1 2023' -> 'VMRK_Q1_...'
                    label = f"{y}_Q{q}"                                          # would collide across years
                dest = sw.dest_for(tk, label, y, q, "roic")
                note = f" Listed on ROIC under the firm's former ticker {sym}." if sym != tk else ""
                ft.write_new(dest, sw.header(tk, y, q, f"{fl} (as titled by ROIC)", cd, "ROIC AI (roic.ai)", url,
                                             "verbatim (speaker-labelled transcript text as published by ROIC)",
                                             "Body is the page's transcript turns (speaker name, paragraphs; HTML entities "
                                             "decoded); navigation and summaries excluded; wording unmodified. Raw page "
                                             f"bytes under cache/sp493_sources/pages/. Page title: '{d['title'][:160]}'.{note}"),
                             body)
                sw.record(tk, y, q, s, dest, url, "ROIC AI (roic.ai)", cd, f"FY{str(fy)[2:]}_Q{fq}", qc, s["coverage_status"])
                state["done"].add((tk, y, q))
                break


# Researcher decisions (2026-11-10), each read from the file on disk. Same rule as Williams' Analyst Day
# (confirm_no_call_slots.py): when a firm presents the quarter's results, with analyst Q&A, at an investor event held
# instead of an earnings call, that event's transcript is the quarter's call text. Tagged with text_scope so the
# analysis can drop it in a robustness check (as the Loews / Kenvue prepared-remarks rows are).
DECISIONS = [
    ("GEN", 2023, 3, "sp493/full_coverage/raw/official_text/gen/GEN_FY24_Q2_official_text.md",
     "investor_event_with_results",
     "accepted as the quarter's call text: Gen Digital held no separate Q2 FY24 earnings call; it presented Q2 FY24 "
     "results with analyst Q&A at its '1st Anniversary Investor Update' on the results day (2023-11-07). The file is "
     "the official transcript of that event from Gen's IR site (Refinitiv StreetEvents PDF)"),
]


def apply_decisions():
    for tk, y, q, f, scope, why in DECISIONS:
        assert (ROOT / f).exists(), f
        changed = ft.update_result(tk, y, q, why, PH, outcome="new_complete", transcript_quality="official_verbatim",
                                   file=f, text_scope=scope)
        if changed:
            ft.log_attempt(PH, tk, y, q, "researcher decision", "", "", "new_complete", f, why[:300])
        print(f"decision {tk} {y} Q{q}: {'applied' if changed else 'already applied'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", default="")
    ap.add_argument("--source", default="roic,stockanalysis,marketbeat")
    ap.add_argument("--decisions-only", action="store_true")
    a = ap.parse_args()
    if a.decisions_only:
        return apply_decisions()
    want = set(a.tickers.split(",")) if a.tickers else None
    by = open_slots(want)
    state = {"done": set()}
    for p in ft.RESULTS.glob("*.json"):
        for o in json.loads(p.read_text(encoding="utf-8")):
            if o.get("outcome") == "new_complete" and o.get("calendar_year"):
                state["done"].add((p.stem, int(o["calendar_year"]), int(str(o["calendar_quarter"]).lstrip("Q"))))
    pre = len(state["done"])
    for i, tk in enumerate(sorted(by), 1):
        slots = sorted(by[tk], key=lambda r: (r["calendar_year"], r["calendar_quarter"]))
        before = len(state["done"])
        for src, fn in (("roic", roic), ("stockanalysis", sw.stockanalysis_firm), ("marketbeat", sw.marketbeat_firm)):
            if src not in a.source:
                continue
            try:
                fn(tk, slots, state)
            except Exception as e:  # one firm's failure must not stop the pass
                ft.log_attempt(PH, tk, "", "", f"{src} error", "", "", "error", "", repr(e)[:300])
                print(f"  {tk} {src}: {e!r}"[:200], flush=True)
        got = len(state["done"]) - before
        print(f"[{i}/{len(by)}] {tk}: {got} of {len(slots)} recovered (total {len(state['done']) - pre})", flush=True)
    print("blocked hosts this run:", ft.BLOCKED_HOSTS or "none")


if __name__ == "__main__":
    main()
