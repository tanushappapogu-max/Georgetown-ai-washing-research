"""Phase 5c: final reconciliation of the S&P 493 transcript corpus (2021 Q1 - 2026 Q2).

Joins, for every company-quarter of the expected panel:
  Fool Tier A / Tier B pages   sp493/coverage/half{1,2}_*.csv and sp493/full_coverage/fool_2021/coverage/
  agent results logs           sp493/full_coverage/results/*.json (after reconcile_results.py)
  raw transcripts on disk      sp493/full_coverage/raw/{official_text,secondary_verbatim}/ (incl. files no log names)
  quarantine                   sp493/full_coverage/quarantine/ + integrity_exceptions.csv
  encoding decisions           sp493/coverage/encoding_repair_log.csv (from encoding_repair.py)
  listing evidence             results headers, first_public_evidence.csv, ELIGIBILITY_OVERRIDES below
and picks one canonical transcript per eligible slot: official text > official captions / machine transcript >
complete secondary verbatim (existing Fool Tier A first) > none. Alternates are kept as URLs/paths, never counted twice.

Writes
  sp493/coverage/full_transcript_coverage.csv        one row per expected slot (10,846)
  sp493/coverage/transcripts_missing_by_quarter.md   per-quarter counts and every unresolved slot
  sp493/coverage/transcript_source_search_log.csv    one row per unresolved eligible slot
  sp493/coverage/full_transcript_validation.md       counts, dispositions, validator output
  sp493/coverage/quarantine_manifest.csv             every quarantined file and what replaced it
  sp493/full_coverage/integrity_dispositions.csv     decision for every integrity_check.py flag and other file issues
No network. Raw transcripts are only read. Run from the repository root after reconcile_results.py and
encoding_repair.py: python sp493/full_coverage/build_final_ledger.py
"""
import collections
import csv
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "sp493" / "full_coverage"))
import integrity_check  # noqa: E402  (reads universe.csv relative to the repository root)

SP, FC, COV = Path("sp493"), Path("sp493/full_coverage"), Path("sp493/coverage")
TODAY = "2026-11-04"
QUARTERS = [(y, q) for y in range(2021, 2027) for q in range(1, 5) if (y, q) <= (2026, 2)]
BS = chr(92)
PRIORITY = {"official_verbatim": 1, "official_caption": 2, "official_machine_transcript": 2, "secondary_verbatim": 3}
COMPLETE = ("existing_complete", "new_complete")
GROUPS = [("Needs manual obtainment", ("unavailable_online", "needs_manual_obtainment")),
          ("Partial only", ("partial_only",)), ("Audio available", ("audio_available",)),
          ("Requires review", ("requires_review", "quarantined"))]


def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def norm(p):
    return (p or "").replace(BS, "/")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def body_of(p):
    return Path(p).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").partition("\n---\n")


def header(p):
    h = body_of(p)[0]
    def get(k):
        m = re.search(rf"^[\s\-*]*{k}[^:\n]*:\**\s*(.*?)\s*$", h, re.M | re.I)
        return m.group(1).strip("* ") if m else ""
    return {"calq": get("Calendar quarter assigned"), "call_date": get("Call date"), "fiscal": get("Fiscal period reported"),
            "publisher": get("Source publisher"), "url": get("Source URL"), "tier": get("Source tier"),
            "limitation": get("Limitation"), "retrieved": get("Retrieval date")}


def first_slot(text):
    m = re.search(r"(20\d\d)\s*Q([1-4])", text or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def searches_of(o):
    s = o.get("searches") or []
    s = s if isinstance(s, list) else [str(s)]
    extra = [f"{k}: {o[k]}" for k in ("note", "notes", "webcast_note", "audio_note") if o.get(k)]
    return [str(x) for x in s] + extra


URL = re.compile(r"https?://[^\s|,;\"'()<>\]]+")
HOST = re.compile(r"\b((?:[a-z0-9][a-z0-9-]*\.)+(?:com|net|org|io|ai|gov|co|us|de|cn|tv|info|biz|app|fm|me|uk))\b", re.I)


def domains(texts):
    out = []
    for t in texts:
        for h in HOST.findall(t):
            h = h.lower()
            if h not in out:
                out.append(h)
    return out


def urls(texts):
    out = []
    for t in texts:
        for u in URL.findall(t):
            u = u.rstrip(".:")
            if u not in out:
                out.append(u)
    return out


# ---------------------------------------------------------------- inputs
universe = rd(SP / "universe.csv")
U = {u["ticker"]: u for u in universe}
assert len(universe) == 493, len(universe)

fool = {}                                                    # (tk, y, q) -> availability row + file
for base in (SP / "coverage", FC / "fool_2021" / "coverage"):
    calls = {}
    for half in (1, 2):
        for r in rd(base / f"half{half}_calls.csv"):
            if r["status"] == "ok":
                calls[(r["ticker"], int(r["calendar_year"]), int(r["calendar_quarter"]))] = norm(r["file"])
        for r in rd(base / f"half{half}_availability.csv"):
            k = (r["ticker"], int(r["calendar_year"]), int(r["calendar_quarter"]))
            if r["status"] in ("tierA", "tierB"):
                fool[k] = dict(r, file=calls[k])

results, firm_hdr = {}, {}
for p in sorted(glob.glob(str(FC / "results" / "*.json"))):
    tk = Path(p).stem
    for o in json.load(open(p, encoding="utf-8")):
        if "outcome" not in o:
            firm_hdr.setdefault(tk, {}).update(o)
            continue
        if o.get("calendar_year") is None:
            firm_hdr.setdefault(tk, {}).setdefault("site_notes", []).append(o)
            continue
        k = (tk, int(o["calendar_year"]), int(str(o["calendar_quarter"]).lstrip("Q")))
        assert k not in results, k
        results[k] = o
out_of_window = [k for k in results if (k[1], k[2]) not in QUARTERS]

# first commit date of each results log = the date its searches were run (logs carry no per-search dates)
log_date = {}
git = subprocess.run(["git", "log", "--diff-filter=A", "--format=@%as", "--name-only", "--", "sp493/full_coverage/results"],
                     capture_output=True, text=True, encoding="utf-8").stdout
d = ""
for line in git.splitlines():
    if line.startswith("@"):
        d = line[1:]
    elif line.endswith(".json"):
        log_date[Path(line).stem] = d

enc = {r["file"]: r for r in rd(COV / "encoding_repair_log.csv")}
fpe = {r["ticker"]: r for r in rd(FC / "first_public_evidence.csv")}
exceptions = {norm(r["file"]): r for r in rd(FC / "integrity_exceptions.csv")}
QUAR = sorted(norm(p) for p in glob.glob(str(FC / "quarantine" / "*.md")))
DUP_QUAR = {Path(f).name for f, r in exceptions.items() if r.get("problem", "").startswith("exact duplicate")}
QUAR_SHA = {sha(p): p for p in QUAR if Path(p).name not in DUP_QUAR}   # an exact-duplicate copy matches its kept original
disk = sorted(norm(p) for p in glob.glob(str(FC / "raw" / "*" / "*" / "*.md")))

# ---------------------------------------------------------------- eligibility
# Decisions beyond the agents' pre_ipo rows, each from evidence recorded here.
ELIGIBILITY_OVERRIDES = {
    ("GEHC", 2022, 4): ("eligible",
        "Reclassified from pre_ipo: GE HealthCare listed 2023-01-04 and held its first standalone results call for Q4 2022 "
        "on 2023-01-30, after listing (SEC 8-K exhibit https://www.sec.gov/Archives/edgar/data/1932393/000193239323000007/"
        "a4q22earningsrelease_earni.htm; transcript listed at https://seekingalpha.com/article/4574438, not accessed)"),
}
NO_CALL_FIRMS = {   # firms whose logs state they hold no quarterly earnings calls; Fool has no page for any of their slots
    "BRK.B": "Berkshire Hathaway does not hold quarterly earnings calls (annual meeting only); results via 10-Q/press release",
    "NVR": "NVR does not hold earnings calls; results via 8-K press release only",
    "EXPD": "Expeditors does not host earnings calls; answers written investor questions in 8-K filings",
    # checked 2026-11-10 (recover_phase5.py; recheck 2026-11-09): EDGAR full-text search finds no ED filing of any form
    # from 2021 to 2026 that mentions a "conference call" or "earnings call" ("webcast" only in proxy statements, i.e.
    # the annual meeting), while e.g. Exelon has 66 8-Ks mentioning a conference call; its earnings releases (e.g. 8-K,
    # Q3 2023) announce no call; no transcript for any quarter on the Fool (2021-11..2026-10 sitemaps), ROIC (404)
    # or Seeking Alpha (special webinars only)
    "ED": "Consolidated Edison does not hold quarterly earnings calls: no 2021-2026 SEC filing mentions a conference or "
          "earnings call, its earnings releases announce none, and no transcript exists on the Fool, ROIC or Seeking Alpha",
}
NO_CALL_SLOTS = {("VMRK", 2026, 2): "Q2 2026 press release states no conference call was held (AvalonBay merger); "
                                     "management presentation only",
                 # checked 2026-11-09/10 (transcript_recheck_2026-11-09.csv; recover_phase5.py)
                 **{("TROW", y, q): f"no earnings call held for {y} Q{q}: T. Rowe Price held its first-ever quarterly "
                                    "earnings call for Q1 2023 (May 2, 2023; opened by IR as 'our first quarterly earnings "
                                    "call'); before that it released results without a call"
                    for y in (2021, 2022) for q in (1, 2, 3, 4)},
                 ("NSC", 2025, 2): "no Q2 2025 earnings call: Norfolk Southern cancelled it after announcing the Union "
                                   "Pacific merger and held a joint merger investor call instead (Q2 2025 results release, "
                                   "SEC 8-K exhibit d17753dex991.htm)",
                 ("SOLV", 2024, 1): "no Q1 2024 earnings call: Solventum's Apr 23, 2024 notice announced only a carve-out "
                                    "results release and materials for Q1 2024 (released May 9, 2024, just after the 3M "
                                    "spin-off); no call or webcast",
                 ("TECH", 2026, 2): "no Q4 FY2026 earnings call: Bio-Techne's results release (8-K, Aug 12, 2026) says it no "
                                    "longer holds investor conference calls for quarterly results because of the Merck "
                                    "KGaA transaction",
                 # checked 2026-11-05: results releases say Kenvue will not host a call (pending Kimberly-Clark deal);
                 # the 8-Ks carry the press release only, no prepared-remarks script
                 **{("KVUE", y, q): f"no earnings call held for {y} Q{q}: the results release states Kenvue will not "
                                    "host a quarterly conference call (pending Kimberly-Clark transaction); no prepared "
                                    "remarks published (8-K exhibit is the press release only)"
                    for y, q in ((2025, 4), (2026, 1), (2026, 2))}}
NOT_YET_PUBLIC = {"VYLR"}    # listed 2026-10-01, after the window: no slot falls on or after its listing
CEG_NOTE = ("Boundary checked 2026-11-04: CEG listed 2022-02-02; web searches found no standalone Constellation call for "
            "Q4 2021 (that quarter was reported under Exelon), so the slot stays pre_ipo")


def eligibility(k):
    tk = k[0]
    if k in ELIGIBILITY_OVERRIDES:
        return ELIGIBILITY_OVERRIDES[k]
    if tk in NO_CALL_FIRMS:
        return "not_applicable", NO_CALL_FIRMS[tk]
    if k in NO_CALL_SLOTS:
        return "not_applicable", NO_CALL_SLOTS[k]
    o = results.get(k)
    if o and o["outcome"] == "pre_ipo":
        fp = firm_hdr.get(tk, {}).get("first_public_date", "")
        status = "not_yet_public" if tk in NOT_YET_PUBLIC else "pre_ipo"
        note = f"first public/listing date {fp}: " + "; ".join(searches_of(o))[:400]
        if k == ("CEG", 2021, 4):
            note += "; " + CEG_NOTE
        return status, note
    return "eligible", ""


# ---------------------------------------------------------------- integrity dispositions
NAME_TOKENS = {"cor": ["amerisourcebergen", "cencora"], "ccl": ["carnival"], "cost": ["costco"], "mdlz": ["mondel"],
               "skyd": ["paramount", "skydance"], "smci": ["super micro", "supermicro"], "sna": ["snap-on"], "amgn": ["amgen"]}
ORIGINAL_FLAGS = [   # the 35 files integrity_check.py flagged before this reconciliation (2026-11-04 baseline run)
    *[f"official_text/cor/COR_FY23_Q3_official_text.md"],
    *[f"secondary_verbatim/cor/COR_{p}_secondary_verbatim.md" for p in ("FY21_Q4", "FY22_Q1", "FY22_Q2", "FY22_Q3", "FY22_Q4", "FY23_Q2")],
    "secondary_verbatim/ccl/CCL_FY26_Q2_secondary_verbatim.md",
    *[f"secondary_verbatim/cost/COST_{p}_secondary_verbatim.md" for p in ("FY21_Q3", "FY21_Q4")],
    *[f"secondary_verbatim/mdlz/MDLZ_{p}_secondary_verbatim.md" for p in
      ("2022_Q1", "2022_Q3", "2023_Q2", "2023_Q4", "2024_Q1", "2024_Q2", "2024_Q3", "2024_Q4", "2025_Q2", "2025_Q3",
       "2025_Q4", "2026_Q1", "2026_Q2")],
    *[f"secondary_verbatim/skyd/SKYD_{p}_secondary_verbatim.md" for p in ("Q32025", "Q42025")],
    *[f"secondary_verbatim/smci/SMCI_{p}_secondary_verbatim.md" for p in ("FY22_Q2", "FY22_Q3", "FY22_Q4", "FY24_Q1", "FY26_Q1", "FY26_Q3")],
    "secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim.md",
    *[f"secondary_verbatim/amgn/AMGN_{p}_secondary_verbatim.md" for p in ("2025_Q1", "2025_Q3", "2026_Q1")],
]
assert len(ORIGINAL_FLAGS) == 35
REJECT = {}       # file -> reason the file cannot be canonical
disp_rows = []
for rel in ORIGINAL_FLAGS:
    f = f"sp493/full_coverage/raw/{rel}"
    firm = rel.split("/")[1]
    _, _, b = body_of(f)
    low = b.lower()
    hits = {t: low.count(t) for t in NAME_TOKENS[firm]}
    first = min((low.find(t) for t in NAME_TOKENS[firm] if t in low), default=-1)
    words = len(b.split())
    ev = f"{words} words; mentions {hits}; first company mention at character {first}"
    if firm == "amgn":
        why = "empty body (header only)" if words == 0 else f"{words}-word fragment (truncated extraction)"
        disp_rows.append((f, "no body" if words == 0 else f"short {words} words", "invalid_" + ("empty" if words == 0 else "truncated"),
                          ev, "rejected (kept on disk); slot re-fetched by recover_phase1.py as *_refetch.md"))
        REJECT[f] = why
        continue
    reason = {"cor": "company called itself AmerisourceBergen until its 2023 rename to Cencora; the checker's whole-word "
                     "token 'amerisource' did not match 'amerisourcebergen' (alias now added)",
              "ccl": "correct company: first naming of Carnival falls after the first 6,000 characters",
              "cost": "correct company (Richard Galanti, Costco CFO); first naming of Costco falls after the first 6,000 characters",
              "mdlz": "correct company: the name is published as mojibake 'MondelÄ“z', so the token 'mondelez' never matches; "
                      "encoding handled in encoding_repair_log.csv",
              "skyd": "correct company: post-merger Paramount Skydance calls; the company calls itself Paramount (alias now added)",
              "smci": "correct company: the company calls itself Super Micro (alias now added)",
              "sna": "correct company (Snap-on named in the text; the checker splits the hyphenated name); separately the "
                     "source begins at the Q&A, so the file is partial"}[firm]
    effect = "valid transcript; no change" if firm != "sna" else "partial source; slot partial_only (as logged)"
    disp_rows.append((f, "company name absent from first 6,000 characters", "false_positive_name_check", f"{ev}. {reason}", effect))
EXTRA = [
    ("sp493/full_coverage/raw/secondary_verbatim/cprt/CPRT_FY26_Q4_secondary_verbatim.md", "manual: stray non-transcript line",
     "contaminated", "body line 1 is an agent tool call 'default_api:view_file{AbsolutePath:/tmp/agy-runs/.../audio.mp3 ...}' "
     "before the operator's turn. The re-fetched ROIC page (2026-11-04) contains the same line, so ROIC's text appears "
     "agent-generated from audio rather than a verbatim transcript; left unedited",
     "rejected (kept on disk); replaced by the MarketBeat/Quartr transcript (recover_phase1.py)"),
    ("sp493/full_coverage/raw/secondary_verbatim/mchp/MCHP_FY23_Q2_secondary_verbatim.md", "header: source begins mid-CFO remarks",
     "truncated_start", "body begins mid-sentence ('Was a record $814.4 million') in the CFO's prepared remarks; MarketBeat's "
     "own text starts there, and ROIC's text starts at the same point after a '[Technical Difficulty]' marker, so the "
     "opening is missing from the call record", "partial material; slot partial_only (recover_phase1.py)"),
    ("sp493/full_coverage/raw/official_text/tel/TEL_FY23_Q2_official_text.md", "orphan file (no log names it)",
     "partial_official_script", "official prepared-remarks script only, header says PARTIAL and points to the logged MarketBeat "
     "full transcript", "kept as an alternate; the complete MarketBeat file is canonical"),
    *[(f"sp493/full_coverage/raw/secondary_verbatim/amcr/AMCR_{p}_secondary_verbatim.md", "orphan file (no log names it)",
       "valid_unlogged_file", "complete MarketBeat transcript saved after the slot was logged; the log now names it",
       "canonical (results log corrected)") for p in ("FY25_Q4", "FY26_Q2")],
    *[(f"sp493/full_coverage/raw/secondary_verbatim/amcr/AMCR_{p}_secondary_verbatim.md", "orphan file (no log names it)",
       "valid_unlogged_file", "complete MarketBeat transcript for a slot that also has an official IR transcript",
       "alternate only (official transcript is canonical)") for p in ("FY25_Q2", "FY25_Q3", "FY26_Q1", "FY26_Q3")],
    *[(f"sp493/full_coverage/raw/secondary_verbatim/vrsn/{Path(p).name}", "orphan file (VRSN results log missing)",
       "valid_unlogged_file", "complete MarketBeat transcript; VRSN results log rebuilt from the file headers",
       "canonical (VRSN.json created)") for p in sorted(glob.glob(str(FC / "raw/secondary_verbatim/vrsn/*.md")))],
    # 2026-11-05: files flagged by the recovery-3 sweep and by the stricter opening / LLM-text screen
    *[(f"sp493/full_coverage/raw/secondary_verbatim/cohr/COHR_FY22_Q{n}_secondary_verbatim.md",
       "company name absent from first 6,000 characters", "false_positive_name_check",
       "correct company: Coherent Corp. was II-VI Incorporated until its September 2022 rename, and the call names II-VI",
       "valid transcript; no change") for n in (2, 3, 4)],
    ("sp493/full_coverage/raw/secondary_verbatim/mpwr/MPWR_2024_Q3_secondary_verbatim.md",
     "company name absent from first 6,000 characters", "false_positive_name_check",
     "correct company: Monolithic Power Systems calls itself MPS ('the MPS Third Quarter 2024 Earnings Webinar')",
     "valid transcript; no change"),
    ("sp493/full_coverage/raw/secondary_verbatim/sna/SNA_2025_Q1_secondary_verbatim_roic.md",
     "no call opening in first 1,500 characters", "truncated_start",
     "ROIC text begins at the operator's Q&A hand-off; prepared remarks missing (Snap-on named later in the text)",
     "partial material; slot partial_only (fix_screen_defects.py)"),
    ("sp493/full_coverage/raw/secondary_verbatim/amgn/AMGN_2025_Q4_secondary_verbatim.md",
     "no call opening in first 1,500 characters", "truncated_start",
     "MarketBeat/Quartr text begins mid-Q&A at 00:52:27, 1,953 words", "partial material; slot partial_only (fix_screen_defects.py)"),
    ("sp493/full_coverage/raw/secondary_verbatim/amgn/AMGN_2026_Q2_secondary_verbatim.md",
     "manual: opening screen review", "truncated_start",
     "MarketBeat/Quartr text begins mid-Q&A at about 00:33, 4,819 words", "partial material; slot partial_only (fix_screen_defects.py)"),
    ("sp493/full_coverage/raw/secondary_verbatim/irm/IRM_2025_Q1_secondary_verbatim.md",
     "no call opening in first 1,500 characters", "truncated_start",
     "MarketBeat/Quartr text begins mid-way through the CEO's prepared remarks; operator and IR introduction missing",
     "partial material; slot partial_only (fix_screen_defects.py)"),
    ("sp493/full_coverage/raw/secondary_verbatim/bsx/BSX_2025_Q4_secondary_verbatim.md",
     "no call opening in first 1,500 characters", "truncated_start",
     "source text begins mid-CFO remarks ('$0.06, grew 22%'); the file header already says PARTIAL",
     "partial material; slot partial_only (as logged)"),
    ("sp493/full_coverage/raw/secondary_verbatim/ldos/LDOS_2025_Q2_secondary_verbatim.md",
     "no call opening in first 1,500 characters", "false_positive_opening_check",
     "source text starts with the pre-call hold music transcribed by the provider; the operator's welcome, IR "
     "introduction, prepared remarks and Q&A follow in full", "valid transcript; no change"),
]
for f, flag, dsp, ev, eff in EXTRA:
    disp_rows.append((f, flag, dsp, ev, eff))
    if eff.startswith("rejected"):
        REJECT[f] = ev
for f in QUAR:
    ex = exceptions.get(f"sp493/full_coverage/raw/{'official_text' if 'official' in f else 'secondary_verbatim'}/"
                        f"{Path(f).name.split('_')[0].lower()}/{Path(f).name}", {})
    disp_rows.append((f, "quarantined before this reconciliation", "wrong_company_quarantined", ex.get("problem", ""),
                      "never counted; see quarantine_manifest.csv"))
# Encoding requires_review files read by hand (2026-11-10) and accepted: every remaining marker is punctuation or an
# accented letter inside a name (apostrophes, ellipses, 'Ørsted', 'vis-à-vis'); every word is intact, so the AI
# measure is unaffected. The file is used as saved.
ENCODING_ACCEPTED = {
    "sp493/full_coverage/raw/secondary_verbatim/peg/PEG_2022_Q2_secondary_verbatim.md":
        "2 encoding markers left (curly apostrophes, ellipses and 'Ørsted' shown as mojibake); words intact",
    "sp493/full_coverage/raw/secondary_verbatim/rvty/RVTY_2024_Q3_secondary_verbatim.md":
        "1 encoding marker left ('vis-à-vis' shown as mojibake); words intact",
}
for f, r in enc.items():
    if r["decision"] == "requires_review" and f not in ENCODING_ACCEPTED:
        REJECT[f] = "encoding: " + r["reason"]
for f, why in ENCODING_ACCEPTED.items():
    disp_rows.append((f, "encoding markers remain after repair", "accepted_with_encoding_note", why,
                      "canonical; encoding_status stays requires_review in the ledger as a visible note"))
with open(FC / "integrity_dispositions.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["file", "flag", "disposition", "evidence", "ledger_effect"])
    w.writerows(disp_rows)

# ---------------------------------------------------------------- quarantine manifest
quar_rows = []
for f in QUAR:
    name = Path(f).name
    tier = "official_text" if "_official_text" in name else "secondary_verbatim"
    orig = f"sp493/full_coverage/raw/{tier}/{name.split('_')[0].lower()}/{name}"
    h = header(f)
    replacement = orig if os.path.exists(orig) and sha(orig) != sha(f) else ""
    quar_rows.append({"quarantined_file": f, "original_path": orig, "slot": h["calq"], "fiscal_period": h["fiscal"],
                      "problem": exceptions.get(orig, {}).get("problem", ""), "sha256": sha(f),
                      "replaced_by": replacement, "replacement_sha256": sha(replacement) if replacement else "",
                      "counted_as_complete": "no"})
with open(COV / "quarantine_manifest.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(quar_rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(quar_rows)

# ---------------------------------------------------------------- candidates per slot
cands = collections.defaultdict(list)
referenced = set()


def add(k, **c):
    cands[k].append(c)


for k, o in results.items():
    f = norm(o.get("file"))
    if f:
        referenced.add(f)
    if o["outcome"] == "new_complete":
        add(k, origin="results", quality=o["transcript_quality"], file=f, publisher=o.get("source_publisher", ""),
            url=o.get("source_url", ""), call_date=o.get("call_date", ""), fiscal=o.get("fiscal_period_label", ""), complete=True)
    elif f:
        add(k, origin="results", quality="partial", file=f, publisher=o.get("source_publisher", ""),
            url=o.get("source_url", ""), call_date=o.get("call_date", ""), fiscal=o.get("fiscal_period_label", ""), complete=False)
    pf = norm(o.get("official_partial_file"))
    if pf:
        referenced.add(pf)
        add(k, origin="results", quality="partial", file=pf, publisher="company IR (partial)", url=o.get("official_script_url", ""),
            call_date=o.get("call_date", ""), fiscal=o.get("fiscal_period_label", ""), complete=False)
orphans = [f for f in disk if f not in referenced]
for f in orphans:
    h = header(f)
    s = first_slot(h["calq"])
    folder = f.split("/")[4]
    k = (next((t for t, u in U.items() if u["folder"] == folder), folder.upper()), *s)
    part = "PARTIAL" in (h["limitation"] + body_of(f)[0]).upper()
    add(k, origin="orphan", quality="partial" if part else ("official_verbatim" if "/official_text/" in f else "secondary_verbatim"),
        file=f, publisher=h["publisher"], url=h["url"], call_date=h["call_date"], fiscal=h["fiscal"], complete=not part)
for k, r in fool.items():
    add(k, origin="fool_tierA" if r["status"] == "tierA" else "fool_tierB",
        quality="secondary_verbatim" if r["status"] == "tierA" else "llm_summary_only", file=r["file"],
        publisher="The Motley Fool (verbatim layout)" if r["status"] == "tierA" else "The Motley Fool (LLM layout, Tier B)",
        url=r["url"], call_date=r["call_date"], fiscal=r["period_label"], complete=r["status"] == "tierA")


MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                        "September", "October", "November", "December"], 1)}


def fool_mismatch(c, k):
    """Fool files record their own slot and call date; a file holding a different call than the slot's page cannot count.
    (The 2021 Q1-Q3 pull named files by Fool's fiscal label, so two pages with the same, mislabelled label collided.)"""
    h = Path(c["file"]).read_text(encoding="utf-8", errors="replace")[:1500]
    m = re.search(r"Calendar quarter[^:\n]*:\**\s*(20\d\d)\s*Q([1-4])", h)
    d = re.search(r"call held (\w+) (\d{1,2}), (20\d\d)", h)
    held = f"{d.group(3)}-{MONTHS.get(d.group(1), 0):02d}-{int(d.group(2)):02d}" if d else ""
    if m and (int(m.group(1)), int(m.group(2))) != k[1:]:
        return (f"file holds the {m.group(1)} Q{m.group(2)} call (held {held or '?'}): overwritten by a page with the same "
                f"Fool fiscal label; this slot's page {c['url']} (call {c['call_date']}) is not on disk")
    if held and c["call_date"] and held != c["call_date"]:
        return f"file holds the call of {held}, not this slot's call of {c['call_date']}"
    return ""


def problems(c, k):
    f = c["file"]
    if not f or not os.path.exists(f):
        return "file missing"
    if "/quarantine/" in f or sha(f) in QUAR_SHA:
        return "quarantined"
    if c["origin"] in ("fool_tierA", "fool_tierB"):
        return fool_mismatch(c, k)
    return REJECT.get(f, "")


ORIGIN_RANK = {"fool_tierA": 0, "results": 1, "orphan": 2, "fool_tierB": 3}

# ---------------------------------------------------------------- ledger rows
rows = []
for u in universe:
    tk = u["ticker"]
    for y, q in QUARTERS:
        k = (tk, y, q)
        o = results.get(k)
        el, el_note = eligibility(k)
        cs = cands.get(k, [])
        for c in cs:
            c["problem"] = problems(c, k)
        good = sorted((c for c in cs if c["complete"] and not c["problem"] and c["quality"] in PRIORITY),
                      key=lambda c: (PRIORITY[c["quality"]], ORIGIN_RANK[c["origin"]]))
        canon = good[0] if good and el == "eligible" else None
        alts = [c for c in cs if c is not canon]
        srch = searches_of(o) if o else []
        if not o and k in fool:
            srch = [f"Fool sitemap discovery: {fool[k]['status']} page {fool[k]['url']}"]
        notes, reason = [], ""
        if el_note:
            notes.append(el_note)
        if o and o.get("reconciliation"):
            rc = o["reconciliation"]
            notes.append(f"results log corrected {rc['date']}: was {rc['previous_outcome'] or 'absent'}; {rc['reason']}")
        for h in (o or {}).get("history", []):
            notes.append(f"{h['phase']} {h['date']}: was {h['previous_outcome'] or 'absent'}; {h['reason']}")
        partial = [c for c in cs if c["quality"] == "partial" and not c["problem"]]
        tierb = [c for c in cs if c["origin"] == "fool_tierB" and not c["problem"]]
        rejected = [c for c in cs if c["problem"] and c["origin"] != "fool_tierB"]
        if el != "eligible":
            status, quality = "", "none"
        elif canon:
            status = "existing_complete" if canon["origin"] == "fool_tierA" else "new_complete"
            quality = canon["quality"]
            if canon["origin"] == "orphan":
                notes.append("canonical file exists on disk but no results row names it")
        else:
            outcome = o["outcome"] if o else ""
            if any(c["problem"] == "quarantined" for c in rejected) or (o and o.get("quarantined_file")):
                status = "quarantined"
                reason = (o or {}).get("reconciliation", {}).get("reason", "only candidate file is quarantined")
            elif rejected or outcome == "requires_review":
                status = "requires_review"
                reason = "; ".join(f"{Path(c['file']).name}: {c['problem']}" for c in rejected) or (
                    (o.get("note") or o.get("notes") or srch[-1]) if o else "")
            elif outcome == "partial_only" or partial:
                status = "partial_only"
                lim = [header(c["file"])["limitation"] for c in partial if c["file"].startswith("sp493/full_coverage/raw/")]
                reason = "only partial material found: " + ("; ".join(x for x in lim if x) or (srch[-1] if srch else ""))
            elif outcome == "audio_available":
                status = "audio_available"
                reason = f"official audio/webcast openly available but no text transcript: {o.get('audio_url', '')}"
            elif outcome == "unavailable_online":
                status = "unavailable_online"
                gated = [s for s in srch if re.search(r"terms|tos|paywall|gated|login|subscri|403|cloudflare|forbid", s, re.I)]
                reason = ("no complete, publicly accessible transcript found in the official IR and secondary sources searched"
                          + (f"; {len(gated)} source(s) skipped as gated or terms-restricted" if gated else ""))
            else:
                status = "needs_manual_obtainment"
                reason = "no search recorded for this slot (reclassified as eligible during reconciliation)" \
                    if k in ELIGIBILITY_OVERRIDES else "no search recorded"
            quality = "partial" if partial else ("llm_summary_only" if tierb else "none")
        if status and status not in COMPLETE:
            notes.append(reason)
        ref = canon or (partial[0] if partial else None) or (tierb[0] if tierb else None) or {}
        call_date = (canon or {}).get("call_date") or (o or {}).get("call_date") or ref.get("call_date", "") or (
            fool[k]["call_date"] if k in fool else "")
        fiscal = (canon or {}).get("fiscal") or (o or {}).get("fiscal_period_label") or ref.get("fiscal", "") or (
            fool[k]["period_label"] if k in fool else "")
        if k == ("GEHC", 2022, 4):
            call_date, fiscal = "2023-01-30", "2022_Q4"
        e = enc.get((canon or {}).get("file", ""), {})
        if e:
            notes.append(f"encoding: {e['reason']} (raw file unchanged; repaired copy {e['repaired_file']})")
        if canon and canon["origin"] == "results":
            lim = header(canon["file"])["limitation"] if canon["file"].startswith("sp493/full_coverage/raw/") else ""
            if re.search(r"truncat|no q&a|machine-generated", lim, re.I):
                notes.append("source limitation: " + lim[:240])
        alt_urls = [c["url"] for c in alts if c["url"] and c["url"] != (canon or {}).get("url")]
        rows.append({
            "ticker": tk, "security": u["security"], "cik": u["cik"], "assigned_half": u["assigned_half"],
            "calendar_year": y, "calendar_quarter": q, "fiscal_period_label": fiscal, "call_date": call_date,
            "eligibility_status": el, "coverage_status": status, "transcript_quality": quality,
            "canonical_file": (canon or {}).get("file", ""), "source_publisher": (canon or {}).get("publisher", ""),
            "source_url": (canon or {}).get("url", ""), "secondary_source_url": "; ".join(dict.fromkeys(alt_urls)),
            "search_evidence": " | ".join(srch), "notes": " || ".join(n for n in notes if n),
            "alternate_files": "; ".join(f"{c['file']} [{c['origin']}, {c['quality']}{', ' + c['problem'] if c['problem'] else ''}]"
                                         for c in alts if c["file"]),
            "results_outcome": (o or {}).get("outcome", ""), "encoding_status": e.get("decision", ""),
            "encoding_repaired_file": e.get("repaired_file", ""),
            "audio_url": (o or {}).get("audio_url", ""), "unresolved_reason": reason if status not in COMPLETE else "",
        })

FIELDS = list(rows[0])
with open(COV / "full_transcript_coverage.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

# ---------------------------------------------------------------- checks the report must be able to state
assert len(rows) == 493 * 22 == len({(r["ticker"], r["calendar_year"], r["calendar_quarter"]) for r in rows})
for r in rows:
    if r["coverage_status"] in COMPLETE:
        f = r["canonical_file"]
        assert f and os.path.exists(f) and "/quarantine/" not in f and sha(f) not in QUAR_SHA, r
        assert REJECT.get(f) is None, r
    if r["eligibility_status"] == "eligible":
        assert r["coverage_status"], r
    else:
        assert not r["coverage_status"] and not r["canonical_file"], r
canon_files = collections.Counter(r["canonical_file"] for r in rows if r["canonical_file"])
assert all(v == 1 for v in canon_files.values()), [f for f, v in canon_files.items() if v > 1]

elig = [r for r in rows if r["eligibility_status"] == "eligible"]
unres = [r for r in elig if r["coverage_status"] not in COMPLETE]
dup_dates = collections.defaultdict(list)
for r in elig:
    if r["coverage_status"] in COMPLETE and r["call_date"]:
        dup_dates[(r["ticker"], r["call_date"])].append(f"{r['calendar_year']}Q{r['calendar_quarter']}")
dup_dates = {k: v for k, v in dup_dates.items() if len(v) > 1}

# ---------------------------------------------------------------- search log
STATUS_NEXT = {
    "unavailable_online": "Manual obtainment: institutional transcript database (S&P Capital IQ, FactSet, LSEG/Refinitiv "
                          "StreetEvents, Bloomberg) or a direct request to company IR; then save with full metadata header",
    "needs_manual_obtainment": "Manual obtainment: institutional transcript database or company IR; official webcast replay "
                               "if still archived (machine transcription)",
    "partial_only": "Seek the missing part (Q&A or prepared remarks) from an institutional database or company IR; keep the "
                    "partial file as an alternate",
    "audio_available": "Phase 4: machine-transcribe the openly available official audio (faster-whisper; label "
                       "official_machine_transcript) from audio_url",
    "requires_review": "Manual review of the candidate/source named in the reason; re-fetch where the file is defective and "
                       "re-run integrity_check.py and encoding_repair.py",
    "quarantined": "Re-fetch the call from the logged source_url (the saved file was another company's text) and re-run "
                   "integrity_check.py",
}
log_rows = []
PROBE = {(x["ticker"], x["calendar_year"], x["calendar_quarter"]): x for x in rd(COV / "audio_probe.csv")}     if (COV / "audio_probe.csv").exists() else {}
AUDIO_NEXT = {"player_page_no_media": "Manual browser download: the official webcast page plays the replay only through "
                                      "its JavaScript player (no openly linked file); a person can open the replay and, "
                                      "if the site offers a download, save it for local transcription",
              "player_page_registration": "Manual browser download: the official webcast requires a registration form "
                                          "(not submitted by automation); a person can register and save the replay",
              "unavailable": "Official recording URL returned an error when probed; check the IR site for a moved replay"}


def next_action(r):
    if r["coverage_status"] == "audio_available":
        pr = PROBE.get((r["ticker"], r["calendar_year"], r["calendar_quarter"]), {})
        return AUDIO_NEXT.get(pr.get("kind"), STATUS_NEXT["audio_available"])
    return STATUS_NEXT[r["coverage_status"]]


# Recovery-phase attempts that did not end in an accepted transcript live only in recovery_log.csv: add them to the
# slot's search record (slot rows, plus the firm's listing pages), and say plainly when a host refused the request.
REC_SLOT, REC_FIRM = collections.defaultdict(list), collections.defaultdict(list)
for x in (rd(COV / "recovery_log.csv") if (COV / "recovery_log.csv").exists() else []):
    if not x["url"] or not x["phase"].startswith("recovery-"):
        continue
    st = x["http_status"]
    res = (f"HTTP {st} refused, not searched" if st in ("403", "429", "503", "-1")
           else f"HTTP {st}: {x['outcome']}" + (f" ({x['note'][:80]})" if x["note"] and x["outcome"] == "rejected" else ""))
    s = f"{x['date']} {x['phase']} {x['action']}: {x['url']} {res}"
    if x["calendar_year"]:
        REC_SLOT[(x["ticker"], x["calendar_year"], str(x["calendar_quarter"]).lstrip("Q"))].append((s, st, x["url"]))
    else:
        REC_FIRM[x["ticker"]].append((s, st, x["url"]))


def refused_hosts(tk, k):
    """Hosts whose most recent answer for this firm/slot was a refusal (so the source was never actually searched)."""
    last = {}
    for s, st, url in REC_FIRM[tk] + REC_SLOT[k]:
        h = urlparse(url).netloc
        if h:
            last[h] = st
    return sorted(h for h, st in last.items() if st in ("403", "429", "503", "-1"))


for r in unres:
    k = (r["ticker"], r["calendar_year"], r["calendar_quarter"])
    o = results.get(k, {})
    srch = searches_of(o) if o else [s for s in r["search_evidence"].split(" | ") if s]
    srch = srch + [s for s, _, _ in REC_FIRM[r["ticker"]]] + [s for s, _, _ in REC_SLOT[k]]
    refused = refused_hosts(r["ticker"], k)
    if k in ELIGIBILITY_OVERRIDES:
        srch = ["WebSearch 2026-11-04 'GE HealthCare fourth quarter 2022 earnings call ...': SEC 8-K exhibit (results "
                "release) and Seeking Alpha transcript listing found; no openly accessible full transcript fetched"]
        when = TODAY
    else:
        when = log_date.get(r["ticker"], TODAY)
    log_rows.append({"ticker": r["ticker"], "security": r["security"], "calendar_year": r["calendar_year"],
                     "calendar_quarter": r["calendar_quarter"], "fiscal_period_label": r["fiscal_period_label"],
                     "call_date": r["call_date"], "coverage_status": r["coverage_status"],
                     "transcript_quality": r["transcript_quality"], "searches": " | ".join(srch),
                     "domains_checked": "; ".join(domains(srch + [r["secondary_source_url"]])),
                     "urls_checked": "; ".join(urls(srch + [o.get("source_url", ""), o.get("audio_url", ""), r["secondary_source_url"]])),
                     "date_searched": when, "result": r["unresolved_reason"],
                     "next_action": next_action(r) + (f"; first retry {', '.join(refused)}, which refused the automated "
                                                      "request (HTTP 403/429) so it was never actually searched for this "
                                                      "slot" if refused else "")})
with open(COV / "transcript_source_search_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(log_rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(log_rows)
LOG = {(x["ticker"], x["calendar_year"], x["calendar_quarter"]): x for x in log_rows}

# ---------------------------------------------------------------- manual-obtainment queue (phase 4)
GATED = re.compile(r"https?://[^\s|;,]*(seekingalpha|gurufocus|insidermonkey|bloomberg|factset|capitaliq|refinitiv|"
                   r"tickertrends|investing\.com|equibles|alphaspread)[^\s|;,]*", re.I)
firm_open = collections.Counter(r["ticker"] for r in unres)


def missing_material(r):
    s, why = r["coverage_status"], (r["unresolved_reason"] + " " + r["notes"]).lower()
    if s in ("unavailable_online", "needs_manual_obtainment"):
        return "entire call transcript"
    if s == "audio_available":
        return "text of the call (official replay exists but is not openly downloadable for transcription)"
    if s == "partial_only":
        if re.search(r"begins at the q&a|prepared remarks missing|begins mid|opening", why):
            return "prepared remarks / opening (Q&A on file)"
        if re.search(r"q&a (not included|missing|omitted|unavailable)|prepared[- ]remarks (only|script)|no q&a", why):
            return "Q&A session (prepared remarks on file)"
        return "missing part of the call (partial file on disk; see reason)"
    return "human decision on the candidate file or source named in the reason"


def action_for(r):
    s = r["coverage_status"]
    if s == "audio_available":
        return "manual browser download"
    if s in ("requires_review", "quarantined"):
        return "human review decision"
    if GATED.search(r["search_evidence"] + " " + r["secondary_source_url"]):
        return "institutional database"
    return "company IR request"


def why_not_automated(r, act):
    if act == "manual browser download":
        pr = PROBE.get((r["ticker"], r["calendar_year"], r["calendar_quarter"]), {})
        return ("official replay is served only through a registration form, which automation does not submit"
                if pr.get("kind") == "player_page_registration" else
                "official replay plays only inside a JavaScript webcast player with no openly linked file")
    if act == "human review decision":
        return "the evidence on file conflicts or a file is damaged; deciding needs a judgment, not more search"
    if act == "institutional database":
        return "the only sources found that list the transcript are paywalled, login-gated or forbid automated access"
    return "no openly accessible transcript found on the official IR site, SEC filings or the open secondary sources searched"


def best_url(r):
    g = GATED.search(r["search_evidence"] + " " + r["secondary_source_url"])
    lg = LOG[(r["ticker"], r["calendar_year"], r["calendar_quarter"])]
    first = (lg["urls_checked"].split("; ") or [""])[0]
    return r["audio_url"] or (g.group(0) if g else "") or first


queue_rows = []
for r in unres:
    act = action_for(r)
    yq = r["calendar_year"] * 10 + r["calendar_quarter"]
    conc = firm_open[r["ticker"]] / 22                       # share of the window this firm is missing
    score = round(2 * conc + (1 if yq >= 20224 else 0) + (0.5 if act == "manual browser download" else 0), 3)
    queue_rows.append({"priority_score": score, "ticker": r["ticker"], "company": r["security"],
                       "calendar_quarter": f"{r['calendar_year']} Q{r['calendar_quarter']}",
                       "fiscal_period": r["fiscal_period_label"], "call_date": r["call_date"] or "unknown",
                       "coverage_status": r["coverage_status"], "missing_material": missing_material(r),
                       "best_known_url": best_url(r), "action": act, "why_not_automated": why_not_automated(r, act),
                       "firm_unresolved_quarters": firm_open[r["ticker"]], "reason": r["unresolved_reason"]})
queue_rows.sort(key=lambda x: (-x["priority_score"], x["ticker"], x["calendar_quarter"]))
with open(COV / "manual_obtainment_queue.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(queue_rows[0]) if queue_rows else ["priority_score"], lineterminator="\n")
    w.writeheader()
    w.writerows(queue_rows)

# ---------------------------------------------------------------- missing-by-quarter report
by_q = collections.defaultdict(list)
for r in rows:
    by_q[(r["calendar_year"], r["calendar_quarter"])].append(r)


def qcounts(rs):
    c = collections.Counter(r["coverage_status"] for r in rs if r["eligibility_status"] == "eligible")
    e = collections.Counter(r["eligibility_status"] for r in rs)
    return {"eligible": e["eligible"], "complete": c["existing_complete"] + c["new_complete"], "partial": c["partial_only"],
            "audio": c["audio_available"], "review": c["requires_review"] + c["quarantined"],
            "manual": c["unavailable_online"] + c["needs_manual_obtainment"], "pre_ipo": e["pre_ipo"] + e["not_yet_public"],
            "not_applicable": e["not_applicable"]}


def cell(s):
    return str(s).replace("|", "/").replace("\n", " ")


md = ["# S&P 493 earnings-call transcripts: missing by quarter (2021 Q1 - 2026 Q2)", "",
      f"Built {TODAY} by `sp493/full_coverage/build_final_ledger.py` from `sp493/coverage/full_transcript_coverage.csv`.", "",
      "## Method and source hierarchy", "",
      "Expected panel: the 493 firms in `sp493/universe.csv` x 22 calendar quarters (2021 Q1 - 2026 Q2) = 10,846 slots. "
      "A slot is the firm's main quarterly results call whose fiscal quarter maps to that calendar quarter "
      "(mapping as recorded by the Fool pull and the agent logs, which used the call date and fiscal year-end).", "",
      "Eligibility: `pre_ipo` / `not_yet_public` for quarters before a firm's first reported quarter as a listed company "
      "(listing evidence in the results-log headers and `first_public_evidence.csv`); `not_applicable` where the company "
      "holds no earnings call (Berkshire Hathaway, NVR, Expeditors; Vivmark Residential 2026 Q2). Ineligible slots are "
      "never called missing.", "",
      "One canonical transcript per eligible slot, in this order: (1) official company transcript text; (2) official "
      "captions or official machine transcript; (3) complete public secondary verbatim transcript (existing Motley Fool "
      "Tier A first, then MarketBeat/Quartr, ROIC and similar); (4) none. Fool Tier B (LLM-layout) pages, summaries and "
      "excerpts never count as complete. Other copies of the same call are kept as alternates, not counted twice.", "",
      "**\"Missing\" means no complete, publicly accessible transcript was found after the documented search** (official IR "
      "site and feeds, SEC 8-K exhibits, web search, then public secondary sites whose terms allow access). Sources behind "
      "logins, paywalls or terms that forbid automated access were not used. Full search text for every slot below is in "
      "`sp493/coverage/transcript_source_search_log.csv`.", "",
      "Groups: **Needs manual obtainment** (`unavailable_online`, `needs_manual_obtainment`), **Partial only**, "
      "**Audio available** (official audio, no text), **Requires review** (`requires_review`, `quarantined`: defective, "
      "contaminated, encoding-damaged or quarantined candidate files, or unclear completeness/period mapping).", "",
      "## Totals by quarter", "",
      "| Quarter | Eligible | Complete | Partial | Audio | Review | Manual | Pre-IPO / not yet public | No call held |",
      "|---|---|---|---|---|---|---|---|---|"]
for yq in QUARTERS:
    c = qcounts(by_q[yq])
    md.append(f"| {yq[0]} Q{yq[1]} | {c['eligible']} | {c['complete']} | {c['partial']} | {c['audio']} | {c['review']} | "
              f"{c['manual']} | {c['pre_ipo']} | {c['not_applicable']} |")
c = qcounts(rows)
md.append(f"| **All** | {c['eligible']} | {c['complete']} | {c['partial']} | {c['audio']} | {c['review']} | {c['manual']} | "
          f"{c['pre_ipo']} | {c['not_applicable']} |")
for yq in QUARTERS:
    rs = by_q[yq]
    c = qcounts(rs)
    md += ["", f"## {yq[0]} Q{yq[1]}", "",
           f"Eligible {c['eligible']} · complete {c['complete']} · partial {c['partial']} · audio only {c['audio']} · "
           f"requires review {c['review']} · unavailable/manual {c['manual']} · pre-IPO/not yet public {c['pre_ipo']} · "
           f"no call held {c['not_applicable']}"]
    for title, sts in GROUPS:
        g = sorted((r for r in rs if r["coverage_status"] in sts), key=lambda r: r["ticker"])
        md += ["", f"### {title} ({len(g)})", ""]
        if not g:
            md.append("None.")
            continue
        md += ["| Ticker | Company | Fiscal period | Call date | Status | Search evidence | URLs checked | Unresolved reason |",
               "|---|---|---|---|---|---|---|---|"]
        for r in g:
            lg = LOG[(r["ticker"], r["calendar_year"], r["calendar_quarter"])]
            md.append(f"| {r['ticker']} | {cell(r['security'])} | {cell(r['fiscal_period_label'])} | {r['call_date'] or 'unknown'} | "
                      f"{r['coverage_status']} | {cell(lg['searches'])} | {cell(lg['urls_checked']) or 'none recorded'} | "
                      f"{cell(r['unresolved_reason'])} |")
    inel = sorted((r for r in rs if r["eligibility_status"] != "eligible"), key=lambda r: r["ticker"])
    md += ["", f"### Ineligible, not missing ({len(inel)})", "",
           ", ".join(f"{r['ticker']} ({r['eligibility_status']})" for r in inel) or "None."]

firm_unres = collections.defaultdict(list)
for r in unres:
    firm_unres[r["ticker"]].append(r)
queue = sorted(firm_unres.items(), key=lambda kv: (-len(kv[1]), -max(r["calendar_year"] * 10 + r["calendar_quarter"] for r in kv[1]), kv[0]))
md += ["", "## Ranked manual-acquisition queue", "",
       "Ordered by number of unresolved eligible quarters, then by the most recent unresolved quarter. Action per status: "
       "manual = institutional database or company IR request; audio = local machine transcription of the official replay; "
       "partial = obtain the missing part; review = re-fetch or adjudicate the named file.", "",
       "| Rank | Ticker | Company | Unresolved | Manual | Partial | Audio | Review | Quarters |", "|---|---|---|---|---|---|---|---|---|"]
for i, (tk, rs) in enumerate(queue, 1):
    cc = collections.Counter(r["coverage_status"] for r in rs)
    qs = ", ".join(f"{r['calendar_year']}Q{r['calendar_quarter']}" for r in sorted(rs, key=lambda r: (-r['calendar_year'], -r['calendar_quarter'])))
    md.append(f"| {i} | {tk} | {cell(U[tk]['security'])} | {len(rs)} | {cc['unavailable_online'] + cc['needs_manual_obtainment']} | "
              f"{cc['partial_only']} | {cc['audio_available']} | {cc['requires_review'] + cc['quarantined']} | {qs} |")
md += ["", "## Manual-obtainment queue by action", "",
       "Per-slot queue with exact missing material, best known URL and priority score: "
       "`sp493/coverage/manual_obtainment_queue.csv`. Priority score = 2 x (firm's unresolved quarters / 22) "
       "+ 1 if the quarter is 2022 Q4 or later (post-ChatGPT period central to the research question) "
       "+ 0.5 if an official replay exists.", "",
       "| Action | Slots |", "|---|---|"]
for act, n in collections.Counter(x["action"] for x in queue_rows).most_common():
    md.append(f"| {act} | {n} |")
(COV / "transcripts_missing_by_quarter.md").write_text("\n".join(md) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- validators (output embedded in the validation report)
def run(cmd):
    p = subprocess.run([sys.executable, *cmd], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return f"$ python {' '.join(cmd)}  (exit {p.returncode})\n" + (p.stdout + p.stderr).strip()


val_out = {n: run(c) for n, c in [("verify_claims", ["sp493/full_coverage/verify_claims.py"]),
                                   ("integrity_check", ["sp493/full_coverage/integrity_check.py"]),
                                   ("mojibake_scan", ["sp493/full_coverage/mojibake_scan.py"]),
                                   ("tests", ["-m", "unittest", "discover", "-s", "tests"])]}

# ---------------------------------------------------------------- validation report
st = collections.Counter(r["coverage_status"] for r in elig)
qual = collections.Counter((r["coverage_status"], r["transcript_quality"]) for r in elig if r["coverage_status"] in COMPLETE)
elc = collections.Counter(r["eligibility_status"] for r in rows)
complete_n = st["existing_complete"] + st["new_complete"]
firm = collections.defaultdict(collections.Counter)
for r in rows:
    f = firm[r["ticker"]]
    f["slots"] += 1
    f[r["eligibility_status"]] += 1
    if r["coverage_status"] in COMPLETE:
        f["complete"] += 1
        f[r["transcript_quality"]] += 1
    elif r["eligibility_status"] == "eligible":
        f["unresolved"] += 1
zero = sorted(tk for tk, f in firm.items() if f["eligible"] and not f["complete"])
incomplete = sorted(tk for tk, f in firm.items() if f["unresolved"])
enc_rows = list(enc.values())
scan_set = [x for x in enc_rows if x["in_mojibake_scan"] == "True"]
canon_enc = collections.Counter(r["encoding_status"] for r in elig if r["coverage_status"] in COMPLETE and r["encoding_status"])
pre_logged = sum(1 for o in results.values() if o["outcome"] == "pre_ipo")
v = ["# S&P 493 transcript corpus: final validation", "",
     f"Built {TODAY} by `sp493/full_coverage/build_final_ledger.py` (after `reconcile_results.py` and `encoding_repair.py`).", "",
     "## Verdict", "",
     (f"Unclassified eligible slots: 0. Every eligible slot is classified: {complete_n:,} have a canonical complete "
      f"transcript and {len(unres):,} carry a "
      "documented unresolved status with search evidence. **The corpus is not complete**: those "
      f"{len(unres):,} slots still need manual obtainment, transcription, the missing part, or review (see "
      "`transcripts_missing_by_quarter.md` and the queue at its end).") if unres else "Every eligible slot has a canonical transcript.", "",
     "## Panel", "",
     "| | Slots |", "|---|---|",
     f"| Expected (493 firms x 22 quarters) | {len(rows):,} |",
     f"| Eligible | {elc['eligible']:,} |",
     f"| Pre-IPO | {elc['pre_ipo']:,} |",
     f"| Not yet public (VYLR, listed after the window) | {elc['not_yet_public']:,} |",
     f"| Not applicable (no earnings call held) | {elc['not_applicable']:,} |", "",
     f"The agent logs marked {pre_logged} slots `pre_ipo`. Reconciled against listing evidence: {pre_logged - 1} kept as "
     f"ineligible ({elc['pre_ipo']} `pre_ipo` + {elc['not_yet_public']} `not_yet_public` for VYLR) and 1 reclassified as "
     "eligible (GEHC 2022 Q4: first standalone call held 2023-01-30, after the 2023-01-04 listing). CEG 2021 Q4 was checked "
     "and stays `pre_ipo` (no standalone call found; reported under Exelon). Reorganised successor registrants whose "
     "predecessor was already listed (APA, APO, BG, FERG, XOM, VMRK) stay eligible for the whole window. "
     f"{elc['not_applicable']} slots are `not_applicable`: BRK.B, NVR and EXPD (22 each) hold no earnings calls, and "
     "VMRK 2026 Q2 held none (merger quarter).", "",
     "## Complete transcripts by quality tier", "",
     "| Coverage status | Quality | Slots |", "|---|---|---|"]
for (s, ql), n in sorted(qual.items()):
    v.append(f"| {s} | {ql} | {n:,} |")
v += [f"| **all complete** | | **{complete_n:,}** |", "",
      f"Official text: {sum(n for (s, ql), n in qual.items() if ql == 'official_verbatim'):,}; secondary verbatim: "
      f"{sum(n for (s, ql), n in qual.items() if ql == 'secondary_verbatim'):,}; official captions: 0; official machine "
      f"transcripts: {sum(n for (s, ql), n in qual.items() if ql == 'official_machine_transcript'):,} (faster-whisper "
      "small.en on openly served official recordings; reported separately, never called verbatim).", "",
      "Machine-transcribed calls counted as complete:", ""]
mt = [r for r in elig if r["transcript_quality"] == "official_machine_transcript"]
v += [f"- {r['ticker']} {r['calendar_year']} Q{r['calendar_quarter']} ({r['fiscal_period_label']}): {r['canonical_file']}"
      for r in mt] or ["- none"]
v += ["",
      "## Unresolved eligible slots by status", "", "| Status | Slots |", "|---|---|"]
for s in ("unavailable_online", "needs_manual_obtainment", "partial_only", "audio_available", "requires_review", "quarantined"):
    v.append(f"| {s} | {st[s]:,} |")
v += [f"| **all unresolved** | **{len(unres):,}** |", "",
      f"Of the unresolved slots, {sum(r['transcript_quality'] == 'llm_summary_only' for r in unres):,} have only a Fool Tier B "
      f"(LLM-layout) page and {sum(r['transcript_quality'] == 'partial' for r in unres):,} have partial material on disk. "
      f"Across all eligible slots, {sum(1 for c in cands.values() for x in c if x['origin'] == 'fool_tierB'):,} Fool Tier B pages "
      "exist; none is counted as complete (where a slot also has a complete transcript, the Tier B page is listed as an alternate).", "",
      "## Coverage by quarter", "",
      "| Quarter | Eligible | Complete | % | Official | Secondary | Unresolved |", "|---|---|---|---|---|---|---|"]
for yq in QUARTERS:
    rs = [r for r in by_q[yq] if r["eligibility_status"] == "eligible"]
    cpl = [r for r in rs if r["coverage_status"] in COMPLETE]
    v.append(f"| {yq[0]} Q{yq[1]} | {len(rs)} | {len(cpl)} | {100 * len(cpl) / len(rs):.1f} | "
             f"{sum(r['transcript_quality'] == 'official_verbatim' for r in cpl)} | "
             f"{sum(r['transcript_quality'] == 'secondary_verbatim' for r in cpl)} | {len(rs) - len(cpl)} |")
v += ["", f"## Companies with zero complete transcripts ({len(zero)})", "",
      ", ".join(f"{tk} ({U[tk]['security']}, {firm[tk]['eligible']} eligible)" for tk in zero) or "None.", "",
      f"Firms with no eligible slot at all: "
      f"{', '.join(sorted(tk for tk, f in firm.items() if not f['eligible']))}.", "",
      f"## Companies with incomplete coverage ({len(incomplete)})", "",
      "| Ticker | Company | Eligible | Complete | Unresolved |", "|---|---|---|---|---|"]
for tk in sorted(incomplete, key=lambda t: (-firm[t]["unresolved"], t)):
    f = firm[tk]
    v.append(f"| {tk} | {cell(U[tk]['security'])} | {f['eligible']} | {f['complete']} | {f['unresolved']} |")
v += ["", "## Coverage by company (all 493)", "",
      "| Ticker | Eligible | Complete | Official | Secondary | Unresolved | Pre-IPO / not yet public | No call |", "|---|---|---|---|---|---|---|---|"]
for tk in sorted(firm):
    f = firm[tk]
    v.append(f"| {tk} | {f['eligible']} | {f['complete']} | {f['official_verbatim']} | {f['secondary_verbatim']} | "
             f"{f['unresolved']} | {f['pre_ipo'] + f['not_yet_public']} | {f['not_applicable']} |")
v += ["", f"## Quarantined files ({len(quar_rows)})", "",
      "All in `sp493/full_coverage/quarantine/` (kept locally, not committed); none is counted as complete. Manifest with "
      "hashes: `sp493/coverage/quarantine_manifest.csv`.", "",
      "| Quarantined file | Slot | Problem | Replaced by (different hash) |", "|---|---|---|---|"]
for q in quar_rows:
    v.append(f"| {Path(q['quarantined_file']).name} | {q['slot']} | {cell(q['problem'])} | {q['replaced_by'] or 'not replaced'} |")
v += ["", "The 18 CMS files were re-fetched (batch 3 commit 6843c595): the raw files now hold CMS Energy text and differ in "
      "hash from the quarantined copies. BDX FY25 Q1 "
      + ("was re-fetched from its MarketBeat URL by `recover_phase1.py` (new file, different hash)." if any(
          q["replaced_by"] for q in quar_rows if "BDX" in q["quarantined_file"]) else
         "was never re-fetched: its slot is `quarantined` and the results log is corrected."), "",
      f"## Integrity exceptions and dispositions ({len(disp_rows)} rows in `sp493/full_coverage/integrity_dispositions.csv`)", "",
      "The baseline `integrity_check.py` run flagged 35 files. Each was opened and checked by hand:", "",
      "| File | Flag | Disposition | Ledger effect |", "|---|---|---|---|"]
for f, flag, dsp, ev, eff in disp_rows:
    if "quarantine/" in f or "/vrsn/" in f:
        continue
    v.append(f"| {Path(f).name} | {cell(flag)} | {dsp} | {cell(eff)} |")
v += ["", "Summary: 32 of 35 flags are false positives of the name check (COR x7, CCL, COST x2, MDLZ x13, SKYD x2, "
      "SMCI x6, SNA). SNA 2025 Q1 is the right company but its source begins at the Q&A and was already logged "
      "`partial_only`. The other 3 (AMGN 2025 Q1, 2025 Q3, 2026 Q1) are invalid: empty or truncated bodies logged as "
      "complete; the logs were corrected, and the slots were then re-fetched (see Recovery changes). Aliases for COR, SMCI "
      "and SKYD were added to the checker. The VRSN orphan rows (16) and the 19 quarantine rows are in the CSV, not "
      "repeated here.", "",
      "## Results-log corrections", "",
      "Made by `reconcile_results.py`; each corrected row keeps its earlier values under `reconciliation`:", "",
      "- VRSN: `results/VRSN.json` written from the 16 raw file headers (its log was never saved); 16 slots `new_complete`.",
      "- BDX 2024 Q4 / FY25 Q1: `new_complete` -> `requires_review`; the file is quarantined (Boston Scientific text). Ledger: `quarantined`.",
      "- AMGN 2025 Q1, 2025 Q3, 2026 Q1: `new_complete` -> `requires_review` (empty / 309-word bodies).",
      "- CPRT 2026 Q2 / FY26 Q4: `new_complete` -> `requires_review` (agent tool-call line inside the body).",
      "- MCHP 2022 Q3 / FY23 Q2: `new_complete` -> `requires_review` (source begins mid-sentence in the CFO's remarks).",
      "- AMCR 2025 Q2 and 2025 Q4: `unavailable_online` -> `new_complete` (complete MarketBeat files found on disk).", "",
      "## Recovery changes (after the reconciliation)", "",
      "Every source checked and every status change since the reconciliation is a row in "
      "`sp493/coverage/recovery_log.csv`; each changed results row keeps its previous values in a `history` list.", ""]
rec = rd(COV / "recovery_log.csv") if (COV / "recovery_log.csv").exists() else []
hist = [(k, h) for k, o in sorted(results.items()) for h in o.get("history", [])]
v += ["| Phase | Sources checked / actions logged | Status changes |", "|---|---|---|"]
for ph in sorted({x["phase"] for x in rec} | {h["phase"] for _, h in hist}):
    v.append(f"| {ph} | {sum(x['phase'] == ph for x in rec)} | {sum(h['phase'] == ph for _, h in hist)} |")
v += ["", "| Slot | Phase | Was | Now | Reason |", "|---|---|---|---|---|"]
for k, h in hist[:400]:
    v.append(f"| {k[0]} {k[1]} Q{k[2]} | {h['phase']} | {h['previous_outcome'] or 'absent'} | {results[k]['outcome']} | "
             f"{cell(h['reason'])[:300]} |")
if len(hist) > 400:
    v.append(f"| ... | | | | {len(hist) - 400} more rows in the results logs |")
v += ["",
      f"Out-of-window log rows ignored: {', '.join(f'{k[0]} {k[1]}Q{k[2]}' for k in out_of_window) or 'none'} "
      "(plus ARES and LYB rows without a quarter, which are site notes).", "",
      "## Encoding decisions", "",
      f"`encoding_repair.py` logged {len(enc_rows)} files in `sp493/coverage/encoding_repair_log.csv`: the "
      f"{len(scan_set)} files `mojibake_scan.py` flags (>= 3 markers), "
      f"{sum(1 for x in enc_rows if x['in_mojibake_scan'] != 'True' and int(x['mojibake_markers']))} with 1-2 markers and "
      f"{sum(1 for x in enc_rows if int(x['non_utf8_bytes']))} official PDF-extracted files that contain single cp1252 bytes.", "",
      "Evidence: the cached MarketBeat pages for ALL 2024 Q2 and 2025 Q1 (`cache/tmp_all/mbpages2/`) contain the same "
      "mojibake sequences as the saved files, so the fault is in the published page, and the raw files faithfully copy "
      "it. Raw files were therefore left byte-identical. The repair is a separate, reproducible copy: every well-formed "
      "UTF-8-as-cp1252 sequence is decoded back (two passes where text was encoded twice). A copy is accepted only if no "
      "marker remains and the file's ASCII text is unchanged, so no word changes.", "",
      "| Decision | Files in scan set | All logged files |", "|---|---|---|"]
for dcs in ("repaired_copy", "requires_review"):
    v.append(f"| {dcs} | {sum(x['decision'] == dcs for x in scan_set)} | {sum(x['decision'] == dcs for x in enc_rows)} |")
v += ["", "`requires_review` files (a byte already lost as U+FFFD, or a no-break space collapsed to a space, so the original "
      "character is uncertain):", ""]
for x in enc_rows:
    if x["decision"] == "requires_review":
        v.append(f"- {Path(x['file']).name}: {x['reason']}")
v += ["", f"Among canonical complete transcripts: {canon_enc['repaired_copy']} have a repaired copy (still canonical; the "
      "ledger column `encoding_repaired_file` points to it). Encoding-`requires_review` files are never canonical, "
      f"except {len(ENCODING_ACCEPTED)} read by hand and accepted because only punctuation or accented letters are "
      "affected (" + "; ".join(f"{Path(f).name}: {w}" for f, w in ENCODING_ACCEPTED.items()) + ").", "",
      "Judgment call to confirm: only the 2 ALL files could be compared with cached source bytes. For the other repaired "
      "files, the evidence is that the decoding is unambiguous and leaves the ASCII text unchanged. They stay counted as "
      "complete. If source-byte confirmation is required for every file, the affected slots are the complete rows with "
      "`encoding_status = repaired_copy`, and they would move to `requires_review` until the source pages are re-downloaded.", "",
      "## Other checks", "",
      f"- Ledger rows: {len(rows):,}, one per (ticker, year, quarter); every eligible row has a coverage status.",
      "- Every complete row's canonical file exists, is outside `quarantine/`, does not match any quarantined file's hash, "
      "and is not a rejected file. No file is canonical for two slots.",
      f"- Same call date on two complete slots of one firm: {len(dup_dates)} "
      + (f"({'; '.join(f'{k[0]} {k[1]}: {v}' for k, v in list(dup_dates.items())[:20])})" if dup_dates else "(none)") + ".",
      f"- Raw files on disk: {len(disk):,}. Files no results row names: 23 before this reconciliation (VRSN x16, AMCR x6, "
      f"TEL FY23 Q2 partial script); {len(orphans)} after it ({', '.join(Path(f).name for f in orphans)}), all alternates. "
      "Each is classified in `integrity_dispositions.csv`.",
      "- Fool Tier A files whose own header names a different call than their slot: 3 (BEN 2021 Q2, JCI 2021 Q2, PH 2021 Q3). "
      "The 2021 Q1-Q3 pull named files by Fool's fiscal label, and Fool mislabelled these pages, so each was overwritten by "
      "the 2021 Q1 call with the same label. The slots are `requires_review` with the Fool URL to re-download.",
      f"- Results logs: {len({Path(p).stem for p in glob.glob(str(FC / 'results' / '*.json'))})} for 493 firms (VRSN now included).", "",
      "## Validator output (rerun after the corrections)", ""]
for n, out in val_out.items():
    v += [f"### {n}", "", "```", out[-6000:], "```", ""]
v += ["## Limitations", "",
      "- Secondary transcripts (MarketBeat/Quartr, ROIC and others) are checked against the call date and fiscal label, "
      "not against audio. A few begin after the operator's opening (DASH 2024 Q1 and 2025 Q2, FAST 2025 Q3; noted per row), "
      "and VRTX 2026 Q1 is a machine-generated publisher transcript.",
      "- `raw/secondary_verbatim/`, `raw_encoding_repaired/` and `quarantine/` are local only (git-excluded, terms of the "
      "source sites); the ledger points to them by path. Official IR texts and Fool files are in the repository.",
      "- Search dates are the date each firm's results log was first committed; the logs carry no per-search timestamps.",
      "- The VRSN log was rebuilt from file headers, so it records sources found but not the searches tried.",
      "- No new collection was run during this reconciliation. Gated or terms-restricted sources (Seeking Alpha, GuruFocus, "
      "Insider Monkey, stockanalysis.com and others named in the logs) were not used, so many `unavailable_online` slots "
      "likely have a transcript behind a subscription.",
      "- Fool Tier A files were taken as audited by the earlier half-1/half-2 completeness audits and not re-scanned for "
      "encoding here.",
      "- The test suite needed `numpy` (declared in `requirements.txt`), which was installed into `.venv`; the "
      "`statsmodels` test is skipped because that optional package is not installed."]
(COV / "full_transcript_validation.md").write_text("\n".join(v) + "\n", encoding="utf-8")

print(len(rows), "ledger rows;", dict(elc))
print("eligible coverage status:", dict(st))
print("complete by quality:", dict(qual))
print("unresolved", len(unres), "| zero-coverage firms", len(zero), "| incomplete firms", len(incomplete), "| dup call dates", len(dup_dates))
