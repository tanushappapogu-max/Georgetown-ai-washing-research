"""Figures from the trained model (Dec 11, 2026 run): AI talk and tone across the S&P 493.

Run from the repo root:  python3 sp493/figures_dec11/make_figures.py
Writes PNGs and one combined PDF to sp493/figures_dec11/, and the exact numbers each figure plots to data/.

Inputs (numbers only, no transcript text):
  sp493/model/results/call_scores.csv          one row per call: model AI share, keyword-filter core share, tone mix
  sp493/model/results/corrected_estimates.csv  before/after estimates corrected with the hand-coded sentences (DSL)
  sp493/model/results/eval_metrics.json        how well the model matches the hand-coded labels

Style copied from sp493/figures_nov13/make_figures.py (the Nov 13/18 meeting figures). Inter is not installed on this
Mac, so the text is set in Helvetica Neue. Definitions: calendar quarter of the call; ChatGPT line between 2022 Q3 and
2022 Q4 calls; "AI share" = sentences the model scores P(about AI) >= 0.5 / all sentences on the call.
Tone is exploratory (the pre-registered plan): the tone head agrees with the hand coder on positive-vs-not 66% of the
time (kappa 0.31). Specificity and actuality have no human labels and are not shown.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "sp493/model/results"
DATA = HERE / "data"
DATA.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- design tokens (same as Nov 13)
SURFACE, INK, INK2, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GRID, BASE = "#e6e5df", "#c3c2b7"
C_TECH, C_NON, C_ALL = "#2a78d6", "#eb6834", "#2b2a27"
LAUNCH, LAUNCH_TINT = "#d23f3f", "#fbefed"
C_FILTER = "#a8a79d"                     # keyword filter: neutral, so the model's group color carries identity
FONT = "Helvetica Neue"
plt.rcParams.update({
    "font.family": FONT, "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": BASE, "axes.linewidth": 0.9,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 6, "ytick.major.pad": 6,
    "legend.frameon": False, "savefig.dpi": 200,
})

# ---------------------------------------------------------------- data
C = pd.read_csv(RES / "call_scores.csv")
C["q"] = C.calendar_year.astype(str) + "Q" + C.calendar_quarter.astype(str)
Q = sorted(C.q.unique())
QI = {q: i for i, q in enumerate(Q)}
C["qi"] = C.q.map(QI)
C["model_pct"] = C.model_ai_share * 100
C["filter_pct"] = C.keyword_core_share * 100
C["pos_n"] = C.tone_positive_share_of_ai.fillna(0) * C.ai_sentences
C["neg_n"] = C.tone_negative_share_of_ai.fillna(0) * C.ai_sentences
LX = QI["2022Q4"] - 0.5
EST = pd.read_csv(RES / "corrected_estimates.csv")
EV = json.load(open(RES / "eval_metrics.json"))
N_CALLS, N_FIRMS = len(C), C.ticker.nunique()
NF = C.groupby("tech").ticker.nunique()
TECH = "Information Technology"
GROUPS = [("all", "All firms", N_FIRMS, C_ALL), ("tech", "Tech", NF[1], C_TECH),
          ("non-tech", "Everyone else", NF[0], C_NON)]
PDF = PdfPages(HERE / "SP493_model_figures_Dec11.pdf")


def est(measure, group, period):
    r = EST[(EST.measure == measure) & (EST.group == group) & (EST.period == period)].iloc[0]
    return r


def qlabel(q, two_line=False):
    return f"Q{q[-1]}\n{q[:4]}" if two_line else f"{q[:4]} Q{q[-1]}"


# ---------------------------------------------------------------- layout helpers (as in Nov 13)
def new_fig(w=13.333, h=7.5):
    return plt.figure(figsize=(w, h))


def header(fig, kicker, title, sub, top=0.955):
    H = fig.get_figheight()
    fig.text(0.035, top, kicker.upper(), fontsize=10, fontweight="bold", color=LAUNCH, ha="left", va="top")
    fig.text(0.965, top, "AI-WASHING PROJECT  ·  S&P 493  ·  OUR MODEL  ·  DEC 11, 2026", fontsize=9, color=MUTED,
             ha="right", va="top")
    nlines = title.count("\n") + 1
    y = top - 0.30 / H
    fig.text(0.035, y, title, fontsize=22, fontweight="bold", ha="left", va="top", linespacing=1.12)
    y -= (22 * 1.25 * nlines + 8) / 72 / H
    nsub = sub.count("\n") + 1
    fig.text(0.035, y, sub, fontsize=12.5, color=INK2, ha="left", va="top", linespacing=1.35)
    return y - (12.5 * 1.4 * nsub) / 72 / H


def footer(fig, text, y=0.02):
    fig.text(0.035, y, text, fontsize=8.8, color=MUTED, ha="left", va="bottom", linespacing=1.45)


def quarter_axis(ax, every=4, two_line=True, label_launch=True, fs=10):
    ax.set_xticks(range(0, len(Q), every))
    ax.set_xticklabels([qlabel(q, two_line) for q in Q[::every]], fontsize=fs)
    ax.set_xlim(-0.6, len(Q) - 0.4)
    ax.axvspan(LX, len(Q) - 0.4, color=LAUNCH_TINT, zorder=0, lw=0)
    ax.axvline(LX, color=LAUNCH, lw=1.6, zorder=1)
    if label_launch:
        ax.text(LX - 0.2, 0.985, "ChatGPT\nlaunches", transform=ax.get_xaxis_transform(), ha="right", va="top",
                fontsize=10, color=LAUNCH, fontweight="bold", linespacing=1.1)


def hgrid(ax):
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)


def pct_ticks(ax, ticks, fs=10):
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{t:g}%" for t in ticks], fontsize=fs)
    ax.spines["left"].set_visible(False)


def legend_row(fig, x, y, items, fs=11):
    """items: (label, color, kind) with kind 'line', 'dash', 'box' or 'ring'. Text stays in ink."""
    r = fig.canvas.get_renderer()
    asp = fig.get_figwidth() / fig.get_figheight()
    for lab, col, kind in items:
        if kind == "box":
            h = 0.009 * asp
            fig.patches.append(Rectangle((x, y - h / 2), 0.009, h, transform=fig.transFigure, fc=col, ec="none"))
            w0 = 0.009
        elif kind == "ring":
            fig.lines.append(plt.Line2D([x + 0.005], [y], transform=fig.transFigure, marker="o", ms=7, mfc=SURFACE,
                                        mec=INK, mew=1.5, ls="none"))
            w0 = 0.01
        else:
            fig.lines.append(plt.Line2D([x, x + 0.024], [y, y], transform=fig.transFigure, color=col,
                                        lw=2.4 if kind == "line" else 1.8, ls="-" if kind == "line" else (0, (3, 2))))
            w0 = 0.024
        t = fig.text(x + w0 + 0.006, y, lab, fontsize=fs, color=INK, va="center")
        x += w0 + 0.006 + t.get_window_extent(renderer=r).width / fig.bbox.width + 0.025
    return x


def save(fig, name):
    fig.savefig(HERE / f"{name}.png")
    PDF.savefig(fig)
    plt.close(fig)
    print("wrote", name)


def end_label(ax, x, y, text, dy=0, color=INK, bold=False):
    ax.annotate(text, (x, y), xytext=(8, dy), textcoords="offset points", ha="left", va="center", fontsize=10.5,
                color=color, fontweight="bold" if bold else "normal", annotation_clip=False)


# ======================================================================================= FIG 1: AI talk over time
def fig1_talk():
    m = C.groupby(["tech", "qi"])[["model_pct", "filter_pct"]].mean()
    fig = new_fig(13.333, 7.5)
    yb = header(fig, "Fig 1 · AI talk, measured two ways",
                "Our model and the keyword filter tell the same story:\n"
                "AI talk took off after ChatGPT, and it is still climbing",
                "Share of each call's sentences that are about AI, averaged over the quarter's calls. "
                "The model counts about twice as many\nsentences as the filter does; Fig 2 corrects that with the "
                "hand-coded sentences.")
    legend_row(fig, 0.06, yb - 0.035, [("Our model", INK2, "line"), ("Keyword filter (core AI terms)", C_FILTER, "dash")])
    gs = fig.add_gridspec(1, 2, left=0.06, right=0.9, bottom=0.15, top=yb - 0.115, wspace=0.42)
    panels = [(1, "Tech firms", C_TECH, [0, 5, 10, 15], 18), (0, "Everyone else", C_NON, [0, 1, 2, 3], 3.6)]
    out = {}
    for k, (t, name, col, ticks, top) in enumerate(panels):
        ax = fig.add_subplot(gs[0, k])
        d = m.loc[t]
        hgrid(ax)
        quarter_axis(ax, label_launch=True)
        ax.fill_between(d.index, 0, d.model_pct, color=col, alpha=0.12, lw=0, zorder=2)
        ax.plot(d.index, d.filter_pct, color=C_FILTER, lw=1.9, ls=(0, (3, 2)), zorder=3)
        ax.plot(d.index, d.model_pct, color=col, lw=2.6, zorder=4)
        ax.scatter([d.index[-1]], [d.model_pct.iloc[-1]], s=34, color=col, zorder=5, edgecolor=SURFACE, lw=1.2)
        ax.set_ylim(0, top)
        pct_ticks(ax, ticks)
        ax.text(0, 1.045, name, transform=ax.transAxes, fontsize=14, fontweight="bold", va="bottom")
        ax.text(1, 1.045, f"{NF[t]} firms  ·  y-axis to {top:g}%", transform=ax.transAxes, fontsize=9.5,
                color=MUTED, va="bottom", ha="right")
        xe = d.index[-1]
        end_label(ax, xe, d.model_pct.iloc[-1], f"{d.model_pct.iloc[-1]:.1f}%  model", bold=True)
        end_label(ax, xe, d.filter_pct.iloc[-1], f"{d.filter_pct.iloc[-1]:.1f}%  filter", color=INK2)
        pre = C[(C.tech == t) & (C.post_chatgpt == 0)][["model_pct", "filter_pct"]].mean()
        ax.text(0.02, 0.6, f"Before ChatGPT:\n{pre.model_pct:.1f}% model\n{pre.filter_pct:.1f}% filter",
                transform=ax.transAxes, fontsize=9.5, color=INK2, va="top", linespacing=1.35)
        out[name] = d
    footer(fig, f"One row per firm per quarter: {N_CALLS:,} calls from {N_FIRMS} firms, 2021 Q1 to 2026 Q2. Model: "
                "sentences scored P(about AI) ≥ 0.5. In the hand-coded sample, the model's extra sentences beyond the "
                "filter's core terms\nwere right about half the time, so its level runs high; its timing is the point "
                "here. Source: sp493/model/results/call_scores.csv.", y=0.018)
    save(fig, "01_ai_talk_two_measures")
    pd.concat(out, axis=1).set_axis(Q, axis=0).round(3).to_csv(DATA / "01_ai_share_by_quarter_pct.csv")


# ======================================================================================= FIG 2: corrected before / after
def fig2_corrected():
    fig = new_fig(13.333, 7.5)
    r_all = est("ai_share", "all", "after ChatGPT").corrected / est("ai_share", "all", "before ChatGPT").corrected
    pops = {}
    for g, *_ in GROUPS:
        b, a = est("positive_ai_share_of_core", g, "before ChatGPT"), est("positive_ai_share_of_core", g, "after ChatGPT")
        bb, aa = est("ai_share", g, "before ChatGPT"), est("ai_share", g, "after ChatGPT")
        pops[g] = (b.population_sentences / bb.population_sentences * 100,
                   a.population_sentences / aa.population_sentences * 100)
    f_all = pops["all"][1] / pops["all"][0]
    yb = header(fig, "Fig 2 · How much AI talk rose, corrected",
                f"However you measure it, AI talk is many times higher after ChatGPT:\n"
                f"about {r_all:.0f}× by our corrected model, {f_all:.0f}× by the keyword filter",
                "Share of all sentences that are about AI, before and after ChatGPT. The model's numbers are corrected "
                "with the 888 hand-coded\nsentences (design-based correction), with 95% intervals. Each panel has its "
                "own scale.")
    legend_row(fig, 0.06, yb - 0.035, [("Keyword filter (core terms)", C_FILTER, "box"),
                                       ("Our model, corrected (colored bar, 95% interval)", INK2, "box"),
                                       ("Our model before correction", INK, "ring")])
    gs = fig.add_gridspec(1, 3, left=0.06, right=0.985, bottom=0.15, top=yb - 0.11, wspace=0.28)
    rows = []
    for k, (g, name, nf, col) in enumerate(GROUPS):
        ax = fig.add_subplot(gs[0, k])
        hgrid(ax)
        vals = []
        for i, per in enumerate(["before ChatGPT", "after ChatGPT"]):
            e = est("ai_share", g, per)
            fv, cv = pops[g][i], e.corrected * 100
            lo, hi, mo = e.ci_lo * 100, e.ci_hi * 100, e.model_only * 100
            x0 = i * 1.0
            ax.bar(x0 - 0.19, fv, width=0.34, color=C_FILTER, zorder=2)
            ax.bar(x0 + 0.19, cv, width=0.34, color=col, zorder=2)
            ax.plot([x0 + 0.19] * 2, [max(lo, 0), hi], color=INK, lw=1.3, zorder=4)
            for yy in (max(lo, 0), hi):
                ax.plot([x0 + 0.14, x0 + 0.24], [yy, yy], color=INK, lw=1.3, zorder=4)
            ax.scatter([x0 + 0.19], [mo], s=42, facecolor=SURFACE, edgecolor=INK, lw=1.5, zorder=5)
            vals.append((fv, cv, lo, hi, mo))
            rows.append(dict(group=g, period=per, keyword_filter_pct=fv, model_corrected_pct=cv, ci_lo_pct=lo,
                             ci_hi_pct=hi, model_before_correction_pct=mo, coded_sentences=e.coded_sentences))
        top = max(v[3] for v in vals) * 1.55
        ax.set_ylim(0, top)
        for i, (fv, cv, lo, hi, mo) in enumerate(vals):
            ax.text(i - 0.19, fv + top * 0.012, f"{fv:.2f}%", ha="center", va="bottom", fontsize=9.5, color=INK2)
            ax.text(i + 0.19, hi + top * 0.012, f"{cv:.2f}%", ha="center", va="bottom", fontsize=10,
                    fontweight="bold", color=INK)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Before ChatGPT", "After ChatGPT"], fontsize=10.5)
        ax.set_xlim(-0.55, 1.55)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
        ax.tick_params(axis="y", labelsize=9.5)
        ax.spines["left"].set_visible(False)
        ax.text(0, 1.045, name, transform=ax.transAxes, fontsize=14, fontweight="bold", va="bottom")
        ax.text(1, 1.045, f"{nf} firms", transform=ax.transAxes, fontsize=9.5, color=MUTED, va="bottom", ha="right")
        ratio = vals[1][1] / vals[0][1]
        ax.text(0.03, 0.97, f"{ratio:.1f}×", transform=ax.transAxes, fontsize=30, fontweight="bold", va="top")
        extra = (f"\nafter interval: {vals[1][2]:.2f}% to {vals[1][3]:.2f}%" if vals[1][2] < 0 else "")
        ax.text(0.03, 0.8, f"rise, corrected model\n{vals[1][0] / vals[0][0]:.1f}× by the keyword filter{extra}",
                transform=ax.transAxes, fontsize=9.5, color=INK2, va="top", linespacing=1.35)
    footer(fig, "Before = calls for 2021 Q1 to 2022 Q3; after = 2022 Q4 to 2026 Q2. Keyword filter = core-term sentences "
                "/ all sentences. Corrected = model share adjusted by its errors on the hand-coded sentences in that "
                "group\n(296 before, 592 after; non-tech after rests on 447 with few AI sentences, hence the wide "
                "interval). Labels come from one expert coder (an author); no second coder yet. "
                "Source: sp493/model/results/corrected_estimates.csv.", y=0.018)
    save(fig, "02_corrected_before_after")
    pd.DataFrame(rows).round(4).to_csv(DATA / "02_ai_share_before_after.csv", index=False)


# ======================================================================================= FIG 3: by sector
def fig3_sectors():
    p = C.groupby(["sector", "qi"]).model_pct.mean().unstack()
    f = C.groupby(["sector", "qi"]).filter_pct.mean().unstack()
    nf = C.groupby("sector").ticker.nunique()
    pre = C[C.post_chatgpt == 0].groupby("sector").model_pct.mean()
    last4 = p.iloc[:, -4:].mean(axis=1)
    order = last4.sort_values(ascending=False).index.tolist()
    fig = new_fig(13.333, 8.4)
    yb = header(fig, "Fig 3 · AI talk by sector",
                "Tech talks about AI three times as much as any other sector.\n"
                "Financials and Communication Services come next; Utilities and Materials barely move.",
                "Share of a call's sentences that our model says are about AI, averaged over the sector's calls each "
                "quarter. Dashed gray: the keyword filter.", top=0.965)
    gs = fig.add_gridspec(3, 4, left=0.05, right=0.985, bottom=0.105, top=yb - 0.06, wspace=0.16, hspace=0.55)
    for k, sec in enumerate(order):
        ax = fig.add_subplot(gs[k // 4, k % 4])
        col = C_TECH if sec == TECH else C_NON
        top, ticks = (18, [0, 5, 10, 15]) if sec == TECH else (7, [0, 2, 4, 6])
        ax.axvline(LX, color=LAUNCH, lw=1.1, zorder=1)
        hgrid(ax)
        y = p.loc[sec]
        ax.plot(f.loc[sec].index, f.loc[sec].values, color=C_FILTER, lw=1.2, ls=(0, (2, 2)), zorder=2)
        ax.fill_between(y.index, 0, y.values, color=col, alpha=0.16, lw=0, zorder=2)
        ax.plot(y.index, y.values, color=col, lw=2.2, zorder=3)
        ax.scatter([y.index[-1]], [y.values[-1]], s=30, color=col, zorder=4, edgecolor=SURFACE, lw=1.2)
        ax.set_ylim(0, top)
        ax.set_xlim(-0.5, len(Q) - 0.5)
        ax.set_yticks(ticks)
        show_y = k % 4 == 0 or sec == TECH or k == 1
        ax.set_yticklabels([f"{t}%" for t in ticks] if show_y else [], fontsize=9)
        bottom_row = k + 4 >= len(order) + 1
        ax.set_xticks([0, QI["2023Q1"], QI["2025Q1"]] if bottom_row else [])
        ax.set_xticklabels(["2021", "2023", "2025"] if bottom_row else [], fontsize=9)
        ax.spines["left"].set_visible(False)
        ax.text(0, 1.1, sec, transform=ax.transAxes, fontsize=11.5, fontweight="bold", va="bottom")
        ax.text(1, 1.1, f"{nf[sec]} firms", transform=ax.transAxes, fontsize=9, color=MUTED, va="bottom", ha="right")
        ax.text(0.02, 0.97, f"{last4[sec]:.1f}%", transform=ax.transAxes, fontsize=21, fontweight="bold", va="top",
                zorder=6, bbox=dict(boxstyle="square,pad=0.1", fc=SURFACE, ec="none", alpha=0.9))
        ax.text(0.02, 0.715, f"was {pre[sec]:.2f}% before ChatGPT", transform=ax.transAxes, fontsize=9, color=INK2,
                va="top", zorder=6, bbox=dict(boxstyle="square,pad=0.15", fc=SURFACE, ec="none", alpha=0.9))
        if sec == TECH:
            ax.text(0.98, 0.04, "own scale, to 18%", transform=ax.transAxes, fontsize=8.5, color=MUTED, ha="right")
    ax = fig.add_subplot(gs[2, 3])
    ax.set_axis_off()
    ax.text(0.04, 1.1, "How to read", fontsize=11.5, fontweight="bold", va="bottom", transform=ax.transAxes)
    ax.text(0.04, 0.97,
            "Big number: the sector's average over the last\nfour quarters (2025 Q3 to 2026 Q2).\n"
            "Solid line: our model.\nDashed gray: the keyword filter.\nRed line: ChatGPT.\n"
            "Every panel but tech runs from 0 to 7%;\ntech runs to 18%.",
            fontsize=9.5, color=INK2, va="top", transform=ax.transAxes, linespacing=1.45)
    footer(fig, "Panels sorted by the last-four-quarter average. One call per firm per quarter. Small sectors "
                "(Communication Services 17 firms, Energy 21, Materials 24) move in big steps. The model's level runs "
                "about twice the filter's (Fig 1).\n"
                f"Source: sp493/model/results/call_scores.csv ({N_CALLS:,} calls); GICS sectors from sp493/universe.csv.",
           y=0.014)
    save(fig, "03_ai_talk_by_sector")
    out = p.copy()
    out.columns = Q
    out.insert(0, "firms", nf)
    out.round(3).to_csv(DATA / "03_model_ai_share_by_sector_pct.csv")


# ======================================================================================= FIG 4: tone
def fig4_tone():
    t = C.groupby(["tech", "qi"])[["pos_n", "ai_sentences"]].sum()
    t["pos_pct"] = 100 * t.pos_n / t.ai_sentences
    neg = C.groupby("post_chatgpt")[["neg_n", "ai_sentences"]].sum()
    neg_pct = 100 * neg.neg_n / neg.ai_sentences
    tone = EV["tone"]
    fig = new_fig(13.333, 7.5)
    yb = header(fig, "Fig 4 · Tone of AI talk  ·  exploratory",
                "AI talk did not get more upbeat after ChatGPT.\nIf anything, a smaller share of it sounds positive",
                f"Read as rough: the tone model agrees with the hand coder on positive vs. not only "
                f"{tone['positive_or_not']['accuracy'] * 100:.0f}% of the time (κ = {tone['kappa']:.2f}, "
                f"{tone['n']} coded AI sentences).")
    gs = fig.add_gridspec(1, 2, left=0.06, right=0.985, bottom=0.21, top=yb - 0.11, wspace=0.24,
                          width_ratios=[1.35, 1])
    # left: model, by quarter
    ax = fig.add_subplot(gs[0, 0])
    hgrid(ax)
    quarter_axis(ax)
    ax.axhline(50, color=BASE, lw=0.9, zorder=1)
    out = {}
    for tt, name, col in [(1, "Tech", C_TECH), (0, "Everyone else", C_NON)]:
        d = t.loc[tt]
        ax.plot(d.index, d.pos_pct, color=col, lw=2.4, zorder=3)
        ax.scatter([d.index[-1]], [d.pos_pct.iloc[-1]], s=30, color=col, zorder=4, edgecolor=SURFACE, lw=1.2)
        ax.text(0.2, 61 if tt == 0 else 45.5, name, fontsize=11, fontweight="bold", color=INK, va="center")
        out[name] = d.pos_pct
    ax.set_ylim(0, 80)
    pct_ticks(ax, [0, 20, 40, 60, 80])
    ax.text(0, 1.045, "Share of AI sentences that sound positive (model only)", transform=ax.transAxes, fontsize=13,
            fontweight="bold", va="bottom")
    # right: corrected, before vs after
    ax = fig.add_subplot(gs[0, 1])
    rows = []
    ys = {"all": 2, "tech": 1, "non-tech": 0}
    for g, name, nf, col in GROUPS:
        y = ys[g]
        b, a = est("positive_ai_share_of_core", g, "before ChatGPT"), est("positive_ai_share_of_core", g, "after ChatGPT")
        for e, yy, filled in [(b, y + 0.13, False), (a, y - 0.13, True)]:
            ax.plot([e.ci_lo * 100, e.ci_hi * 100], [yy, yy], color=col, lw=1.6, zorder=2, solid_capstyle="butt")
            ax.scatter([e.corrected * 100], [yy], s=80, zorder=3, lw=2, edgecolor=col,
                       facecolor=col if filled else SURFACE)
            ax.text(e.ci_hi * 100 + 1.5, yy, f"{e.corrected * 100:.0f}%  (n={e.coded_sentences})", va="center",
                    fontsize=9.5, color=INK if filled else INK2, fontweight="bold" if filled else "normal")
            rows.append(dict(group=g, period=e.period, corrected_pct=e.corrected * 100, ci_lo_pct=e.ci_lo * 100,
                             ci_hi_pct=e.ci_hi * 100, model_only_pct=e.model_only * 100,
                             coded_sentences=e.coded_sentences))
    ax.set_yticks([2, 1, 0])
    ax.set_yticklabels(["All firms", "Tech", "Everyone else"], fontsize=11.5)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0", "25%", "50%", "75%", "100%"], fontsize=9.5)
    ax.axvline(50, color=BASE, lw=0.9, zorder=0)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.text(0, 1.045, "Corrected with the hand-coded sentences", transform=ax.transAxes, fontsize=13,
            fontweight="bold", va="bottom")
    ax.scatter([0.02], [-0.155], s=60, facecolor=SURFACE, edgecolor=INK, lw=1.8, transform=ax.transAxes,
               clip_on=False)
    ax.text(0.05, -0.155, "before ChatGPT", transform=ax.transAxes, fontsize=9.5, va="center", color=INK2)
    ax.scatter([0.33], [-0.155], s=60, facecolor=INK, edgecolor=INK, lw=1.8, transform=ax.transAxes, clip_on=False)
    ax.text(0.36, -0.155, "after  ·  line = 95% interval  ·  n = coded sentences", transform=ax.transAxes,
            fontsize=9.5, va="center", color=INK2)
    footer(fig, "Left: the model's average probability of 'positive' across the sentences it scores as AI, pooled by quarter. Right: of the "
                "sentences the keyword filter's core terms flag,\nthe share that are about AI and positive, corrected "
                "with the hand-coded tone labels. Few coded sentences sit before ChatGPT (22 for tech), so those "
                f"intervals are wide.\nNegative AI talk is rare: {neg_pct[0]:.0f}% of AI sentences before ChatGPT, "
                f"{neg_pct[1]:.0f}% after (model). One expert coder, no second coder yet. "
                "Sources: sp493/model/results/.", y=0.018)
    save(fig, "04_tone_of_ai_talk")
    pd.DataFrame(out).set_axis(Q, axis=0).round(2).to_csv(DATA / "04_positive_share_by_quarter_pct.csv")
    pd.DataFrame(rows).round(3).to_csv(DATA / "04_positive_share_corrected.csv", index=False)


if __name__ == "__main__":
    fig1_talk()
    fig2_corrected()
    fig3_sectors()
    fig4_tone()
    PDF.close()
    print("wrote SP493_model_figures_Dec11.pdf")
