"""Figures for the v2 model (Dec 13, 2026): is the AI talk about results or about the future?

Same look as the Nov 18 meeting charts (sp493/figures_dec12_compare/nov18_charts.py). Inputs are numbers only:
  sp493/model/results_v2/call_scores.csv     per call, from the v2 model (score_corpus.py with SP493_MODEL=v2)
  sp493/model/results_v2/strict_tone.csv     Prof. Schloetzer's strict tone, human codes only (strict_tone.py)
Time (future / present / past) comes from a head trained on word rules, with no human time codes yet, so every chart
that uses it says "exploratory". The strict-tone chart uses no model at all.

  00_at_a_glance            the headline numbers
  01_future_talk            share of sentences about the future: AI talk vs the rest of the call, by quarter
  02_future_tech_nontech    the same for AI talk, tech vs non-tech
  03_upbeat_results_vs_plans   upbeat AI talk split into: about things already real vs planned / hypothetical
  04_strict_tone_human      Prof. Schloetzer's codes: share of upbeat AI talk that is about aims, by period
  05_hype_and_future        calls with more upbeat AI talk: do they talk more about the future elsewhere?
  06_proof_vs_promises      upbeat AI talk, corrected: about things already done vs about plans, before vs after
  07_promise_share_by_group share of upbeat AI talk that's promises: all, tech, non-tech
  08_measures_agree         our hand codes, the corrected model and Prof. Schloetzer's codes, side by side

Usage:  python3 sp493/figures_dec13/make_figures.py [--calls results_v2/call_scores.csv]
"""
import argparse
import csv
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "sp493/model/results_v2"
DATA = HERE / "data"

SURFACE, INK, INK2, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GRID, BASE = "#e6e5df", "#c3c2b7"
C_TECH, C_NON = "#2a78d6", "#eb6834"
C_AI, C_REST = "#6250d6", "#9a9892"                       # AI talk vs the rest of the call
C_REAL, C_PLAN = "#1baf7a", "#e87ba4"                     # upbeat about results vs about plans
LAUNCH, LAUNCH_TINT = "#d23f3f", "#fbefed"
for f in glob.glob("/usr/share/fonts/opentype/inter/*.otf"):
    fm.fontManager.addfont(f)
FONT = "Inter" if any(x.name == "Inter" for x in fm.fontManager.ttflist) else "Helvetica Neue"
plt.rcParams.update({
    "font.family": FONT, "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": BASE, "axes.linewidth": 0.9,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 6, "ytick.major.pad": 6,
    "legend.frameon": False, "savefig.dpi": 200,
})
STAMP = "AI DIFFUSION PROJECT  ·  S&P 493  ·  OUR MODEL (V2)  ·  DEC 13, 2026"
EXPLORATORY = ("Exploratory: future / present / past is read by a model head trained on word rules (will, expect, "
               "plan to, next year...), with no human time codes yet.")


def time_check():
    """The one human check of the time head so far (strict_tone.py --oof), for the footnotes."""
    try:
        s = pd.read_csv(RES / "strict_tone.csv")
        r = s[s.measure == "AUC: P(future), time head"].iloc[0]
    except (FileNotFoundError, IndexError, AttributeError):
        return
    global EXPLORATORY
    EXPLORATORY = ("Exploratory: future / present / past is read by a model head trained on word rules (will, expect, "
                   "plan to, next year...). Only human check so far: on Prof. Schloetzer's\nupbeat AI sentences it "
                   f"separates the ones his strict rule calls aims from the rest, AUC {r.value:.2f} "
                   f"(95% {r.ci_lo:.2f} to {r.ci_hi:.2f}; 0.5 = chance). No human time codes yet.")


def header(fig, kicker, title, sub, top=0.955):
    H = fig.get_figheight()
    fig.text(0.035, top, kicker.upper(), fontsize=10, fontweight="semibold", color=LAUNCH, ha="left", va="top")
    fig.text(0.965, top, STAMP, fontsize=9, color=MUTED, ha="right", va="top", fontweight="medium")
    y = top - 0.30 / H
    fig.text(0.035, y, title, fontsize=22, fontweight="bold", ha="left", va="top", linespacing=1.12)
    y -= (22 * 1.25 * (title.count("\n") + 1) + 8) / 72 / H
    fig.text(0.035, y, sub, fontsize=12.5, color=INK2, ha="left", va="top", linespacing=1.35)
    return y - (12.5 * 1.4 * (sub.count("\n") + 1)) / 72 / H


def footer(fig, text, y=0.02):
    fig.text(0.035, y, text, fontsize=8.8, color=MUTED, ha="left", va="bottom", linespacing=1.45)


def legend_row(fig, x, y, items, fs=11):
    r = fig.canvas.get_renderer()
    for lab, col in items:
        h = 0.009 * fig.get_figwidth() / fig.get_figheight()
        fig.patches.append(Rectangle((x, y - h / 2), 0.009, h, transform=fig.transFigure, fc=col, ec="none"))
        t = fig.text(x + 0.014, y, lab, fontsize=fs, color=INK, va="center", fontweight="medium")
        x += 0.014 + t.get_window_extent(renderer=r).width / fig.bbox.width + 0.025
    return x


def hgrid(ax):
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)


def pct_axis(ax, lo, hi, step):
    ax.set_ylim(lo, hi)
    ticks = np.arange(lo, hi + 1e-9, step)
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{t:g}%" for t in ticks])


def sgn(v):
    """Signed, two decimals, never "-0.00"."""
    return f"{round(float(v), 2) + 0.0:+.2f}"


def save(fig, name):
    fig.savefig(HERE / f"{name}.png")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- data
def load_calls(path):
    c = pd.read_csv(path)
    c["q"] = c.calendar_year.astype(str) + "Q" + c.calendar_quarter.astype(str)
    c["rest"] = c.sentences - c.ai_sentences
    return c


def by_quarter(c, num, den):
    """Sentence-weighted quarterly share: sum(num share x den count) / sum(den count), in percent."""
    g = c.assign(_n=c[num].fillna(0) * c[den], _d=c[den].where(c[num].notna(), 0)).groupby("q")[["_n", "_d"]].sum()
    return 100 * g._n / g._d


def pre_post(c, num, den):
    out = {}
    for post in (0, 1):
        s = c[c.post_chatgpt == post]
        out[post] = 100 * (s[num].fillna(0) * s[den]).sum() / s[den].where(s[num].notna(), 0).sum()
    return out


class Quarters:
    def __init__(self, c):
        self.Q = sorted(c.q.unique())
        self.i = {q: k for k, q in enumerate(self.Q)}
        self.lx = self.i.get("2022Q4", 0) - 0.5            # ChatGPT line (2022 Q4 calls were held in early 2023)

    def x(self, s):
        return [self.i[q] for q in s.index]

    def axis(self, ax, every=2):
        ax.set_xticks(range(0, len(self.Q), every))
        ax.set_xticklabels([f"Q{q[-1]}\n{q[:4]}" for q in self.Q[::every]], fontsize=10)
        ax.set_xlim(-0.6, len(self.Q) - 0.4)
        ax.axvspan(self.lx, len(self.Q) - 0.4, color=LAUNCH_TINT, zorder=0, lw=0)
        ax.axvline(self.lx, color=LAUNCH, lw=1.6, zorder=1)
        ax.text(self.lx - 0.15, 0.985, "ChatGPT\nlaunches", transform=ax.get_xaxis_transform(), ha="right",
                va="top", fontsize=10, color=LAUNCH, fontweight="semibold", linespacing=1.1)


def end_labels(ax, items, gap=0.055):
    """items: (x, y, text, color). Dot at the line's end; labels pushed apart so they never overlap."""
    lo, hi = ax.get_ylim()
    step = gap * (hi - lo)
    items = sorted(items, key=lambda t: t[1])
    ys = [t[1] for t in items]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + step)
    for (x, y, text, color), ty in zip(items, ys):
        ax.text(x + 0.35, ty, text, color=INK, fontsize=11, fontweight="semibold", va="center")
        ax.plot([x], [y], "o", color=color, ms=7, mec=SURFACE, mew=2, zorder=5)


# ---------------------------------------------------------------- figures
def fig1_future(c, QQ):
    ai = by_quarter(c, "time_future_share_of_ai", "ai_sentences")
    rest = by_quarter(c, "time_future_share_of_non_ai", "rest")
    pd.DataFrame({"ai_talk_future_pct": ai.round(2), "rest_of_call_future_pct": rest.round(2)}).to_csv(
        DATA / "01_future_share_by_quarter.csv")
    pp_ai, pp_rest = pre_post(c, "time_future_share_of_ai", "ai_sentences"), pre_post(c, "time_future_share_of_non_ai", "rest")
    fig = plt.figure(figsize=(13.333, 7.5))
    more = pp_ai[1] / pp_rest[1]
    y = header(fig, "Present, past or future",
               f"AI talk is about the future {more:.1f}× as often as the rest of the call",
               f"Share of sentences about the future, by quarter. After ChatGPT: AI talk {pp_ai[1]:.0f}%, everything else "
               f"{pp_rest[1]:.0f}%\n(before: {pp_ai[0]:.0f}% and {pp_rest[0]:.0f}%). Weighted by sentences.")
    ax = fig.add_axes([0.06, 0.17, 0.80, y - 0.23])
    QQ.axis(ax)
    hgrid(ax)
    hi = 10 * np.ceil(max(ai.max(), rest.max()) / 10 + 0.05)
    pct_axis(ax, 0, hi, 10)
    ends = []
    for s, col, lab in ((ai, C_AI, "AI talk"), (rest, C_REST, "Rest of the call")):
        ax.plot(QQ.x(s), s.values, color=col, lw=2.4, zorder=3)
        ends.append((QQ.x(s)[-1], s.values[-1], f"{lab}  {s.values[-1]:.0f}%", col))
    end_labels(ax, ends)
    footer(fig, EXPLORATORY + "\nSource: sp493/model/results_v2/call_scores.csv (time_future_share_of_ai, "
                              "_of_non_ai). AI talk = sentences the model calls AI (P ≥ 0.5).")
    save(fig, "01_future_talk")
    return {"future_ai_pre": pp_ai[0], "future_ai_post": pp_ai[1], "future_rest_pre": pp_rest[0],
            "future_rest_post": pp_rest[1]}


def fig2_future_tech(c, QQ):
    t = by_quarter(c[c.tech == 1], "time_future_share_of_ai", "ai_sentences")
    n = by_quarter(c[c.tech == 0], "time_future_share_of_ai", "ai_sentences")
    pd.DataFrame({"tech_pct": t.round(2), "nontech_pct": n.round(2)}).to_csv(DATA / "02_future_ai_tech_nontech.csv")
    pt, pn = (pre_post(c[c.tech == k], "time_future_share_of_ai", "ai_sentences") for k in (1, 0))
    fig = plt.figure(figsize=(13.333, 7.5))
    lead = "Non-tech" if pn[1] > pt[1] else "Tech"
    y = header(fig, "Present, past or future",
               f"{lead} firms' AI talk leans more on the future",
               f"Share of AI sentences about the future, by quarter. After ChatGPT: tech {pt[1]:.0f}%, non-tech "
               f"{pn[1]:.0f}% (before: {pt[0]:.0f}% and {pn[0]:.0f}%).\nNon-tech quarters before 2023 rest on few AI "
               "sentences, so they jump around.")
    ax = fig.add_axes([0.06, 0.17, 0.80, y - 0.23])
    QQ.axis(ax)
    hgrid(ax)
    hi = 10 * np.ceil(max(t.max(), n.max()) / 10 + 0.05)
    pct_axis(ax, 0, hi, 10)
    ends = []
    for s, col, lab in ((t, C_TECH, "Tech"), (n, C_NON, "Non-tech")):
        ax.plot(QQ.x(s), s.values, color=col, lw=2.4, zorder=3)
        ends.append((QQ.x(s)[-1], s.values[-1], f"{lab}  {s.values[-1]:.0f}%", col))
    end_labels(ax, ends)
    footer(fig, EXPLORATORY + "\nTech = GICS Information Technology. Source: sp493/model/results_v2/call_scores.csv.")
    save(fig, "02_future_tech_nontech")
    return {"future_ai_tech_post": pt[1], "future_ai_nontech_post": pn[1]}


def fig3_upbeat(c, QQ):
    c = c.assign(pos_real=c.tone_positive_share_of_ai - c.positive_unrealized_share_of_ai)
    real = by_quarter(c, "pos_real", "ai_sentences")
    plan = by_quarter(c, "positive_unrealized_share_of_ai", "ai_sentences")
    pd.DataFrame({"upbeat_realized_pct": real.round(2), "upbeat_not_yet_realized_pct": plan.round(2)}).to_csv(
        DATA / "03_upbeat_results_vs_plans.csv")
    pr, pp = pre_post(c, "pos_real", "ai_sentences"), pre_post(c, "positive_unrealized_share_of_ai", "ai_sentences")
    fig = plt.figure(figsize=(13.333, 7.5))
    fell = pr[0] - pr[1] >= 3 and abs(pp[1] - pp[0]) < 2
    y = header(fig, "Upbeat about what?",
               (f"After ChatGPT, upbeat AI talk about things already done fell ({pr[0]:.0f}% to {pr[1]:.0f}%);\n"
                f"upbeat talk about plans stayed flat" if fell else
                "Of the upbeat AI talk, how much is about things not yet real?"),
               f"Share of AI sentences, by quarter, split by what the upbeat talk is about. After ChatGPT: upbeat about "
               f"plans or possibilities {pp[1]:.0f}%,\nupbeat about things already done {pr[1]:.0f}% (before: "
               f"{pp[0]:.0f}% and {pr[0]:.0f}%). The rest of AI talk is neutral or negative.")
    legend_row(fig, 0.06, y - 0.035, [("Upbeat about things already done", C_REAL),
                                       ("Upbeat about plans or possibilities", C_PLAN)])
    ax = fig.add_axes([0.06, 0.17, 0.85, y - 0.29])
    QQ.axis(ax)
    hgrid(ax)
    hi = 10 * np.ceil(max(real.max(), plan.max()) / 10 + 0.3)       # room for the ChatGPT label
    pct_axis(ax, 0, hi, 10)
    ends = []
    for s, col in ((real, C_REAL), (plan, C_PLAN)):
        ax.plot(QQ.x(s), s.values, color=col, lw=2.4, zorder=3)
        ends.append((QQ.x(s)[-1], s.values[-1], f"{s.values[-1]:.0f}%", col))
    end_labels(ax, ends)
    footer(fig, "Tone and actuality (realized / planned / hypothetical) are model heads checked against human codes "
                "(Prof. Schloetzer's 888 and our 175-sentence tone sample;\nsee results_v2/eval_report.md). Each sentence "
                "counts P(positive) × P(not realized). Raw model shares, not corrected. Source: results_v2/call_scores.csv.")
    save(fig, "03_upbeat_results_vs_plans")
    return {"upbeat_plans_pre": pp[0], "upbeat_plans_post": pp[1], "upbeat_real_pre": pr[0], "upbeat_real_post": pr[1]}


def fig4_strict():
    s = pd.read_csv(RES / "strict_tone.csv")
    s = s[(s.view == "human") & (s.measure == "aspirational_of_positive")]
    periods = ["before ChatGPT", "after, early (to 2024Q3)", "after, late (2024Q4 on)"]
    labels = ["Before ChatGPT\n2021 to 2022Q3", "Right after\n2022Q4 to 2024Q3", "Later\n2024Q4 to 2026Q2"]
    s[s.period.isin(periods)].to_csv(DATA / "04_strict_tone_aspirational.csv", index=False)
    fig = plt.figure(figsize=(13.333, 7.5))
    allp = s[(s.period.isin(periods)) & (s.firms == "all")].set_index("period")
    y = header(fig, "Prof. Schloetzer's strict tone  ·  human codes only",
               f"Right after ChatGPT, {100 * allp.loc[periods[1], 'value']:.0f}% of upbeat AI talk was about aims, "
               f"not results",
               "Of the AI sentences he coded positive, the share his strict rule calls aspirational (an aim, a goal, "
               "something that will happen).\nWeighted to all S&P 493 AI talk. Bars: estimate; lines: 95% range. "
               "Few sentences per bar, so the ranges are wide.")
    ax = fig.add_axes([0.07, 0.17, 0.86, y - 0.24])
    hgrid(ax)
    pct_axis(ax, 0, 100, 20)
    w = 0.26
    for k, (firms, col) in enumerate((("all", INK2), ("tech", C_TECH), ("non-tech", C_NON))):
        g = s[s.firms == firms].set_index("period")
        for i, per in enumerate(periods):
            if per not in g.index:
                continue
            r = g.loc[per]
            x = i + (k - 1) * w
            ax.bar(x, 100 * r.value, w * 0.9, color=col, zorder=3)
            ax.plot([x, x], [100 * r.ci_lo, 100 * r.ci_hi], color=INK, lw=1.2, zorder=4)
            ax.text(x, 100 * r.value + 2.5 if r.ci_hi - r.value < 0.06 else 100 * r.ci_hi + 2.5,
                    f"{100 * r.value:.0f}%", ha="center", fontsize=10.5, fontweight="semibold", zorder=5)
            ax.text(x, 2.5, f"n={int(r.n_positive)}", ha="center", fontsize=9, color=SURFACE, fontweight="medium",
                    zorder=5)
    ax.set_xticks(range(3))
    ax.set_xticklabels(labels, fontsize=11)
    ax.tick_params(axis="x", pad=8)
    ax.set_xlim(-0.6, 2.6)
    legend_row(fig, 0.07, y - 0.035, [("All firms", INK2), ("Tech", C_TECH), ("Non-tech", C_NON)])
    footer(fig, "n = his positive AI sentences in that bar. Strict rule (his words, summarized): positive only for a "
                "success or current favorable progress; an aim or future event is neutral.\nIntervals: resampling his "
                "coded sentences within sampling cells. Source: sp493/model/results_v2/strict_tone.csv (strict_tone.py).")
    save(fig, "04_strict_tone_human")
    return {f"strict_aspirational_{p}": 100 * allp.loc[p, "value"] for p in periods}


def fig5_hype_future(c):
    d = c[(c.ai_sentences >= 3) & c.time_future_share_of_non_ai.notna()].copy()
    d["upbeat_ai"] = 100 * d.tone_positive_share_of_ai * d.ai_sentences / d.sentences
    d["future_rest"] = 100 * d.time_future_share_of_non_ai
    d["bin"] = pd.qcut(d.upbeat_ai, 10, labels=False, duplicates="drop")
    b = d.groupby("bin").agg(x=("upbeat_ai", "median"), y=("future_rest", "mean"), n=("upbeat_ai", "size"))
    b.to_csv(DATA / "05_upbeat_vs_future_bins.csv")
    r_plain = d[["upbeat_ai", "future_rest"]].corr().iloc[0, 1]
    dm = d.assign(ux=d.upbeat_ai - d.groupby("ticker").upbeat_ai.transform("mean"),
                  fy=d.future_rest - d.groupby("ticker").future_rest.transform("mean"))
    r_firm = dm[["ux", "fy"]].corr().iloc[0, 1]
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Present, past or future  ·  calls",
               "Calls with more upbeat AI talk also talk more about the future elsewhere" if r_plain > 0.1 else
               "Calls with more upbeat AI talk are, if anything, a little less about the future elsewhere"
               if r_plain < -0.1 else "Upbeat AI talk and future talk in the rest of the call barely move together",
               f"Each dot: a tenth of the {len(d):,} calls with 3+ AI sentences, by how much upbeat AI talk they have. "
               f"Correlation over calls {sgn(r_plain)};\nwithin the same firm {sgn(r_firm)}. A description, not a cause.")
    ax = fig.add_axes([0.08, 0.21, 0.84, y - 0.27])
    hgrid(ax)
    ax.plot(b.x, b.y, "-", color=BASE, lw=1.2, zorder=2)
    ax.plot(b.x, b.y, "o", color=C_AI, ms=10, mec=SURFACE, mew=2, zorder=3)
    ax.set_xlabel("Upbeat AI sentences, % of the call's sentences (median of each tenth)")
    ax.set_ylabel("Rest of the call about the future (%)")
    ax.set_ylim(0, 10 * np.ceil(b.y.max() / 10 + 0.05))            # from zero: tiny differences stay tiny
    ax.set_xlim(0, None)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    footer(fig, EXPLORATORY + "\nRest of the call = sentences the model does not call AI, so no sentence is on both "
                              "axes. Source: results_v2/call_scores.csv; tone_time.md has firm-and-quarter intervals.")
    save(fig, "05_hype_and_future")
    return {"corr_calls": r_plain, "corr_within_firm": r_firm, "calls": len(d)}


def fig0_glance(n, calls):
    fig = plt.figure(figsize=(13.333, 7.5))
    ratio = n["future_ai_post"] / n["future_rest_post"]
    first = (f"AI talk is about the future {ratio:.1f}× as often as the rest of the call" if ratio >= 1.15 else
             "AI talk is about the future about as often as the rest of the call" if ratio > 0.87 else
             "AI talk is about the future less often than the rest of the call")
    y = header(fig, "The v2 model at a glance", first + ",\nand right after ChatGPT most upbeat AI talk was about aims",
               f"Model numbers: all {calls:,} S&P 493 calls. Human numbers: Prof. Schloetzer's strict tone on his coded "
               "sentences.")
    tiles = [(f"{n['future_ai_post']:.0f}%", "of AI talk is about the\nfuture, after ChatGPT",
              f"vs {n['future_rest_post']:.0f}% of the rest of\nthe call (exploratory)"),
             (f"{n['upbeat_real_post'] - n['upbeat_real_pre']:+.0f} pts", "upbeat AI talk about things\nalready "
              "done, after ChatGPT", f"{n['upbeat_real_pre']:.0f}% of AI talk before, {n['upbeat_real_post']:.0f}% "
              f"after;\nupbeat about plans: {n['upbeat_plans_pre']:.0f}% and {n['upbeat_plans_post']:.0f}%"),
             (f"{n['strict_aspirational_after, early (to 2024Q3)']:.0f}%", "of upbeat AI talk was about\naims "
              "right after ChatGPT", f"human codes; {n['strict_aspirational_after, late (2024Q4 on)']:.0f}% from "
              f"2024Q4 on,\n{n['strict_aspirational_before ChatGPT']:.0f}% before. Wide ranges"),
             (sgn(n["corr_within_firm"]), "correlation, same firm:\nupbeat AI talk vs future\ntalk elsewhere",
              f"{sgn(n['corr_calls'])} over all calls\n(exploratory)")]
    w, gap, top = 0.215, 0.025, y - 0.05
    bottom = top - 0.50
    for k, (big, mid, small) in enumerate(tiles):
        x = 0.035 + k * (w + gap)
        fig.patches.append(Rectangle((x, bottom), w, top - bottom, transform=fig.transFigure, fc="#f3f2ee", ec="none"))
        fig.text(x + 0.016, top - 0.035, big, fontsize=40, fontweight="bold", va="top")
        fig.text(x + 0.016, top - 0.19, mid, fontsize=12.5, fontweight="semibold", va="top", linespacing=1.3)
        fig.text(x + 0.016, top - 0.355, small, fontsize=10.5, color=INK2, va="top", linespacing=1.35)
    footer(fig, EXPLORATORY + "\nThe strict-tone numbers rest on few sentences (wide ranges, Fig 4). Model shares are "
                              "raw, not corrected. Sources: sp493/model/results_v2/call_scores.csv, strict_tone.csv.")
    save(fig, "00_at_a_glance")


# ---------------------------------------------------------------- the story, in three charts (06-08)
PERIODS = ("before ChatGPT", "after ChatGPT")


def corrected():
    """Model shares corrected for its errors with the hand codes: {(measure, group, period): (value, lo, hi)} in %."""
    e = pd.read_csv(RES / "corrected_estimates.csv")
    return {(r.measure, r.group, r.period): (100 * r.corrected, 100 * r.ci_lo, 100 * r.ci_hi) for r in e.itertuples()}


def promise_share(E, group, period):
    """Share of upbeat AI talk that is planned or hypothetical: one corrected share over another (no interval).
    Same division as tone_time.md, so the numbers match it."""
    plan = E[("positive_unrealized_ai_share_of_tone_frame", group, period)][0]
    pos = E[("positive_ai_share_of_tone_frame", group, period)][0]
    return 100 * plan / pos


def dumbbell(ax, rows, xmax=100):
    """rows: (label, before, after, before_ci or None, after_ci or None). Hollow dot = before, pink dot = after."""
    n = len(rows)
    for i, (lab, b, a, bci, aci) in enumerate(rows):
        y = n - 1 - i
        for ci, dy, col in ((bci, 0.17, MUTED), (aci, -0.17, C_PLAN)):
            if ci:
                ax.plot(ci, [y + dy] * 2, color=col, lw=1.6, solid_capstyle="butt", zorder=2)
                for x in ci:
                    ax.plot([x, x], [y + dy - 0.045, y + dy + 0.045], color=col, lw=1.6, zorder=2)
        ax.annotate("", xy=(a, y), xytext=(b, y), zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.6, shrinkA=9, shrinkB=9, mutation_scale=14))
        ax.plot(b, y, "o", ms=14, mfc=SURFACE, mec=MUTED, mew=2.4, zorder=4)
        ax.plot(a, y, "o", ms=14, color=C_PLAN, mec=SURFACE, mew=2, zorder=4)
        lo, hi = (b, a) if b <= a else (a, b)
        ax.text(lo - 0.022 * xmax, y, f"{(b if b <= a else a):.0f}%", ha="right", va="center", fontsize=12.5,
                fontweight="semibold", color=INK2 if b <= a else INK)
        ax.text(hi + 0.022 * xmax, y, f"{(a if b <= a else b):.0f}%", ha="left", va="center", fontsize=12.5,
                fontweight="semibold", color=INK if b <= a else INK2)
        ax.text(1.01, y, f"{a - b:+.0f} pts", transform=ax.get_yaxis_transform(), ha="left", va="center",
                fontsize=14, fontweight="bold", color=INK)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=12.5, linespacing=1.3)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(0, xmax)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)


def fig6_proof_vs_promises(E):
    real = [E[("positive_realized_ai_share_of_tone_frame", "all", p)] for p in PERIODS]
    plan = [E[("positive_unrealized_ai_share_of_tone_frame", "all", p)] for p in PERIODS]
    pos = [E[("positive_ai_share_of_tone_frame", "all", p)] for p in PERIODS]
    pd.DataFrame({"period": PERIODS, "upbeat_about_done_pct": [r[0] for r in real],
                  "upbeat_about_plans_pct": [p[0] for p in plan]}).round(2).to_csv(
        DATA / "06_proof_vs_promises.csv", index=False)
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Upbeat AI talk  ·  corrected for model errors",
               "Firms stayed about as upbeat on AI, but less of it was\nabout things AI had already done",
               "Upbeat AI talk as a share of all AI talk, split by what it's about. Corrected for the model's errors "
               "with our hand codes.")
    legend_row(fig, 0.07, y - 0.03, [("About things already done", C_REAL), ("About plans (not done yet)", C_PLAN)])
    ax = fig.add_axes([0.07, 0.17, 0.62, y - 0.25])
    hgrid(ax)
    pct_axis(ax, 0, 80, 20)
    w = 0.52
    for i in range(2):
        r, p = real[i][0], plan[i][0]
        ax.bar(i, r, w, color=C_REAL, ec=SURFACE, lw=2, zorder=3)
        ax.bar(i, p, w, bottom=r, color=C_PLAN, ec=SURFACE, lw=2, zorder=3)
        ax.text(i, r / 2, f"{r:.0f}%", ha="center", va="center", fontsize=17, fontweight="bold", color=INK, zorder=4)
        ax.text(i, r + p / 2, f"{p:.0f}%", ha="center", va="center", fontsize=17, fontweight="bold", color=INK,
                zorder=4)
        ax.text(i, r + p + 2, f"{r + p:.0f}% upbeat", ha="center", va="bottom", fontsize=12.5, fontweight="semibold",
                color=INK2)
    x = 1 + w / 2 + 0.06
    ax.text(x, real[1][0] / 2, f"{real[1][0] - real[0][0]:+.0f} pts", va="center", fontsize=15, fontweight="bold")
    ax.text(x, real[1][0] + plan[1][0] / 2, f"{plan[1][0] - plan[0][0]:+.0f} pts", va="center", fontsize=15,
            fontweight="bold")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Before ChatGPT\n2021 to 2022Q3", "After ChatGPT\n2022Q4 to 2026Q2"], fontsize=12)
    ax.set_xlim(-0.55, 1.75)
    rng = lambda t: f"{t[0]:.0f}% ({t[1]:.0f} to {t[2]:.0f})"            # noqa: E731
    fig.text(0.73, y - 0.12, "What changed", fontsize=13, fontweight="bold", va="top")
    fig.text(0.73, y - 0.17, "Talk about results shrank and talk\nabout plans grew, while the total\nbarely moved. "
             "More of the hype is\npromises.", fontsize=12, color=INK2, va="top", linespacing=1.4)
    fig.text(0.73, y - 0.36, "Not proven yet", fontsize=13, fontweight="bold", va="top")
    fig.text(0.73, y - 0.41, "The before and after ranges overlap\n(below), so chance can't be ruled\nout. More hand "
             "codes will tell.", fontsize=12, color=INK2, va="top", linespacing=1.4)
    footer(fig, f"95% ranges, before then after. About things done: {rng(real[0])}, then {rng(real[1])}. About plans: "
                f"{rng(plan[0])}, then {rng(plan[1])}. All upbeat, estimated on its own: {rng(pos[0])}, then "
                f"{rng(pos[1])}.\nAI talk here = "
                "sentences both the keyword filter and the model call AI. Plans = planned or hypothetical. Source: "
                "sp493/model/results_v2/corrected_estimates.csv.")
    save(fig, "06_proof_vs_promises")


def fig7_promises_by_group(E):
    groups = [("all", "All firms"), ("tech", "Tech firms"), ("non-tech", "Non-tech firms")]
    vals = {g: [promise_share(E, g, p) for p in PERIODS] for g, _ in groups}
    pd.DataFrame([(g, *v) for g, v in vals.items()], columns=["firms", "before_pct", "after_pct"]).round(2).to_csv(
        DATA / "07_promise_share_by_group.csv", index=False)
    fig = plt.figure(figsize=(13.333, 7.5))
    t = vals["tech"]
    y = header(fig, "Share of upbeat AI talk that's promises  ·  corrected for model errors",
               f"Tech firms shifted the most: promises went from {t[0]:.0f}% to {t[1]:.0f}%\nof their upbeat AI talk",
               "Of the upbeat AI talk, the share about plans rather than things already done, before vs after ChatGPT.")
    legend_row(fig, 0.2, y - 0.03, [("Before ChatGPT", MUTED), ("After ChatGPT", C_PLAN)])
    ax = fig.add_axes([0.2, 0.17, 0.66, y - 0.26])
    dumbbell(ax, [(lab, *vals[g], None, None) for g, lab in groups], xmax=60)
    footer(fig, "Each share is one corrected estimate divided by another, so it has no 95% range yet; the ranges of "
                "its parts overlap (chart 06). Tech firms should have the most real AI\nto report, yet they moved the "
                "most toward promises. Source: sp493/model/results_v2/corrected_estimates.csv.")
    save(fig, "07_promise_share_by_group")


def fig8_measures_agree(E):
    tt = pd.read_csv(RES / "tone_time.csv")
    co = {p: tt[(tt.view == "coders") & (tt.group == p) & (tt.subject == "positive")
                & (tt.measure == "planned_or_hypothetical_share")].iloc[0] for p in PERIODS}
    st = pd.read_csv(RES / "strict_tone.csv")
    js = {p: st[(st.view == "human") & (st.period == p) & (st.firms == "all")
                & (st.measure == "aspirational_of_positive")].iloc[0] for p in PERIODS}
    early = st[(st.view == "human") & (st.period == "after, early (to 2024Q3)") & (st.firms == "all")
               & (st.measure == "aspirational_of_positive")].value.iloc[0]
    pc = lambda r: (100 * r.ci_lo, 100 * r.ci_hi)                          # noqa: E731
    n_co, n_js = sum(int(co[p].n) for p in PERIODS), sum(int(js[p].n_positive) for p in PERIODS)
    rows = [(f"Our hand codes\nno model, {n_co} upbeat AI sentences", 100 * co[PERIODS[0]].value,
             100 * co[PERIODS[1]].value, pc(co[PERIODS[0]]), pc(co[PERIODS[1]])),
            ("The model, corrected\nevery call, 2021 to 2026", promise_share(E, "all", PERIODS[0]),
             promise_share(E, "all", PERIODS[1]), None, None),
            (f"Prof. Schloetzer's strict codes\nno model, {n_js} upbeat AI sentences", 100 * js[PERIODS[0]].value,
             100 * js[PERIODS[1]].value, pc(js[PERIODS[0]]), pc(js[PERIODS[1]]))]
    pd.DataFrame([(r[0].split("\n")[0], r[1], r[2], *(r[3] or ("", "")), *(r[4] or ("", ""))) for r in rows],
                 columns=["measure", "before_pct", "after_pct", "before_lo", "before_hi", "after_lo", "after_hi"]).round(
        2).to_csv(DATA / "08_measures_agree.csv", index=False)
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Three measures  ·  same direction",
               "Hand codes and the model agree: after ChatGPT, more of the\nupbeat AI talk is about promises",
               "Share of upbeat AI talk about plans or aims rather than results. Dots: estimate; thin lines: 95% range.")
    legend_row(fig, 0.27, y - 0.03, [("Before ChatGPT", MUTED), ("After ChatGPT", C_PLAN)])
    ax = fig.add_axes([0.27, 0.19, 0.62, y - 0.28])
    dumbbell(ax, rows, xmax=100)
    footer(fig, "Levels differ because the rules differ: Prof. Schloetzer's strict rule counts any aim or goal as not a "
                "result; ours counts only planned or hypothetical. His right-after period alone\n(2022Q4 to 2024Q3): "
                f"{100 * early:.0f}%. The model is corrected with our hand codes, so the top two rows share data; his "
                "codes are a separate sample. Every row's ranges overlap:\na consistent direction, not yet "
                "statistically significant. Sources: sp493/model/results_v2/tone_time.csv, corrected_estimates.csv, "
                "strict_tone.csv.")
    save(fig, "08_measures_agree")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--calls", default=str(RES / "call_scores.csv"))
    a = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    c = load_calls(a.calls)
    need = ["time_future_share_of_ai", "time_future_share_of_non_ai", "tone_positive_share_of_ai",
            "positive_unrealized_share_of_ai"]
    missing = [m for m in need if m not in c]
    if missing:
        raise SystemExit(f"{a.calls} lacks {missing}: is it the v2 model's call_scores.csv?")
    QQ = Quarters(c)
    time_check()
    n = {}
    n.update(fig1_future(c, QQ))
    n.update(fig2_future_tech(c, QQ))
    n.update(fig3_upbeat(c, QQ))
    n.update(fig4_strict())
    n.update(fig5_hype_future(c))
    fig0_glance(n, len(c))
    E = corrected()
    fig6_proof_vs_promises(E)
    fig7_promises_by_group(E)
    fig8_measures_agree(E)
    pd.Series(n).round(4).to_csv(DATA / "summary.csv", header=["value"])
    print({k: round(float(v), 3) for k, v in n.items()})


if __name__ == "__main__":
    main()
