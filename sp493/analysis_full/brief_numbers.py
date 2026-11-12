"""Numbers for the one-page brief (Friday Nov 13 call with Prof. Schloetzer). Aggregates only, no transcript text.

Reads   sp493/analysis_full/call_measures.csv, summary_pre_post.csv, mag7_word_share.csv, sentences.csv.gz,
        source_agreement_summary.csv (if present), sp493/universe.csv, sp493/validation/sample_key.csv (if present)
Writes  sp493/analysis_full/brief_numbers.json
Groups  "Mag 7"            sentence-unit calls in earnings_calls_canonical_extended (Amazon's Whisper units excluded,
                           as in summarize.py)
        "S&P 493 tech"     GICS Information Technology sector (72 firms)
        "S&P 493 non-tech" every other sector
Usage: python sp493/analysis_full/brief_numbers.py
"""
import collections
import csv
import gzip
import json
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import summarize as sm  # noqa: E402

csv.field_size_limit(10 ** 8)
SEED, REPS = 20261107, 1000
PRE_LAST = "2022Q3"          # last calendar quarter whose calls all predate 2022-11-30


def f(x):
    return float(x) if x not in ("", None) else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def boot(rows, measure, key="ticker"):
    """Firm-bootstrap 95% CI of post-minus-pre mean (rows carry 'post' 0/1)."""
    by = collections.defaultdict(lambda: ([], []))
    for r in rows:
        if r[measure] is not None:
            by[r[key]][r["post"]].append(r[measure])
    firms = list(by)
    rng = random.Random(SEED)
    d = []
    for _ in range(REPS):
        pre, post = [], []
        for k in (rng.choice(firms) for _ in firms):
            pre += by[k][0]
            post += by[k][1]
        if pre and post:
            d.append(mean(post) - mean(pre))
    d.sort()
    return d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]


def load():
    sector = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
    sp = []
    for r in csv.DictReader(open(HERE / "call_measures.csv", encoding="utf-8")):
        if r["ai_share"] == "":
            continue
        sp.append({"group": "S&P 493 tech" if sector.get(r["ticker"]) == "Information Technology" else "S&P 493 non-tech",
                   "ticker": r["ticker"], "sector": sector.get(r["ticker"], ""), "q": sm.qkey(r["calendar_year"], r["calendar_quarter"]),
                   "post": int(r["post_chatgpt"]), "tier": r["source_tier"],
                   "ai_share": f(r["ai_share"]), "ai_core_share": f(r["ai_core_share"]),
                   "ai_word_share": f(r["ai_word_share"]), "ai": int(r["ai"]), "ai_weak_only": int(r["ai_weak_only"]),
                   "prepared_only": r["prepared_remarks_only"] == "1"})
    m7 = []
    for r in csv.DictReader(open(HERE / "mag7_word_share.csv", encoding="utf-8")):
        if r["units_comparable_to_sentences"] != "1" or r["ai_share"] == "":
            continue
        q = sm.qkey(r["calendar_year"], r["calendar_quarter"])
        m7.append({"group": "Mag 7", "ticker": r["company"], "q": q, "post": int(q > PRE_LAST), "tier": "mag7",
                   "ai_share": f(r["ai_share"]), "ai_core_share": f(r.get("ai_core_share")),
                   "ai_word_share": f(r["ai_word_share"]), "ai": int(r["ai_units"]),
                   "ai_weak_only": int(r["ai_units"]) - int(r.get("ai_core_units") or r["ai_units"]),
                   "prepared_only": False})
    return sp, m7


def by_quarter(rows, groups, measures=("ai_share", "ai_core_share")):
    out = []
    for g in groups:
        d = collections.defaultdict(list)
        for r in rows:
            if r["group"] == g:
                d[r["q"]].append(r)
        for q in sorted(d):
            out.append({"group": g, "quarter": q, "calls": len(d[q]),
                        **{m: round(100 * mean([r[m] for r in d[q]]), 4) for m in measures}})
    return out


def pre_post(rows, label, measures=("ai_share", "ai_core_share", "ai_word_share"), ci=True):
    out = []
    pre = [r for r in rows if not r["post"]]
    post = [r for r in rows if r["post"]]
    for m in measures:
        a, b = mean([r[m] for r in pre]), mean([r[m] for r in post])
        if a is None or b is None:
            continue
        lo, hi = boot(rows, m) if ci else (None, None)
        out.append({"subset": label, "measure": m, "calls_pre": len(pre), "calls_post": len(post),
                    "firms": len({r["ticker"] for r in rows}), "pre_pct": round(100 * a, 3), "post_pct": round(100 * b, 3),
                    "diff_pp": round(100 * (b - a), 3), "ci_lo_pp": None if lo is None else round(100 * lo, 3),
                    "ci_hi_pp": None if hi is None else round(100 * hi, 3), "ratio": round(b / a, 2) if a else None})
    return out


def within_firm(rows, measure="ai_share", same_tier=False):
    """Per firm: post mean minus pre mean. same_tier: only calls of the firm's most common tier present in both."""
    by = collections.defaultdict(list)
    for r in rows:
        by[r["ticker"]].append(r)
    diffs = []
    for t, rs in by.items():
        if same_tier:
            tiers = collections.Counter(r["tier"] for r in rs if r["post"]) & collections.Counter(r["tier"] for r in rs if not r["post"])
            if not tiers:
                continue
            tier = tiers.most_common(1)[0][0]
            rs = [r for r in rs if r["tier"] == tier]
        a = mean([r[measure] for r in rs if not r["post"]])
        b = mean([r[measure] for r in rs if r["post"]])
        if a is not None and b is not None:
            diffs.append(b - a)
    return {"firms": len(diffs), "share_up": round(sum(d > 0 for d in diffs) / len(diffs), 3) if diffs else None,
            "share_down": round(sum(d < 0 for d in diffs) / len(diffs), 3) if diffs else None,
            "median_change_pp": round(100 * statistics.median(diffs), 3) if diffs else None,
            "mean_change_pp": round(100 * mean(diffs), 3) if diffs else None}


def weak_terms(sector):
    """Weak-only share of AI sentences and the most common weak triggers, pre vs post, from sentences.csv.gz."""
    p = HERE / "sentences.csv.gz"
    if not p.exists():
        return None
    out = {}
    cnt = {k: collections.Counter() for k in ("pre", "post")}
    tot = collections.Counter()
    weak = collections.Counter()
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for u in csv.DictReader(fh):
            if u["kind"] != "ai":
                continue
            per = "post" if u["post_chatgpt"] == "1" else "pre"
            grp = "tech" if sector.get(u["ticker"]) == "Information Technology" else "non-tech"
            tot[(per, grp)] += 1
            if u["uncertain"] == "1":
                weak[(per, grp)] += 1
                for t in u["terms"].split(";"):
                    if t:
                        cnt[per][t] += 1
    for per in ("pre", "post"):
        for grp in ("tech", "non-tech"):
            out[f"weak_only_share_{per}_{grp}"] = round(weak[(per, grp)] / tot[(per, grp)], 3) if tot[(per, grp)] else None
        out[f"weak_only_share_{per}"] = round(sum(weak[(per, g)] for g in ("tech", "non-tech")) /
                                              max(1, sum(tot[(per, g)] for g in ("tech", "non-tech"))), 3)
        n = sum(weak[(per, g)] for g in ("tech", "non-tech"))
        out[f"top_weak_terms_{per}"] = [{"term": t, "sentences": c, "share_of_weak": round(c / n, 3)}
                                        for t, c in cnt[per].most_common(8)] if n else []
    return out


def gap_desc(gaps):
    """'CRH (7), AES (3), Kraft Heinz (2) and 8 single quarters' from transcripts_needed_for_jason.csv."""
    short = {"CRH": "CRH", "AES": "AES", "KHC": "Kraft Heinz"}
    n = collections.Counter(r["Ticker"] for r in gaps)
    name = {r["Ticker"]: short.get(r["Ticker"], r["Company"]) for r in gaps}
    multi = [f"{name[t]} ({c})" for t, c in n.most_common() if c > 1]
    singles = sum(1 for c in n.values() if c == 1)
    return ", ".join(multi) + (f" and {singles} single quarters" if singles else "")


def coverage_fill():
    rows = [r for r in csv.DictReader(open(ROOT / "sp493" / "coverage" / "full_transcript_coverage.csv", encoding="utf-8"))
            if r["eligibility_status"] == "eligible"]
    done = sum(r["coverage_status"] in ("new_complete", "existing_complete") for r in rows)
    return {"COV_DONE": f"{done:,}", "COV_ELIG": f"{len(rows):,}", "COV_PCT": f"{100 * done / len(rows):.1f}"}


def sector_fill(res):
    """Numbers quoted in the sector section's text."""
    bs = {(r["subset"], r["measure"]): r for r in res["by_sector"]}
    secs = sorted({r["subset"] for r in res["by_sector"]})
    up = lambda m: sum(1 for s in secs if bs[(s, m)]["diff_pp"] > 0)
    post_core = sorted(secs, key=lambda s: -bs[(s, "ai_core_share")]["post_pct"])
    low = sorted(secs, key=lambda s: bs[(s, "ai_share")]["post_pct"])[:3]
    f2 = lambda s, m, k: f"{bs[(s, m)][k]:.2f}"
    return {"SECT_N": str(len(secs)), "SECT_UP_ALL": str(up("ai_share")), "SECT_UP_CORE": str(up("ai_core_share")),
            "IT_POST": f2("Information Technology", "ai_share", "post_pct"),
            "IT_POST_CORE": f2("Information Technology", "ai_core_share", "post_pct"),
            "FIN_PRE": f2("Financials", "ai_share", "pre_pct"), "FIN_PRE_CORE": f2("Financials", "ai_core_share", "pre_pct"),
            "FIN_POST_CORE": f2("Financials", "ai_core_share", "post_pct"),
            "IT_PRE": f2("Information Technology", "ai_share", "pre_pct"),
            "CORE_2ND": post_core[1], "CORE_2ND_V": f2(post_core[1], "ai_core_share", "post_pct"),
            "CORE_3RD": post_core[2], "CORE_3RD_V": f2(post_core[2], "ai_core_share", "post_pct"),
            "LOW3": ", ".join(low[:2]) + " and " + low[2],
            "LOW3_MAX": f"{max(bs[(s, 'ai_share')]['post_pct'] for s in low):.2f}"}


def write_brief(res):
    """Fill brief_template.html with these numbers -> sp493/coverage/brief_nov13.html (aggregates only)."""
    import datetime
    tpl = HERE / "brief_template.html"
    if not tpl.exists():
        return
    pp = {(r["subset"], r["measure"]): r for r in res["pre_post"]}
    ws = {(r["subset"], r["measure"]): r for r in res["within_source"]}
    wf = res["within_firm"]

    def g(subset, measure, key, d=2):
        v = pp[(subset, measure)][key]
        return f"{v:.{d}f}"
    sp = pp[("S&P 493 all", "ai_share")]
    ag = {r["pair_type"]: r for r in (res["agreement"] or [])}
    roic = ag.get("official vs ROIC (fetched)", {})
    pairs = [r for r in csv.DictReader(open(HERE / "source_agreement_pairs.csv", encoding="utf-8"))
             if r["pair_type"] == "official vs ROIC (fetched)"] if (HERE / "source_agreement_pairs.csv").exists() else []

    def pmean(post, k):
        xs = [float(r[k]) for r in pairs if r["post_chatgpt"] == post and r[k] != ""]
        return f"{100 * sum(xs) / len(xs):.2f}" if xs else "n/a"
    gaps = list(csv.DictReader(open(ROOT / "sp493" / "coverage" / "transcripts_needed_for_jason.csv", encoding="utf-8-sig")))
    wt = res["weak_terms"] or {}
    model = next((t["share_of_weak"] for t in wt.get("top_weak_terms_pre", []) if t["term"] == "model (bare)"), None)
    pct = lambda x: f"{100 * x:.0f}" if x is not None else "n/a"
    fill = {
        "RUN_DATE": datetime.date.today().strftime("%b %-d, %Y"),
        "N_CALLS": f"{res['coverage']['sp493_calls']:,}", "N_FIRMS": str(res["coverage"]["sp493_firms"]),
        "N_TECH": str(res["coverage"]["sp493_tech_firms"]),
        "SP_PRE": g("S&P 493 all", "ai_share", "pre_pct"), "SP_POST": g("S&P 493 all", "ai_share", "post_pct"),
        "SP_RATIO": g("S&P 493 all", "ai_share", "ratio", 1),
        "SP_CI": f"{sp['ci_lo_pp']:.2f} to {sp['ci_hi_pp']:.2f}",
        "SP_CORE_RATIO": f"{pp[('S&P 493 all', 'ai_core_share')]['ratio']:.0f}",
        "NT_CORE_RATIO": f"{pp[('S&P 493 non-tech', 'ai_core_share')]['ratio']:.0f}",
        "TECH_PRE": g("S&P 493 tech", "ai_share", "pre_pct"), "TECH_POST": g("S&P 493 tech", "ai_share", "post_pct"),
        "NT_PRE": g("S&P 493 non-tech", "ai_share", "pre_pct"), "NT_POST": g("S&P 493 non-tech", "ai_share", "post_pct"),
        "M7_PRE": g("Mag 7", "ai_share", "pre_pct", 1), "M7_POST": g("Mag 7", "ai_share", "post_pct", 1),
        "M7_CALLS": str(res["coverage"]["mag7_calls"]),
        "WF_TECH_UP": pct(wf["S&P 493 tech"]["all_sources"]["share_up"]),
        "WF_NT_UP": pct(wf["S&P 493 non-tech"]["all_sources"]["share_up"]),
        "WF_TECH_SAME": pct(wf["S&P 493 tech"]["same_source_tier"]["share_up"]),
        "WF_NT_SAME": pct(wf["S&P 493 non-tech"]["same_source_tier"]["share_up"]),
        "WF_NT_CORE_UP": pct(wf["S&P 493 non-tech"]["core_only_all_sources"]["share_up"]),
        "MACH_PRE": f"{ws[('machine', 'ai_share')]['pre_pct']:.2f}", "MACH_POST": f"{ws[('machine', 'ai_share')]['post_pct']:.2f}",
        "AG_N": roic.get("pairs", "n/a"), "AG_FIRMS": roic.get("firms", "n/a"),
        "AG_SHARE_OFF": f"{float(roic['mean_ref_ai_share_pct']):.2f}" if roic else "n/a",
        "AG_SHARE_ROIC": f"{float(roic['mean_other_ai_share_pct']):.2f}" if roic else "n/a",
        "AG_FLAG": pct(float(roic["ai_sent_flagged"])) if roic else "n/a",
        "AG_RECALL": pct(float(roic["median_word_recall"])) if roic else "n/a",
        "AG_ABS": f"{float(roic['mean_abs_diff_ai_share_pp']):.2f}" if roic else "n/a",
        "AG_PRE_OFF": pmean("0", "ref_ai_share"), "AG_PRE_ROIC": pmean("0", "other_ai_share"),
        "AG_POST_OFF": pmean("1", "ref_ai_share"), "AG_POST_ROIC": pmean("1", "other_ai_share"),
        "WEAK_PRE": pct(wt.get("weak_only_share_pre")), "WEAK_PRE_NT": pct(wt.get("weak_only_share_pre_non-tech")),
        "WEAK_POST": pct(wt.get("weak_only_share_post")), "MODEL_PRE": pct(model),
        "SAMPLE_N": str(res.get("sample", {}).get("units", "n/a")),
        "SAMPLE_FIRMS": str(res.get("sample", {}).get("firms", "n/a")),
        "GAP_N": str(len(gaps)),
        "GAP_DESC": gap_desc(gaps),
        **coverage_fill(),
        **sector_fill(res),
    }
    html = tpl.read_text(encoding="utf-8")
    for k, v in fill.items():
        html = html.replace("{{" + k + "}}", str(v))
    left = sorted(set(__import__("re").findall(r"\{\{([A-Z_0-9]+)\}\}", html)))
    if left:
        raise SystemExit(f"unfilled placeholders in the brief: {left}")
    data = json.dumps({k: res[k] for k in ("by_quarter", "by_quarter_tier", "pre_post", "within_source", "weak_terms",
                                           "agreement", "sample", "by_sector", "by_quarter_sector")}, separators=(",", ":")).replace("</", "<\\/")
    out = ROOT / "sp493" / "coverage" / "brief_nov13.html"
    out.write_text(html.replace("__DATA__", data), encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


def main():
    sector ={r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
    sp, m7 = load()
    allrows = sp + m7
    groups = ["Mag 7", "S&P 493 tech", "S&P 493 non-tech"]
    res = {"coverage": {"sp493_calls": len(sp), "sp493_firms": len({r["ticker"] for r in sp}),
                        "sp493_tech_firms": len({r["ticker"] for r in sp if r["group"] == "S&P 493 tech"}),
                        "mag7_calls": len(m7), "by_tier": dict(collections.Counter(r["tier"] for r in sp))},
           "by_quarter": by_quarter(allrows, groups),
           "by_quarter_tier": [], "pre_post": [], "within_source": [], "within_firm": {}}
    for tier in ("official", "fool", "secondary", "machine"):
        rs = [r for r in sp if r["tier"] == tier]
        for row in by_quarter([dict(r, group=tier) for r in rs], [tier], ("ai_share",)):
            res["by_quarter_tier"].append(row)
        if any(r["post"] for r in rs) and any(not r["post"] for r in rs):
            res["within_source"] += pre_post(rs, tier, ("ai_share", "ai_core_share"))
    for g in groups:
        res["pre_post"] += pre_post([r for r in allrows if r["group"] == g], g, ci=g != "Mag 7")
    res["pre_post"] += pre_post(sp, "S&P 493 all")
    res["pre_post"] += pre_post([r for r in sp if not r["prepared_only"]], "S&P 493 excl. prepared-remarks-only",
                                ("ai_share",))
    for g in ("S&P 493 tech", "S&P 493 non-tech"):
        rs = [r for r in sp if r["group"] == g]
        res["within_firm"][g] = {"all_sources": within_firm(rs), "same_source_tier": within_firm(rs, same_tier=True),
                                 "core_only_all_sources": within_firm(rs, "ai_core_share")}
    sectors = sorted({r["sector"] for r in sp})
    res["by_sector"] = []
    for sec in sectors:
        res["by_sector"] += pre_post([r for r in sp if r["sector"] == sec], sec, ("ai_share", "ai_core_share"))
    for row in res["by_sector"]:
        row["firms"] = len({r["ticker"] for r in sp if r["sector"] == row["subset"]})
    res["by_quarter_sector"] = by_quarter([dict(r, group=r["sector"]) for r in sp], sectors)
    res["weak_terms"] = weak_terms(sector)
    ag = HERE / "source_agreement_summary.csv"
    res["agreement"] = list(csv.DictReader(open(ag, encoding="utf-8"))) if ag.exists() else None
    key = ROOT / "sp493" / "validation" / "sample_key.csv"
    if key.exists():
        k = list(csv.DictReader(open(key, encoding="utf-8")))
        res["sample"] = {"units": len(k), "firms": len({r["ticker"] for r in k}),
                         "by_filter_tier": dict(collections.Counter(r.get("filter_tier", "") for r in k)),
                         "by_source": dict(collections.Counter(r.get("source_tier", "") for r in k)),
                         "by_period": dict(collections.Counter(r.get("period", "") for r in k))}
    (HERE / "brief_numbers.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_brief(res)
    for r in res["pre_post"]:
        print(r)
    print(json.dumps(res["within_firm"], indent=1))
    print(json.dumps(res["within_source"], indent=1))
    print(json.dumps(res["weak_terms"], indent=1))


if __name__ == "__main__":
    main()
