"""Nov 21 rebuild of the diffusion numbers for the paper: waves (Table 7), level-based lags (Figure 11), the
firms-by-wave appendix (Table A1), the Mag 7 Table 1 rows including Amazon, and the Mag 7 headline figure on core
terms. Everything is written to sp493/figures_nov21/ (PNG, 300 dpi) and sp493/figures_nov21/data/ (CSV/JSON).
figures_nov13/ is never written.

Run from the repo root:   python sp493/figures_nov21/make_figures.py

The wave heat map and the ripple figure are drawn by the committed Nov 13 code (sp493/figures_nov13/make_figures.py:
onset_quarter, fig1_waves, first_cross, fig2_ripple), imported here and pointed at this folder, so the logic exists
once. This script adds the tables, the bootstrap intervals and the comparison with the Nov 13 outputs.

Inputs (all committed; no transcript text is needed)
  sp493/analysis_full/call_measures.csv       one row per S&P 493 call (run_measure.py); zero-unit calls are dropped
  sp493/universe.csv                          ticker -> company name and GICS sector (tech = Information Technology)
  sp493/analysis_full/brief_numbers.json      Mag 7 quarterly core share (used by the Nov 13 ripple figure)
  sp493/analysis_full/mag7_word_share.csv     Mag 7 per call: units, AI units, core-AI units (summarize.py)
  sp493/coverage/full_transcript_coverage.csv why the 6 firms without a measured call have none
  sp493/figures_nov13/data/01_firm_onsets.csv, 02_lags.json   the Nov 13 outputs, read only, for the comparison

Definitions
  Core AI share     core-term sentence units / all sentence units of a call. A firm's or group's value is the
                    unweighted mean of call shares.
  All-terms share   core plus weak-only terms (bare "model", "agent", "algorithm", "autonomous"). Borderline
                    automation/infrastructure units count only in the denominator.
  Pre/post ChatGPT  Mag 7: by calendar quarter, post = 2022 Q4 onward. S&P 493: by call date, post = on or after
                    2022-11-30 (call_measures.post_chatgpt).
  Sustained AI discussion   at least 3 core sentences in a call.
  Onset quarter     the first quarter with sustained AI discussion from which at least half of the firm's calls
                    (that call included) have it.
  Waves (by onset)  before ChatGPT: onset before 2022 Q4; first wave 2022 Q4 - 2023 Q2; between waves 2023 Q3 -
                    2024 Q3; second wave 2024 Q4 - 2026 Q2; not yet: no onset.
  Level-based lag   the follower group's mean level over the last 4 quarters; the first quarter the leader group
                    reached that level and held it for the next 2 quarters (log-linear interpolation between
                    quarters); lag = time from that crossing to the middle of the last 4 quarters. Pairs: Mag 7 ->
                    S&P 493 tech, S&P 493 tech -> S&P 493 non-tech.
  Bootstrap         firm-cluster, 1,000 draws, seed 20261107: firms are resampled with replacement within each
                    group and every series, level and crossing is recomputed.
"""
import csv
import hashlib
import importlib.util
import json
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data"
NOV13 = ROOT / "sp493" / "figures_nov13"
SEED, REPS = 20261107, 1000
FILTER_SHA = "3a9b355c5877e5a665d96bf2881364f95643978978a5438e87a16995e8508dd0"
WAVES = [("pre", "Before ChatGPT", "onset before 2022 Q4"), ("w1", "First wave", "2022 Q4 to 2023 Q2"),
         ("mid", "Between waves", "2023 Q3 to 2024 Q3"), ("w2", "Second wave", "2024 Q4 to 2026 Q2"),
         ("never", "Not yet", "no onset by 2026 Q2")]
WAVE_NAME = {k: n for k, n, _ in WAVES}
NO_CALL_REASON = {"BRK.B": "holds no quarterly earnings calls", "ED": "holds no quarterly earnings calls",
                  "EXPD": "holds no earnings calls (answers written questions in 8-K filings)",
                  "NVR": "holds no earnings calls",
                  "FDXF": "listed 2026-06-01, no call inside the sample window",
                  "VYLR": "listed 2026-10-01, after the sample window"}


def filter_sha():
    return hashlib.sha256((ROOT / "filter_earnings_calls.py").read_bytes()).hexdigest()


def load_nov13():
    """The Nov 13 figure module, writing here instead of figures_nov13/ and at 300 dpi."""
    spec = importlib.util.spec_from_file_location("nov13", NOV13 / "make_figures.py")
    m = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        spec.loader.exec_module(m)
    m.HERE, m.DATA = HERE, DATA
    plt.rcParams["savefig.dpi"] = 300
    return m


# ------------------------------------------------------------------------------------------ tasks 1 and 3
def waves_tables(m):
    """Rewrite 01_firm_onsets.csv in the paper's layout, then Table 7, the Nov 13 comparison and Table A1."""
    raw = pd.read_csv(DATA / "01_firm_onsets.csv", dtype={"onset_quarter": str}).fillna({"onset_quarter": ""})
    ncalls = m.CALLS.groupby("ticker").size()
    firms = pd.DataFrame({
        "ticker": raw.ticker, "company": raw.name, "gics_sector": raw.sector, "tech": raw.tech.astype(int),
        "measured_calls": raw.ticker.map(ncalls).astype(int), "onset_quarter": raw.onset_quarter,
        "wave": raw.bucket.map(WAVE_NAME), "post_chatgpt_core_share_pct": raw.post_mean.round(4)})
    firms.to_csv(DATA / "01_firm_onsets.csv", index=False)

    old = pd.read_csv(NOV13 / "data" / "01_firm_onsets.csv", dtype={"onset_quarter": str}).fillna({"onset_quarter": ""})
    old["wave"] = old.bucket.map(WAVE_NAME)
    rows = []
    for key, name, window in WAVES:
        new_w, old_w = firms[firms.wave == name], old[old.wave == name]
        rows.append({"wave": name, "onset_window": window, "firms": len(new_w), "tech": int(new_w.tech.sum()),
                     "non_tech": int((1 - new_w.tech).sum()), "nov13_firms": len(old_w),
                     "nov13_tech": int(old_w.tech.sum()), "nov13_non_tech": int((~old_w.tech).sum())})
    t7 = pd.DataFrame(rows)
    t7.loc[len(t7)] = ["Total", "", *t7.iloc[:, 2:].sum().tolist()]
    t7.to_csv(DATA / "table7_waves.csv", index=False)

    cmp_ = firms.merge(old[["ticker", "onset_quarter", "wave"]], on="ticker", how="outer", suffixes=("", "_nov13"))
    moved = cmp_[(cmp_.wave != cmp_.wave_nov13) | (cmp_.onset_quarter.fillna("") != cmp_.onset_quarter_nov13.fillna(""))]
    moved[["ticker", "company", "onset_quarter_nov13", "wave_nov13", "onset_quarter", "wave"]].to_csv(
        DATA / "table7_firms_changed_vs_nov13.csv", index=False)

    order = {n: i for i, (_, n, _) in enumerate(WAVES)}
    a1 = firms.assign(o=firms.wave.map(order)).sort_values(["o", "onset_quarter", "company"])
    a1 = a1.rename(columns={"company": "Company", "ticker": "Ticker", "gics_sector": "Sector",
                            "onset_quarter": "Onset quarter", "wave": "Wave"})
    uni = pd.read_csv(ROOT / "sp493" / "universe.csv").set_index("ticker")
    nocall = pd.DataFrame([{"Wave": "No measured call", "Company": uni.security[t], "Ticker": t,
                            "Sector": uni.gics_sector[t], "Onset quarter": "", "Reason": r}
                           for t, r in NO_CALL_REASON.items()]).sort_values("Company")
    cols = ["Wave", "Company", "Ticker", "Sector", "Onset quarter"]
    pd.concat([a1[cols].assign(Reason=""), nocall]).to_csv(DATA / "tableA1_firms_by_wave.csv", index=False)
    md = ["# Table A1. Firms by diffusion wave", "",
          f"*Generated by `sp493/figures_nov21/make_figures.py`. {len(firms)} firms with at least one measured call, "
          "sorted within each wave by onset quarter, then company name. Onset quarter: the first quarter with at "
          "least 3 core-AI sentences from which at least half of the firm's calls have at least 3.*", ""]
    for _, name, window in WAVES:
        g = a1[a1.Wave == name]
        md += [f"## {name} ({window}): {len(g)} firms", "", "| Company | Ticker | Sector | Onset quarter |",
               "|---|---|---|---|"]
        md += [f"| {r.Company} | {r.Ticker} | {r.Sector} | {r['Onset quarter'][:4] + ' ' + r['Onset quarter'][4:] if r['Onset quarter'] else ''} |"
               for _, r in g.iterrows()]
        md.append("")
    md += [f"## No measured call: {len(nocall)} firms", "", "| Company | Ticker | Sector | Reason |", "|---|---|---|---|"]
    md += [f"| {r.Company} | {r.Ticker} | {r.Sector} | {r.Reason} |" for _, r in nocall.iterrows()]
    (DATA / "tableA1_firms_by_wave.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return t7, moved


# ------------------------------------------------------------------------------------------ task 2
def mag7_calls():
    d = pd.read_csv(ROOT / "sp493" / "analysis_full" / "mag7_word_share.csv")
    d["q"] = d.calendar_year.astype(str) + "Q" + d.calendar_quarter.astype(str)
    d["post"] = d.q >= "2022Q4"
    d["core_pct"], d["all_pct"] = d.ai_core_share * 100, d.ai_share * 100
    d["comparable"] = d.units_comparable_to_sentences == 1
    return d


def firm_quarter(df, firm, nq):
    """Per firm x quarter: sum of call core shares and number of calls, so a resampled group mean is one division."""
    firms = sorted(df[firm].unique())
    fi = {f: i for i, f in enumerate(firms)}
    s, n = np.zeros((len(firms), nq)), np.zeros((len(firms), nq))
    np.add.at(s, (df[firm].map(fi).values, df.qi.values), df.core_pct.values)
    np.add.at(n, (df[firm].map(fi).values, df.qi.values), 1)
    return s, n


def lags_bootstrap(m):
    nq = len(m.Q)
    calls = m.CALLS
    m7 = mag7_calls()
    m7 = m7[m7.comparable & m7.q.isin(m.QI)].assign(qi=lambda x: x.q.map(m.QI))
    groups = {"tech": firm_quarter(calls[calls.tech], "ticker", nq),
              "non": firm_quarter(calls[~calls.tech], "ticker", nq), "mag7": firm_quarter(m7, "company", nq)}
    idx, today = np.arange(nq), nq - 2.5

    def series(g, pick=None):
        s, n = groups[g]
        if pick is not None:
            s, n = s[pick], n[pick]
        with np.errstate(invalid="ignore", divide="ignore"):
            return s.sum(0) / n.sum(0)

    def lags(t, n, mm):
        lvl_n, lvl_t = n[-4:].mean(), t[-4:].mean()
        ok = ~np.isnan(mm)
        x_t, x_m = m.first_cross(t, lvl_n, idx), m.first_cross(mm[ok], lvl_t, idx[ok])
        return (today - x_m) / 4, (today - x_t) / 4, lvl_t, lvl_n, x_m, x_t

    point = lags(series("tech"), series("non"), series("mag7"))
    rng = np.random.default_rng(SEED)
    draws = []
    for _ in range(REPS):
        pick = {g: rng.integers(0, len(groups[g][0]), len(groups[g][0])) for g in groups}
        draws.append(lags(series("tech", pick["tech"]), series("non", pick["non"]), series("mag7", pick["mag7"]))[:2])
    draws = np.array(draws)

    def ci(col):
        v = draws[:, col]
        v = v[~np.isnan(v)]
        return [round(float(np.percentile(v, 2.5)), 2), round(float(np.percentile(v, 97.5)), 2)], int(len(v))

    def qname(x):
        return m.Q[int(np.floor(x)) + 1]                 # the first quarter at or above the level

    (ci_m, n_m), (ci_t, n_t) = ci(0), ci(1)
    old = json.load(open(NOV13 / "data" / "02_lags.json"))
    out = {
        "mag7_to_sp493_tech": {
            "follower_last4q_level_pct": round(point[2], 4), "leader_reached_it_in": qname(point[4]),
            "leader_crossing_index": round(point[4], 4), "lag_years": round(point[0], 3), "ci95_years": ci_m,
            "bootstrap_draws_with_a_crossing": n_m, "leader_firms": int(len(groups["mag7"][0])),
            "follower_firms": int(len(groups["tech"][0])), "nov13_lag_years": round(old["lag_years_tech_vs_mag7"], 3),
            "nov13_follower_level_pct": round(old["tech_level_last4"], 4)},
        "sp493_tech_to_non_tech": {
            "follower_last4q_level_pct": round(point[3], 4), "leader_reached_it_in": qname(point[5]),
            "leader_crossing_index": round(point[5], 4), "lag_years": round(point[1], 3), "ci95_years": ci_t,
            "bootstrap_draws_with_a_crossing": n_t, "leader_firms": int(len(groups["tech"][0])),
            "follower_firms": int(len(groups["non"][0])), "nov13_lag_years": round(old["lag_years_nontech_vs_tech"], 3),
            "nov13_follower_level_pct": round(old["nontech_level_last4"], 4)},
        "bootstrap": {"type": "firm-cluster, firms resampled within each group", "draws": REPS, "seed": SEED},
        "today_index": today, "quarters": m.Q,
        "note": "Mag 7 series: the 6 firms with sentence-comparable calls (Amazon's Whisper units excluded), from "
                "2021 Q4. Its interval rests on 6 clusters and is wide by construction."}
    figure_json = json.load(open(DATA / "02_lags.json"))          # what fig2_ripple just wrote, kept for the check
    assert abs(figure_json["lag_years_tech_vs_mag7"] - point[0]) < 0.02, (figure_json, point)
    assert abs(figure_json["lag_years_nontech_vs_tech"] - point[1]) < 1e-9, (figure_json, point)
    out["figure_values"] = {k: figure_json[k] for k in ("lag_years_tech_vs_mag7", "lag_years_nontech_vs_tech")}
    json.dump(out, open(DATA / "02_lags.json", "w"), indent=1)
    return out


# ------------------------------------------------------------------------------------------ task 4
def table1_mag7():
    d = mag7_calls()
    rows = []

    def row(label, g, note=""):
        pre, post = g[~g.post], g[g.post]
        rows.append({"row": label, "calls_pre": len(pre), "core_share_pre_pct": round(pre.core_pct.mean(), 2),
                     "calls_post": len(post), "core_share_post_pct": round(post.core_pct.mean(), 2),
                     "all_terms_pre_pct": round(pre.all_pct.mean(), 2), "all_terms_post_pct": round(post.all_pct.mean(), 2),
                     "note": note})
    row("Mag 7 (sentence-comparable calls; draft row)", d[d.comparable], "6 firms; Amazon and 8 caption-segment calls excluded")
    for c in sorted(d.company.unique()):
        g = d[d.company == c]
        kinds = ", ".join(f"{n} {k}" for k, n in g.unit_type.value_counts().items())
        row(c.title() + " (all calls)", g, kinds)
        if c != "amazon" and (~g.comparable).any():
            row(c.title() + " (sentence-comparable calls)", g[g.comparable])
    row("Mag 7 (all 133 calls)", d, "includes Amazon's Whisper units and caption segments, which are not sentences")
    t = pd.DataFrame(rows)
    t.to_csv(DATA / "table1_mag7_core_share.csv", index=False)
    return t


# ------------------------------------------------------------------------------------------ task 5
def fig_mag7_headline():
    """figures_calls_extended/fig1_headline_ai_talk.png (analysis_calls/01_timeseries.py), with the core share as
    the main series and the all-terms share as a lighter one. Same balanced panel rule: firms with at least 3
    sentence-comparable calls both before and after the launch."""
    colors = {"alphabet": "#0072B2", "amazon": "#E69F00", "apple": "#7F7F7F", "meta": "#CC79A7",
              "microsoft": "#56B4E9", "nvidia": "#009E73", "tesla": "#D55E00"}
    ink, grid, launch = "#222222", "#e6e6e6", "#B22222"
    d = mag7_calls()
    d["x"] = d.calendar_year + (d.calendar_quarter - 1) / 4
    lx = 2022.75 - 0.125
    comp = d[d.comparable]
    pre_n, post_n = comp[~comp.post].groupby("company").size(), comp[comp.post].groupby("company").size()
    bal = sorted(c for c in pre_n.index if pre_n[c] >= 3 and post_n.get(c, 0) >= 3)
    p = comp[comp.company.isin(bal)]
    g, ga = p.groupby("x").core_pct.mean(), p.groupby("x").all_pct.mean()
    pre, post = g[g.index < lx], g[g.index >= lx]
    qs = sorted(d.x.unique())
    with plt.rc_context({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#888888", "axes.labelcolor": ink, "xtick.color": ink, "ytick.color": ink,
                         "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
                         "text.color": ink, "xtick.major.size": 3.5, "ytick.major.size": 3.5}):
        fig, ax = plt.subplots(figsize=(13, 6.2))
        ax.axvspan(lx, max(qs) + 0.3, color="#fdecea", zorder=0)
        ax.axvline(lx, color=launch, lw=2)
        ends = []
        for c in bal:
            dc = p[p.company == c].sort_values("x")
            ax.plot(dc.x, dc.core_pct, color=colors[c], lw=1.4, alpha=0.55, marker="o", ms=4)
            ends.append([dc.core_pct.iloc[-1], c, dc.x.iloc[-1]])
        ends.sort()
        for i in range(1, len(ends)):
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + 2.2)
        for y, c, xq in ends:
            ax.text(xq + 0.08, y, c.title(), color=colors[c], fontsize=10, va="center", fontweight="bold")
        ax.plot(ga.index, ga.values, color="#9a9a9a", lw=2.2, ls=(0, (4, 2)), zorder=4,
                label="All AI terms, including bare \"model\", \"agent\", \"algorithm\" (same firms)")
        ax.plot(g.index, g.values, color=ink, lw=4, marker="o", ms=8, zorder=5,
                label=f"Core AI terms: average of the {len(bal)} firms")
        ax.legend(loc="upper right", bbox_to_anchor=(0.86, 1.0), fontsize=11, frameon=False)
        top = max(46, float(np.ceil(max(p.core_pct.max(), ga.max()) / 2) * 2 + 4))
        ax.annotate(f"{pre.mean():.0f}% of the call\nbefore ChatGPT", xy=(pre.index[len(pre) // 2], pre.mean()),
                    xytext=(2021.9, top * 0.52), fontsize=13, color=ink, ha="left",
                    arrowprops=dict(arrowstyle="-|>", color=ink, lw=1.4))
        ax.annotate(f"{post.mean():.0f}% of the call\nafter ChatGPT", xy=(post.index[len(post) // 2], post.mean()),
                    xytext=(2023.6, top * 0.75), fontsize=13, color=ink, ha="left",
                    arrowprops=dict(arrowstyle="-|>", color=ink, lw=1.4))
        ax.text(lx - 0.05, top * 0.91, "ChatGPT launches\nNov 30, 2022", color=launch, fontsize=11, ha="right",
                fontweight="bold")
        ax.set_xticks(qs[::2])
        ax.set_xticklabels([f"{int(q)} Q{int(round((q % 1) * 4)) + 1}" for q in qs[::2]], fontsize=10)
        ax.set_xlim(min(qs) - 0.2, max(qs) + 1.15)
        ax.set_ylim(0, top)
        ax.set_ylabel("Share of the earnings call that is about AI (%)", fontsize=12)
        ax.set_xlabel("Calendar quarter reported", fontsize=11)
        ax.grid(axis="y", color=grid)
        fig.suptitle("Earnings calls turned sharply toward AI right after ChatGPT (Nvidia was already there)"
                     if "nvidia" in bal else "AI went from a side topic to a core topic on earnings calls right after ChatGPT",
                     fontsize=17, fontweight="bold", x=0.05, ha="left", y=0.985)
        ax.set_title(f"Same {len(bal)} firms the whole way ({', '.join(c.title() for c in bal)}). Each dot is one "
                     "earnings call. Thin lines and the bold line: core AI terms.", fontsize=11, loc="left", color="#444444")
        fig.text(0.05, 0.01, f"Why only these {len(bal)}? They are the firms with at least 3 sentence-comparable calls both "
                 "before and after the launch.\nCore share = sentences with a core AI term / all sentences in the call; "
                 "the dashed line adds weak-only terms.", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0.0, 0.06, 1, 0.95))
        fig.savefig(HERE / "fig1_headline_ai_talk_core.png", dpi=300)
        plt.close(fig)
    pd.DataFrame({"quarter": [f"{int(q)}Q{int(round((q % 1) * 4)) + 1}" for q in g.index], "core_share_pct": g.values.round(4),
                  "all_terms_share_pct": ga.values.round(4)}).assign(firms=", ".join(bal)).to_csv(
        DATA / "fig1_headline_series.csv", index=False)
    return bal, round(pre.mean(), 2), round(post.mean(), 2)


def main():
    sha0 = filter_sha()
    assert sha0 == FILTER_SHA, f"filter_earnings_calls.py changed: {sha0}"
    DATA.mkdir(parents=True, exist_ok=True)
    m = load_nov13()
    print("waves", m.fig1_waves().to_dict())
    print("figure lags (years, non-tech vs tech, tech vs Mag 7)", m.fig2_ripple())
    t7, moved = waves_tables(m)
    print(t7.to_string(index=False))
    print(f"{len(moved)} firms changed onset or wave vs Nov 13")
    lags = lags_bootstrap(m)
    print(json.dumps({k: lags[k] for k in ("mag7_to_sp493_tech", "sp493_tech_to_non_tech")}, indent=1))
    print(table1_mag7().to_string(index=False))
    print("headline figure:", fig_mag7_headline())
    summary = {"filter_sha256_before": sha0, "filter_sha256_after": filter_sha(), "sp493_calls": int(m.N_CALLS),
               "sp493_firms": int(m.N_FIRMS)}
    json.dump(summary, open(DATA / "run_summary.json", "w"), indent=1)
    print(summary)


if __name__ == "__main__":
    main()
