"""Appendix table: every S&P 493 company with the quarter AI became a regular talking point, and its bucket.

Reads   sp493/figures_nov13/data/01_firm_onsets.csv   (written by sp493/figures_nov13/make_figures.py, fig1_waves)
        sp493/analysis_full/call_measures.csv           (counts only; used to re-derive the onsets as a check)
        sp493/figures_nov13/data/nim_group_moves.csv    (banks whose bucket depends on the "NIM" false positive)
Writes  sp493/appendix_buckets/
          appendix_adoption_buckets.csv   one row per company (company metadata and derived counts only)
          appendix_adoption_buckets.md    the same table, grouped by bucket, with the definition and methods note
          appendix_adoption_buckets.tex   LaTeX longtable for the paper
          bucket_summary.csv              firms per bucket, split tech / non-tech

The buckets are taken from 01_firm_onsets.csv unchanged. They are not re-assigned here. The script re-derives
every firm's onset from call_measures.csv with the same rule as make_figures.py and stops if any firm differs,
so the appendix cannot drift away from Figure 1. No transcript text is read or written.

Rule (make_figures.py: TH = 3, onset_quarter(), fig1_waves().bucket):
  A call "has AI as a talking point" if it has at least 3 core-AI sentences.
  A firm's onset is the first quarter k in which its call has at least 3 core-AI sentences AND at least half of
  its calls from quarter k onward (k included) also have at least 3. No such quarter: not yet regular.
  Buckets by onset (calendar quarter of the call): pre-ChatGPT <= 2022Q3; Wave 1 2022Q4-2023Q2;
  middle joiners 2023Q3-2024Q3; Wave 2 2024Q4 or later.
Usage: python sp493/appendix_buckets/make_bucket_appendix.py [--no-verify]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ONSETS = ROOT / "sp493" / "figures_nov13" / "data" / "01_firm_onsets.csv"
NIM_MOVES = ROOT / "sp493" / "figures_nov13" / "data" / "nim_group_moves.csv"   # from make_wave_table.py
NIM_NOTE = "bucket depends on the NIM false positive (net interest margin matched as NVIDIA NIM)"
NIM_PARAGRAPH = (
    "The frozen dictionary's named-AI-product rule matches \"NIM\" (NVIDIA's inference microservices), which in "
    "bank calls almost always means net interest margin. For {n} banks, marked †, the bucket depends on these "
    "false positives; `bucket_without_nim_false_positive` (from `sp493/figures_nov13/data/nim_group_moves.csv`, "
    "written by `make_wave_table.py`) gives the bucket with NIM-only sentences dropped. The main buckets are left "
    "exactly as in Figure 1 because the filter is frozen; the NIM column is a sensitivity check.")
CALLS = ROOT / "sp493" / "analysis_full" / "call_measures.csv"
OUT = Path(__file__).resolve().parent
TH = 3

BUCKETS = [  # (code in 01_firm_onsets.csv, label, onset window, expected firm count)
    ("pre", "Pre-ChatGPT", "2021 Q1 to 2022 Q3", 72),
    ("w1", "Wave 1", "2022 Q4 to 2023 Q2", 62),
    ("mid", "Middle joiners", "2023 Q3 to 2024 Q3", 53),
    ("w2", "Wave 2", "2024 Q4 to 2026 Q2", 134),
    ("never", "Not yet regular", "no onset by 2026 Q2", 166),
]
LABEL = {b[0]: b[1] for b in BUCKETS}
ORDER = {b[0]: i for i, b in enumerate(BUCKETS)}
FORBIDDEN = {"text", "previous_unit", "next_unit", "sentence", "unit_id"}

DEFINITION = (
    "A call treats AI as a talking point when it contains at least 3 core-AI sentences (sentences matching a "
    "core term of the frozen keyword filter, `filter_earnings_calls.py`). A firm's onset quarter is the first "
    "quarter in which its call meets that threshold and at least half of its calls from that quarter onward "
    "(that quarter included) also meet it. Firms are grouped by onset: pre-ChatGPT (onset 2021 Q1 to 2022 Q3), "
    "Wave 1 (2022 Q4 to 2023 Q2), middle joiners (2023 Q3 to 2024 Q3), Wave 2 (2024 Q4 to 2026 Q2) and not yet "
    "regular (no onset by 2026 Q2). Quarters are calendar quarters of the call; calls for calendar 2022 Q4 were "
    "held in early 2023, after ChatGPT's release on 2022-11-30.")

METHODS_NOTE = (
    "These buckets are descriptive and keyword-based. They come from a fixed dictionary, not from human "
    "judgement, and are pending the human validation of the keyword measure (the stratified 900-sentence "
    "coding sample). They describe when AI became a regular topic on a firm's calls. They do not measure what "
    "firms did with AI, whether the talk was accurate, or any causal effect of ChatGPT. \"Not yet regular\" "
    "does not mean a firm never mentioned AI. Onsets late in the window rest on few subsequent calls (an onset "
    "in 2026 Q2 rests on one call), so the Wave 2 and not-yet-regular groups are the least settled. Post-period "
    "core-AI share is the mean, over the firm's post-ChatGPT calls (call date on or after 2022-11-30), of "
    "core-AI sentences as a percentage of the call's sentences.")


def onset_quarter(g):
    """Copy of make_figures.onset_quarter (kept identical; the check below fails if they disagree)."""
    g = g.sort_values("qi")
    hit, qs = (g.ai_core >= TH).values, g.qi.values
    for k in range(len(hit)):
        if hit[k] and hit[k:].mean() >= 0.5:
            return qs[k]
    return np.nan


def bucket_of(q):
    if not q:
        return "never"
    if q <= "2022Q3":
        return "pre"
    if q <= "2023Q2":
        return "w1"
    if q <= "2024Q3":
        return "mid"
    return "w2"


def verify(firms):
    """Re-derive onsets and buckets from call_measures.csv; return a list of mismatch descriptions."""
    c = pd.read_csv(CALLS)
    zero = c[c.ai_share.isna()].groupby("ticker").size().to_dict()   # calls that parse to zero sentences
    c = c[c.ai_share.notna()].copy()                       # as make_figures.load_calls: zero-unit calls dropped
    c["q"] = c.calendar_year.astype(str) + "Q" + c.calendar_quarter.astype(str)
    qs = sorted(c.q.unique())
    c["qi"] = c.q.map({q: i for i, q in enumerate(qs)})
    on = c.groupby("ticker").apply(onset_quarter, include_groups=False)
    derived = {t: (qs[int(i)] if i == i else "") for t, i in on.items()}
    problems = []
    for r in firms.itertuples():
        if r.ticker not in derived:
            if r.bucket != "never":
                problems.append(f"{r.ticker}: no measured calls but bucket {r.bucket}")
            continue
        q = derived[r.ticker]
        if q != r.onset_quarter or bucket_of(q) != r.bucket:
            problems.append(f"{r.ticker}: file says {r.onset_quarter or '-'} / {r.bucket}, "
                            f"re-derived {q or '-'} / {bucket_of(q)}")
    return problems, zero


def fmt_share(v):
    return "" if pd.isna(v) else f"{v:.2f}"


def tex_escape(s):
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")):
        s = s.replace(a, b)
    return s


def tex_text(s):
    """Escape for LaTeX and render `code` spans as \\texttt."""
    return re.sub(r"`([^`]*)`", r"\\texttt{\1}", tex_escape(s)).replace("†", r"$^\dagger$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-verify", action="store_true", help="skip re-deriving onsets from call_measures.csv")
    args = ap.parse_args()

    firms = pd.read_csv(ONSETS, keep_default_na=False, na_values={"post_mean": [""]})
    assert not FORBIDDEN & set(firms.columns), "onset file holds text-like columns"
    assert firms.ticker.is_unique, "duplicate tickers in onset file"
    counts = firms.bucket.value_counts().to_dict()
    expected = {b[0]: b[3] for b in BUCKETS}
    if counts != expected:
        sys.exit(f"bucket counts {counts} differ from the reported {expected}; not writing the appendix")

    zero = {}
    if not args.no_verify:
        problems, zero = verify(firms)
        if problems:
            sys.exit("onsets in 01_firm_onsets.csv do not match the rule re-applied to call_measures.csv:\n  "
                     + "\n  ".join(problems))
        print(f"verified: all {len(firms)} onsets and buckets re-derive from call_measures.csv")

    firms["tech"] = firms.tech.astype(str).str.lower().eq("true")
    firms["order"] = firms.bucket.map(ORDER)
    firms["okey"] = firms.onset_quarter.replace("", "9999Q9")
    firms = firms.sort_values(["order", "okey", "ticker"]).reset_index(drop=True)
    note = {t: f"{n} of its calls parse to zero sentences, so its bucket reflects missing measurement, "
               f"not an absence of AI talk" for t, n in zero.items()}
    for t in firms.ticker[firms.post_mean.isna()]:
        note[t] = (note[t] + "; no post-ChatGPT call measured") if t in note else "no post-ChatGPT call measured"
    universe = pd.read_csv(ROOT / "sp493" / "universe.csv")
    absent = universe[~universe.ticker.isin(firms.ticker)]
    nim = {}
    moves = []
    if NIM_MOVES.exists():                                  # sensitivity only; the main bucket is never changed
        with open(NIM_MOVES, encoding="utf-8") as f:
            moves = list(csv.DictReader(f))
    for r in moves:
        if r["group_in_fig1"] != firms.loc[firms.ticker == r["ticker"], "bucket"].iloc[0]:
            sys.exit(f"nim_group_moves.csv disagrees with 01_firm_onsets.csv for {r['ticker']}")
        nim[r["ticker"]] = r["group_without_nim"]
    for t in nim:
        note[t] = (note[t] + "; " if t in note else "") + NIM_NOTE

    table = pd.DataFrame({
        "ticker": firms.ticker,
        "company": firms.name,
        "gics_sector": firms.sector,
        "tech_or_nontech": np.where(firms.tech, "tech", "non-tech"),
        "onset_quarter": firms.onset_quarter,
        "bucket": firms.bucket.map(LABEL),
        "bucket_code": firms.bucket,
        "post_period_core_ai_share_pct": firms.post_mean.round(3),
        "bucket_without_nim_false_positive": [LABEL[nim.get(t, b)] for t, b in zip(firms.ticker, firms.bucket)],
        "note": firms.ticker.map(note).fillna(""),
    })
    table.to_csv(OUT / "appendix_adoption_buckets.csv", index=False, encoding="utf-8")

    summ = []
    for code, lab, window, n in BUCKETS:
        g = table[table.bucket_code == code]
        summ.append({"bucket": lab, "onset_window": window, "firms": len(g),
                     "tech": int((g.tech_or_nontech == "tech").sum()),
                     "non_tech": int((g.tech_or_nontech == "non-tech").sum()),
                     "median_post_core_ai_share_pct": round(g.post_period_core_ai_share_pct.median(), 3)})
    summ_df = pd.DataFrame(summ)
    summ_df.to_csv(OUT / "bucket_summary.csv", index=False)

    # ---------------- markdown
    md = ["# Appendix: companies by AI-adoption bucket", "",
          f"*Generated by `sp493/appendix_buckets/make_bucket_appendix.py` from "
          f"`sp493/figures_nov13/data/01_firm_onsets.csv`: {len(table)} of the {len(universe)} index companies. "
          f"The other {len(absent)} ({', '.join(absent.ticker)}) have no measured calls in 2021 Q1 to 2026 Q2 and "
          f"are not in Figure 1.*", "",
          "## Definition", "", DEFINITION, "", "## Methods note", "", METHODS_NOTE, "",
          "## Known false positive: \"NIM\"", "", NIM_PARAGRAPH.format(n=len(nim)), "",
          "## Summary", "",
          "| Bucket | Onset window | Firms | Tech | Non-tech | Median post-period core-AI share (%) |",
          "|---|---|---:|---:|---:|---:|"]
    for s in summ:
        md.append(f"| {s['bucket']} | {s['onset_window']} | {s['firms']} | {s['tech']} | {s['non_tech']} | "
                  f"{s['median_post_core_ai_share_pct']:.2f} |")
    md.append(f"| **Total** | | **{len(table)}** | {int((table.tech_or_nontech == 'tech').sum())} | "
              f"{int((table.tech_or_nontech == 'non-tech').sum())} | |")
    md += ["", "Tech = GICS Information Technology. Rows within a bucket are sorted by onset quarter, then ticker.",
           ""]
    if nim:
        md += ["† Bucket depends on the \"NIM\" false positive. Without it: " + "; ".join(
            f"{t} → {LABEL[b]}" for t, b in sorted(nim.items())) + ".", ""]
    other = {t: n for t, n in note.items() if t not in nim}
    if other:
        md += ["Other notes: " + "; ".join(f"{t}: {n}" for t, n in sorted(other.items())) + ".", ""]
    for code, lab, window, n in BUCKETS:
        g = table[table.bucket_code == code]
        md += [f"## {lab} ({len(g)} firms; onset {window})", "",
               "| Ticker | Company | GICS sector | Tech | Onset quarter | Post-period core-AI share (%) |",
               "|---|---|---|---|---|---:|"]
        for r in g.itertuples():
            md.append(f"| {r.ticker}{' †' if r.ticker in nim else ''} | {r.company.replace('|', '/')} | "
                      f"{r.gics_sector} | "
                      f"{'tech' if r.tech_or_nontech == 'tech' else 'non-tech'} | {r.onset_quarter or '—'} | "
                      f"{fmt_share(r.post_period_core_ai_share_pct) or 'n/a'} |")
        md.append("")
    (OUT / "appendix_adoption_buckets.md").write_text("\n".join(md), encoding="utf-8")

    # ---------------- LaTeX (needs \usepackage{longtable,booktabs})
    tex = [r"% Generated by sp493/appendix_buckets/make_bucket_appendix.py; needs \usepackage{longtable,booktabs}",
           r"\begin{longtable}{lllllr}",
           r"\caption{Companies by AI-adoption bucket. "
           + tex_text(DEFINITION) + " " + tex_text(METHODS_NOTE) + r" $^\dagger$ "
           + tex_text(NIM_PARAGRAPH.format(n=len(nim)))
           + r"}\label{tab:adoption-buckets}\\",
           r"\toprule", r"Ticker & Company & GICS sector & Tech & Onset & Post core-AI \% \\", r"\midrule",
           r"\endfirsthead", r"\toprule", r"Ticker & Company & GICS sector & Tech & Onset & Post core-AI \% \\",
           r"\midrule", r"\endhead", r"\bottomrule", r"\endlastfoot"]
    for code, lab, window, n in BUCKETS:
        g = table[table.bucket_code == code]
        tex.append(r"\midrule" if code != "pre" else "")
        tex.append(r"\multicolumn{6}{l}{\textit{" + tex_escape(f"{lab} ({len(g)} firms; onset {window})")
                   + r"}}\\")
        for r in g.itertuples():
            tex.append(" & ".join([tex_escape(r.ticker) + (r"$^\dagger$" if r.ticker in nim else ""),
                                   tex_escape(r.company), tex_escape(r.gics_sector),
                                   "Y" if r.tech_or_nontech == "tech" else "N",
                                   r.onset_quarter or "--", fmt_share(r.post_period_core_ai_share_pct) or "n/a"])
                       + r" \\")
    tex.append(r"\end{longtable}")
    (OUT / "appendix_adoption_buckets.tex").write_text("\n".join(t for t in tex if t != ""), encoding="utf-8")

    print(f"wrote {len(table)} rows to {OUT.relative_to(ROOT)}")
    print(summ_df.to_string(index=False))


if __name__ == "__main__":
    main()
