"""Second pass over the v2 results (Dec 15, 2026): what the first pass did not check.

  1. A 95% interval for the headline: the share of upbeat AI talk that is about plans (planned or hypothetical),
     corrected for model errors, before vs after ChatGPT. tone_time.md gives the two shares with no interval because
     each is one corrected estimate divided by another; here both are bootstrapped together, resampling the coded
     tone-sample sentences within their strata (the same correction and resampling as score_corpus.py / dsl.py).
  2. Same firm, before vs after: is the shift there within firms, or only because new firms started talking about AI?
  3. Firms already talking about AI before ChatGPT vs firms that started after.
  4. Timing: right after ChatGPT vs from 2024 Q4 on (does the model show the rise-and-fall in Prof. Schloetzer's codes?).
  5. How much more AI promising there is per call (counts, not shares).
  6. Sectors, and how concentrated the promising is.

Parts 2-6 use the model's raw per-call scores (call_scores.csv), not corrected for its errors; their intervals
resample firms, so they count firm-to-firm noise but not model error. Numbers only: no sentence text is read.

Usage:  python3 sp493/model/more_findings.py
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results_v2"
OOF = HERE / "out/v2/human_labels/oof_predictions.csv"
LABELS = HERE / "out/v2/human_labels/human_labels.csv"
DRAWS, SEED = 2000, 20261215
PERIODS = ("before ChatGPT", "after ChatGPT")
rows_out, md = [], []


def keep(section, measure, value, lo=None, hi=None, n=None):
    rows_out.append({"section": section, "measure": measure, "value": round(float(value), 5),
                     "ci_lo": "" if lo is None else round(float(lo), 5),
                     "ci_hi": "" if hi is None else round(float(hi), 5), "n": "" if n is None else n})


def pct(v):
    return f"{100 * v:.0f}%"


def rng_txt(lo, hi, pts=False):
    return f"{100 * lo:+.0f} to {100 * hi:+.0f} pts" if pts else f"{100 * lo:.0f}% to {100 * hi:.0f}%"


# ------------------------------------------------------------------ 1. the headline, with an interval
def headline():
    est = pd.read_csv(RES / "corrected_estimates.csv").set_index(["measure", "group", "period"])
    lab = {r["row"]: r for r in csv.DictReader(open(LABELS, encoding="utf-8"))}
    oof = [r for r in csv.DictReader(open(OOF, encoding="utf-8")) if r["task"] == "tone" and r["about_ai_label"]]
    # usable for both measures: not about AI, or about AI with an agreed tone and actuality
    used = [r for r in oof if r["about_ai_label"] == "0" or (r["tone_label"] and r["actuality_label"])]
    univ = pd.read_csv(HERE.parent / "universe.csv")
    tech = set(univ.loc[univ.gics_sector == "Information Technology", "ticker"])
    n_cell = defaultdict(int)
    for r in used:
        n_cell[r["cell"]] += 1
    f = lambda r, k: float(r[k])  # noqa: E731
    is_pos = lambda r: r["about_ai_label"] == "1" and r["tone_label"] == "positive"  # noqa: E731
    items = pd.DataFrame({
        "post": [r["cell"].split("|")[1] == "post" for r in used],
        "tech": [r["ticker"] in tech for r in used],
        "cell": [r["cell"] for r in used],
        "w": [float(lab[r["row"]]["cell_population"]) / n_cell[r["cell"]] for r in used],
        "y_pos": [float(is_pos(r)) for r in used],
        "y_unr": [float(is_pos(r) and r["actuality_label"] != "realized") for r in used],
        "f_pos": [float(f(r, "p_about_ai_1") >= 0.5) * f(r, "p_tone_positive") for r in used],
        "f_unr": [float(f(r, "p_about_ai_1") >= 0.5) * f(r, "p_tone_positive") * (1 - f(r, "p_actuality_realized"))
                  for r in used],
    })
    rng = np.random.default_rng(SEED)
    out = {}
    for group in ("all", "tech", "non-tech"):
        draws, point = {}, {}
        for period in PERIODS:
            mp = est.loc[("positive_ai_share_of_tone_frame", group, period)]
            mu = est.loc[("positive_unrealized_ai_share_of_tone_frame", group, period)]
            N = float(mp.population_sentences)
            d = items[items.post == (period == PERIODS[1])]
            if group != "all":
                d = d[d.tech == (group == "tech")]
            cells = [np.flatnonzero(d.cell.values == c) for c in np.unique(d.cell.values)]
            w, yp, yu, fp_, fu = (d[c].values for c in ("w", "y_pos", "y_unr", "f_pos", "f_unr"))

            def share(idx):
                pos = mp.model_only + np.sum(w[idx] * (yp[idx] - fp_[idx])) / N
                unr = mu.model_only + np.sum(w[idx] * (yu[idx] - fu[idx])) / N
                return unr / pos, pos, unr

            point[period] = share(np.arange(len(d)))
            draws[period] = np.array([share(np.concatenate([g[rng.integers(0, len(g), len(g))] for g in cells]))[0]
                                      for _ in range(DRAWS)])
        for period in PERIODS:
            lo, hi = np.quantile(draws[period], [0.025, 0.975])
            keep("1 headline", f"promise share of upbeat AI talk, {group}, {period}", point[period][0], lo, hi)
        diff = draws[PERIODS[1]] - draws[PERIODS[0]]
        lo, hi = np.quantile(diff, [0.025, 0.975])
        p_up = float((diff > 0).mean())
        keep("1 headline", f"change after ChatGPT, {group}", point[PERIODS[1]][0] - point[PERIODS[0]][0], lo, hi)
        keep("1 headline", f"share of draws where it rose, {group}", p_up)
        out[group] = (point, draws, lo, hi, p_up)
    a = out["all"]
    md.extend([
        "## 1. The headline, now with a 95% range",
        "",
        "Share of upbeat AI talk that is about plans (planned or hypothetical), corrected for the model's errors with "
        "the tone-sample hand codes. Both corrected shares are bootstrapped together (2,000 draws, coded sentences "
        "resampled within their strata).",
        "",
        "| firms | before ChatGPT | after ChatGPT | change | draws where it rose |",
        "|---|---|---|---|---:|",
    ])
    for g, (point, draws, lo, hi, p_up) in out.items():
        b, af = point[PERIODS[0]][0], point[PERIODS[1]][0]
        bl, bh = np.quantile(draws[PERIODS[0]], [0.025, 0.975])
        al, ah = np.quantile(draws[PERIODS[1]], [0.025, 0.975])
        md.append(f"| {g} | {pct(b)} ({rng_txt(bl, bh)}) | {pct(af)} ({rng_txt(al, ah)}) | "
                  f"{100 * (af - b):+.0f} pts ({rng_txt(lo, hi, pts=True)}) | {100 * p_up:.0f}% |")
    verdict = ("the range for the change stays above zero: significant at the 5% level"
               if a[2] > 0 else "the range for the change crosses zero: not significant at the 5% level yet")
    md.extend(["", f"All firms: {verdict}. Tech and non-tech rest on about half the coded sentences each. Points can "
                   "differ by a point from tone_time.md, because here both shares use the same coded sentences (those "
                   "with an agreed tone and actuality, or not about AI).", ""])


# ------------------------------------------------------------------ 2-6. the model's per-call scores
def calls():
    c = pd.read_csv(RES / "call_scores.csv")
    c["q"] = c.calendar_year * 10 + c.calendar_quarter
    c["period"] = np.where(c.post_chatgpt == 0, "before", np.where(c.q >= 20244, "late", "early"))
    c["upbeat"] = c.tone_positive_share_of_ai.fillna(0) * c.ai_sentences
    c["promise"] = c.positive_unrealized_share_of_ai.fillna(0) * c.ai_sentences
    c["done"] = c.upbeat - c.promise
    return c


def firm_boot(df, stat, reps=DRAWS):
    """Bootstrap over firms: stat(df_resampled) for resampled tickers."""
    rng = np.random.default_rng(SEED)
    groups = {t: g for t, g in df.groupby("ticker")}
    keys = np.array(list(groups))
    out = np.empty(reps)
    for r in range(reps):
        pick = keys[rng.integers(0, len(keys), len(keys))]
        out[r] = stat(pd.concat([groups[k] for k in pick], ignore_index=True))
    return np.quantile(out, [0.025, 0.975])


def ratio(df):
    return df.promise.sum() / df.upbeat.sum() if df.upbeat.sum() else np.nan


def within_firm(c):
    """Each firm's promise share before and after, averaged with weight = the firm's upbeat AI sentences after."""
    f = c.groupby(["ticker", "post_chatgpt"])[["promise", "upbeat"]].sum().unstack()
    f = f[(f[("upbeat", 0)] >= 3) & (f[("upbeat", 1)] >= 3)]
    pre = f[("promise", 0)] / f[("upbeat", 0)]
    post = f[("promise", 1)] / f[("upbeat", 1)]
    w = f[("upbeat", 1)]
    return pre, post, w


def model_sections(c):
    # timing
    md.extend(["## 2. Timing: does the model show the rise and fall?", "",
               "Raw model, sentence-weighted. Share of upbeat AI talk that is about plans.", "",
               "| period | promise share | 95% range (firms resampled) | calls |", "|---|---|---|---:|"])
    for per, lab in (("before", "before ChatGPT (to 2022Q3)"), ("early", "right after (2022Q4 to 2024Q3)"),
                     ("late", "later (2024Q4 on)")):
        d = c[c.period == per]
        lo, hi = firm_boot(d, ratio)
        keep("2 timing", f"promise share, {per}", ratio(d), lo, hi, len(d))
        md.append(f"| {lab} | {pct(ratio(d))} | {rng_txt(lo, hi)} | {len(d):,} |")
    md.append("")

    # within firm
    pre, post, w = within_firm(c)
    d = (post - pre)
    avg = float(np.average(d, weights=w))
    rng = np.random.default_rng(SEED)
    boots = []
    for _ in range(DRAWS):
        i = rng.integers(0, len(d), len(d))
        boots.append(np.average(d.values[i], weights=w.values[i]))
    lo, hi = np.quantile(boots, [0.025, 0.975])
    rose = float((d > 0).mean())
    keep("3 same firm", "within-firm change in promise share (weighted by upbeat AI talk after)", avg, lo, hi, len(d))
    keep("3 same firm", "share of firms whose promise share rose", rose, n=len(d))
    md.extend(["## 3. Same firm, before vs after", "",
               f"{len(d)} firms with at least 3 upbeat AI sentences both before and after ChatGPT (raw model). Each "
               "firm's promise share after minus its own share before, averaged with weight = its upbeat AI talk "
               "after (firms resampled for the range).", "",
               f"- Average change within the same firm: **{100 * avg:+.1f} pts** ({rng_txt(lo, hi, pts=True)}).",
               f"- Firms whose promise share rose: {100 * rose:.0f}% of {len(d)}.", ""])

    # incumbents vs newcomers
    pre_ai = c[c.post_chatgpt == 0].groupby("ticker").ai_sentences.sum()
    inc = set(pre_ai[pre_ai >= 10].index)
    c["cohort"] = np.where(c.ticker.isin(inc), "already talking", "new to AI talk")
    md.extend(["## 4. Firms already talking about AI vs new to it", "",
               "Already talking = 10+ AI sentences across a firm's calls before ChatGPT. Raw model.", "",
               "| firms | n | promise share before | promise share after | upbeat AI sentences per call after |",
               "|---|---:|---|---|---:|"])
    for coh in ("already talking", "new to AI talk"):
        d = c[c.cohort == coh]
        b, a = d[d.post_chatgpt == 0], d[d.post_chatgpt == 1]
        lo_a, hi_a = firm_boot(a, ratio)
        nb = b.ticker.nunique()
        keep("4 cohorts", f"promise share after, {coh}", ratio(a), lo_a, hi_a, a.ticker.nunique())
        if b.upbeat.sum() >= 30:
            lo_b, hi_b = firm_boot(b, ratio)
            keep("4 cohorts", f"promise share before, {coh}", ratio(b), lo_b, hi_b, nb)
            before_txt = f"{pct(ratio(b))} ({rng_txt(lo_b, hi_b)})"
        else:
            before_txt = "too little upbeat AI talk"
        md.append(f"| {coh} | {a.ticker.nunique()} | {before_txt} | {pct(ratio(a))} ({rng_txt(lo_a, hi_a)}) | "
                  f"{a.upbeat.mean():.1f} |")
    md.append("")

    # volume
    md.extend(["## 5. Counts, not shares", "",
               "Average per call (raw model). Shares can stay flat while the amount explodes.", "",
               "| per call | before ChatGPT | after ChatGPT | times as many |", "|---|---:|---:|---:|"])
    for col, lab in (("ai_sentences", "AI sentences"), ("upbeat", "upbeat AI sentences"),
                     ("done", "upbeat, about things done"), ("promise", "upbeat, about plans")):
        b, a = c.loc[c.post_chatgpt == 0, col].mean(), c.loc[c.post_chatgpt == 1, col].mean()
        keep("5 counts", f"{lab} per call, before", b)
        keep("5 counts", f"{lab} per call, after", a)
        md.append(f"| {lab} | {b:.2f} | {a:.2f} | {a / b:.1f}× |")
    firms_pre = c[(c.post_chatgpt == 0) & (c.promise >= 1)].ticker.nunique()
    firms_post = c[(c.post_chatgpt == 1) & (c.promise >= 1)].ticker.nunique()
    keep("5 counts", "firms with any call holding 1+ upbeat AI promise sentence, before", firms_pre)
    keep("5 counts", "firms with any call holding 1+ upbeat AI promise sentence, after", firms_post)
    md.extend(["", f"Firms with at least one call holding an upbeat AI promise (1+ sentence): {firms_pre} before, "
                   f"{firms_post} after.", ""])

    # sectors and concentration
    md.extend(["## 6. Sectors and concentration", "",
               "Raw model. Sectors with at least 200 upbeat AI sentences in each period.", "",
               "| sector | promise share before | after | change |", "|---|---:|---:|---:|"])
    sec = []
    for s, d in c.groupby("sector"):
        b, a = d[d.post_chatgpt == 0], d[d.post_chatgpt == 1]
        if b.upbeat.sum() >= 200 and a.upbeat.sum() >= 200:
            sec.append((s, ratio(b), ratio(a)))
    for s, b, a in sorted(sec, key=lambda t: t[2] - t[1], reverse=True):
        keep("6 sectors", f"promise share change, {s}", a - b)
        md.append(f"| {s} | {pct(b)} | {pct(a)} | {100 * (a - b):+.0f} pts |")
    post = c[c.post_chatgpt == 1].groupby("ticker").promise.sum().sort_values(ascending=False)
    top = post.head(max(1, len(post) // 10)).sum() / post.sum()
    top20 = post.head(20).sum() / post.sum()
    keep("6 concentration", "share of upbeat AI promise sentences after ChatGPT from the top 10% of firms", top,
         n=len(post))
    keep("6 concentration", "share from the top 20 firms", top20)
    md.extend(["", f"After ChatGPT, the top 10% of firms ({len(post) // 10}) account for {pct(top)} of all upbeat AI "
                   f"promise sentences; the top 20 firms for {pct(top20)}.", ""])


def main():
    md.extend(["# Second pass over the v2 results (Dec 15, 2026)", "",
               "Produced by `sp493/model/more_findings.py`; numbers in `more_findings.csv`. Section 1 is corrected "
               "for model errors; sections 2-6 use the model's raw per-call scores (call_scores.csv), whose ranges "
               "resample firms and leave out model error.", ""])
    headline()
    c = calls()
    model_sections(c)
    (RES / "more_findings.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    pd.DataFrame(rows_out).to_csv(RES / "more_findings.csv", index=False)
    print("\n".join(md))


if __name__ == "__main__":
    main()
