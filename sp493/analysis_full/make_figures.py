"""Meeting figures for the S&P 493 study (Jason meeting, Nov 13 2026), in the style of figures_calls_extended/.

Reads   sp493/analysis_full/call_measures.csv     one row per call (run_measure.py)
        sp493/analysis_full/sentences.csv.gz      one row per sentence, local only (run_measure.py)
        sp493/universe.csv                        GICS sector per firm
        sp493/analysis_full/brief_numbers.json    Mag 7 by quarter (brief_numbers.py)
Writes  sp493/figures/fig01_...png ... fig09_...png
        sp493/figures/figure_numbers.json         every number the figures and talking points quote

"Core" = a sentence with a clear AI term (the filter's core terms); "weak only" = flagged only by words like
"model" or "agent". A "real AI discussion" = a call with at least 3 core AI sentences. Before/after ChatGPT
splits at the call date (post_chatgpt in call_measures.csv). All results are descriptive.

Usage (from the repo root):  .venv/bin/python sp493/analysis_full/make_figures.py
"""
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "mplcache"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import patheffects  # noqa: E402
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, ListedColormap  # noqa: E402
from matplotlib.gridspec import GridSpec  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "sp493" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

QUARTERS = [f"{y}Q{q}" for y in range(2021, 2027) for q in range(1, 5)][:22]       # 2021Q1 .. 2026Q2
QI = {q: i for i, q in enumerate(QUARTERS)}
CHATGPT_X = QI["2022Q4"] - 0.5          # calendar-Q4-2022 calls (held Jan-Feb 2023) are the first after launch
RECENT = QUARTERS[-4:]                  # 2025Q3 .. 2026Q2

# Palette: validated categorical slots (dataviz reference palette), sequential blue ramp, text inks.
INK, INK2, MUTED, RULE, SHADE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#f6f5f1"
EVENT = "#3d3c39"
C_MAG7, C_TECH, C_NON = "#2a78d6", "#eb6834", "#1baf7a"
SLOTS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
BLUES = LinearSegmentedColormap.from_list("blues", ["#f4f8fe"] + RAMP)

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.linewidth": 0.8,
    "axes.labelcolor": INK2, "axes.labelsize": 11, "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelsize": 10, "ytick.labelsize": 10, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": RULE, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200, "savefig.facecolor": "white",
})
NUM = {}


# --------------------------------------------------------------------------- helpers

def header(fig, title, subtitle, note=None, top=0.975):
    fig.text(0.035, top, title, ha="left", va="top", fontsize=20, fontweight="bold", color=INK)
    fig.text(0.035, top - 0.052 * (10 / fig.get_figheight()) ** 0.6, subtitle, ha="left", va="top", fontsize=12,
             color=INK2, linespacing=1.4)
    if note:
        fig.text(0.035, 0.012, note, ha="left", va="bottom", fontsize=9, color=MUTED, linespacing=1.35)


def quarter_axis(ax, labels=True):
    ax.set_xlim(-0.6, len(QUARTERS) - 0.4)
    ax.set_xticks(range(0, len(QUARTERS), 4))
    ax.set_xticks(range(len(QUARTERS)), minor=True)
    ax.set_xticklabels([q[:4] for q in QUARTERS[::4]] if labels else [])
    ax.tick_params(axis="x", which="minor", length=3, color=MUTED)


def chatgpt(ax, label=True, y=0.97, shade=True):
    if shade:
        ax.axvspan(CHATGPT_X, len(QUARTERS) - 0.4, color=SHADE, zorder=0, lw=0)
    ax.axvline(CHATGPT_X, color=EVENT, lw=1.3, ls=(0, (4, 3)), zorder=1)
    if label:
        ax.text(CHATGPT_X - 0.2, y, "ChatGPT launches\nNov 30, 2022", transform=ax.get_xaxis_transform(),
                ha="right", va="top", fontsize=9.5, color=EVENT, fontweight="bold", linespacing=1.25)


def end_labels(ax, items, x, gap=0.055, fontsize=11):
    """items: (y_data, text, color). Writes labels right of x, pushed apart so they never overlap."""
    lo, hi = ax.get_ylim()
    pos = sorted([((y - lo) / (hi - lo), t, c) for y, t, c in items])
    ys = [p[0] for p in pos]
    for k in range(1, len(ys)):
        ys[k] = max(ys[k], ys[k - 1] + gap)
    over = ys[-1] - 0.98 if ys and ys[-1] > 0.98 else 0
    ys = [y - over for y in ys]
    tr = ax.get_yaxis_transform()
    for (yf, t, c), y in zip(pos, ys):
        ax.text(x + 0.45, lo + y * (hi - lo), t, transform=ax.transData, ha="left", va="center", fontsize=fontsize,
                fontweight="bold", color=INK, clip_on=False)
        ax.plot([x + 0.1], [lo + y * (hi - lo)], marker="s", ms=7, color=c, clip_on=False, transform=ax.transData)
    return tr


def pct(x, d=1):
    return f"{x:.{d}f}%"


def save(fig, name):
    fig.savefig(OUT / name)
    plt.close(fig)
    print("wrote", OUT / name)


# --------------------------------------------------------------------------- data

def load():
    cm = pd.read_csv(HERE / "call_measures.csv")
    uni = pd.read_csv(ROOT / "sp493" / "universe.csv")[["ticker", "security", "gics_sector"]]
    cm = cm.merge(uni, on="ticker", how="left")
    cm["q"] = cm.calendar_year.astype(str) + "Q" + cm.calendar_quarter.astype(str)
    cm = cm[cm.q.isin(QUARTERS)].copy()
    cm["core_pct"] = cm.ai_core_share * 100
    cm["ai_pct"] = cm.ai_share * 100
    cm["tech"] = cm.gics_sector.eq("Information Technology")
    cm["real"] = cm.ai_core >= 3
    cm["any"] = cm.ai_core >= 1
    s = pd.read_csv(HERE / "sentences.csv.gz",
                    usecols=["ticker", "calendar_year", "calendar_quarter", "section", "kind", "uncertain", "terms"],
                    dtype={"terms": str, "section": str, "kind": str})
    s["q"] = s.calendar_year.astype(str) + "Q" + s.calendar_quarter.astype(str)
    s = s[s.q.isin(QUARTERS)]
    s["tech"] = s.ticker.map(uni.set_index("ticker").gics_sector).eq("Information Technology")
    bq = json.loads((HERE / "brief_numbers.json").read_text())["by_quarter"]
    mag7 = pd.DataFrame([r for r in bq if r["group"] == "Mag 7"]).set_index("quarter")
    return cm, s, uni, mag7


def by_q(df, col, how="mean"):
    return df.groupby("q")[col].agg(how).reindex(QUARTERS)


# --------------------------------------------------------------------------- figures

def fig01_wall(cm):
    piv = cm.pivot_table(index="ticker", columns="q", values="core_pct", aggfunc="mean").reindex(columns=QUARTERS)
    sector = cm.groupby("ticker").gics_sector.first()
    post = cm[cm.post_chatgpt == 1].groupby("ticker").core_pct.mean()
    order = cm[cm.post_chatgpt == 1].groupby("gics_sector").core_pct.mean().sort_values(ascending=False).index
    first = piv.apply(lambda r: next((i for i, v in enumerate(r.values) if v >= 1.0), 99), axis=1)
    bounds = [-1, 1e-9, 0.5, 1, 2, 4, 8, 16, 1000]
    colors = ["#ecebe6"] + RAMP
    labels = ["none", "under 0.5%", "0.5–1%", "1–2%", "2–4%", "4–8%", "8–16%", "16%+"]
    cmap = ListedColormap(colors)
    cmap.set_bad("white")
    norm = BoundaryNorm(bounds, cmap.N)
    groups = []
    for sec in order:
        tick = sector[sector == sec].index
        keyed = sorted(tick, key=lambda t: (first[t], -post.get(t, 0)))
        groups.append((sec, piv.loc[keyed]))
    fig = plt.figure(figsize=(13, 18))
    gs = GridSpec(len(groups), 1, height_ratios=[len(m) for _, m in groups], hspace=0.07,
                  left=0.215, right=0.835, top=0.875, bottom=0.06, figure=fig)
    sec_stats = {}
    for k, (sec, m) in enumerate(groups):
        ax = fig.add_subplot(gs[k])
        ax.imshow(m.values, aspect="auto", cmap=cmap, norm=norm, interpolation="nearest",
                  extent=(-0.5, len(QUARTERS) - 0.5, len(m) - 0.5, -0.5))
        ax.grid(False)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_yticks([])
        ax.axvline(CHATGPT_X, color=INK, lw=1.6, path_effects=[patheffects.withStroke(linewidth=3.2, foreground="white")])
        if k == 0:
            ax.xaxis.tick_top()
            ax.set_xticks(range(0, len(QUARTERS), 4))
            ax.set_xticklabels([q[:4] for q in QUARTERS[::4]], fontsize=11, color=INK2)
            ax.tick_params(axis="x", length=0, pad=4)
            ax.text(CHATGPT_X, -0.9, "ChatGPT launches", transform=ax.get_xaxis_transform(), ha="center", va="bottom",
                    fontsize=10.5, fontweight="bold", color=INK)
        elif k == len(groups) - 1:
            ax.set_xticks(range(0, len(QUARTERS), 4))
            ax.set_xticklabels([q[:4] for q in QUARTERS[::4]], fontsize=11, color=INK2)
            ax.tick_params(axis="x", length=0)
        else:
            ax.set_xticks([])
        sub = cm[cm.gics_sector == sec]
        pre_v = sub[sub.post_chatgpt == 0].core_pct.mean()
        now_v = sub[sub.q.isin(RECENT)].core_pct.mean()
        sec_stats[sec] = {"firms": len(m), "pre": round(pre_v, 3), "recent": round(now_v, 3)}
        name = sec.replace("Communication Services", "Communication\nServices").replace(
            "Consumer Discretionary", "Consumer\nDiscretionary").replace("Information Technology", "Information\nTechnology")
        ax.text(-0.012, 0.5, name, transform=ax.transAxes, ha="right", va="center", fontsize=11.5, fontweight="bold",
                color=INK, linespacing=1.15)
        ax.text(1.012, 0.5, f"{len(m)} firms\n{pre_v:.2f}% → {now_v:.1f}%", transform=ax.transAxes, ha="left",
                va="center", fontsize=10, color=INK2, linespacing=1.3)
    header(fig, "The AI wave, firm by firm: 487 companies, 22 quarters",
           "Each row is one S&P 493 company (Mag 7 excluded); each cell is the share of that quarter's earnings-call\n"
           "sentences that use a clear AI term. Rows are grouped by sector and sorted by when the firm first reached 1%.",
           "Right: sector average before ChatGPT → last four quarters (2025 Q3–2026 Q2). White = no call that quarter. "
           "Core AI terms only (\"model\" alone does not count).\nSource: 10,509 transcripts; sp493/analysis_full/make_figures.py.",
           top=0.985)
    handles = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(colors, labels)]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.215, 0.925), ncol=8, frameon=False, fontsize=10,
               handlelength=1.3, handleheight=1.1, columnspacing=1.2)
    pre_zero = cm[cm.post_chatgpt == 0].groupby("ticker").ai_core.sum().eq(0)
    rec_any = cm[cm.q.isin(RECENT)].groupby("ticker").ai_core.sum().gt(0)
    NUM["fig01"] = {"sectors": sec_stats, "firms": int(piv.shape[0]),
                    "firms_reaching_1pct_ever": int((first < 99).sum()),
                    "firms_reaching_1pct_before_chatgpt": int((first < QI["2022Q4"]).sum()),
                    "firms_silent_before_chatgpt": int(pre_zero.sum()),
                    "of_those_mention_core_ai_in_last_4q": int((pre_zero & rec_any.reindex(pre_zero.index, fill_value=False)).sum())}
    save(fig, "fig01_ai_wave_firm_by_firm.png")


def fig02_real_discussion(cm):
    fig, ax = plt.subplots(figsize=(13, 7.2))
    fig.subplots_adjust(left=0.07, right=0.8, top=0.8, bottom=0.12)
    chatgpt(ax)
    out, items = {}, []
    for tech, name, c in [(True, "S&P 493 tech", C_TECH), (False, "S&P 493 non-tech", C_NON)]:
        d = cm[cm.tech == tech]
        real, anym = by_q(d, "real") * 100, by_q(d, "any") * 100
        ax.plot(range(len(QUARTERS)), anym, color=c, lw=1.6, ls=(0, (2, 2)), alpha=0.9, zorder=2)
        ax.plot(range(len(QUARTERS)), real, color=c, lw=3, marker="o", ms=6, zorder=3,
                path_effects=[patheffects.withStroke(linewidth=5, foreground="white")])
        pre_r = d[d.post_chatgpt == 0].real.mean() * 100
        now_r = d[d.q.isin(QUARTERS[-2:])].real.mean() * 100
        pre_a = d[d.post_chatgpt == 0]["any"].mean() * 100
        now_a = d[d.q.isin(QUARTERS[-2:])]["any"].mean() * 100
        out[name] = {"real_pre": round(pre_r, 1), "real_2026": round(now_r, 1), "any_pre": round(pre_a, 1),
                     "any_2026": round(now_a, 1)}
        items += [(real.iloc[-1], f"{name.replace('S&P 493 ', '').capitalize()}: real AI discussion", c),
                  (anym.iloc[-1], f"{name.replace('S&P 493 ', '').capitalize()}: any AI mention", c)]
    ax.set_ylim(0, 105)
    ax.set_yticks(range(0, 101, 20))
    ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)])
    ax.set_ylabel("Share of earnings calls")
    quarter_axis(ax)
    end_labels(ax, items, len(QUARTERS) - 0.1, gap=0.06, fontsize=10.5)
    nt = out["S&P 493 non-tech"]
    ax.annotate(f"Before ChatGPT:\n{nt['real_pre']:.0f}% of non-tech calls\n(about 1 in 20)", xy=(3, nt["real_pre"]),
                xytext=(1.2, 38), fontsize=11.5, color=INK, ha="left",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    ax.annotate(f"2026: {nt['real_2026']:.0f}%\n(about 1 in 2)", xy=(QI["2026Q1"], by_q(cm[~cm.tech], 'real').iloc[-2] * 100),
                xytext=(14.6, 70), fontsize=11.5, color=INK, ha="left",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    header(fig, "Half of non-tech earnings calls now include a real AI discussion, up from 1 in 20",
           "Solid: share of calls with at least 3 sentences that use a clear AI term. Dashed: at least one such sentence.\n"
           "S&P 493 companies (Mag 7 excluded), split into GICS Information Technology (72 firms) and everyone else (415).")
    fig.text(0.035, 0.012, "\"Clear AI term\" = the filter's core terms (artificial intelligence, AI, machine learning, "
             "generative AI, LLM, ...); \"model\" or \"agent\" alone do not count.", fontsize=9, color=MUTED)
    NUM["fig02"] = out
    save(fig, "fig02_real_ai_discussion.png")


def fig03_sector_heatmap(cm):
    t = cm.groupby(["gics_sector", "q"]).real.mean().mul(100).unstack().reindex(columns=QUARTERS)
    recent = cm[cm.q.isin(RECENT)].groupby("gics_sector").real.mean().mul(100)
    t = t.loc[recent.sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(15, 7.4))
    fig.subplots_adjust(left=0.165, right=0.985, top=0.77, bottom=0.11)
    ax.imshow(t.values, aspect="auto", cmap=BLUES, vmin=0, vmax=100, interpolation="nearest")
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            if np.isnan(v):
                continue
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=9.5,
                    color="white" if v >= 50 else INK, fontweight="bold" if v >= 50 else "normal")
    ax.set_yticks(range(t.shape[0]))
    ax.set_yticklabels(t.index, fontsize=11, color=INK)
    ax.set_xticks(range(len(QUARTERS)))
    ax.set_xticklabels([f"{q[2:4]} Q{q[-1]}" for q in QUARTERS], fontsize=9, rotation=0)
    ax.tick_params(length=0)
    ax.axvline(CHATGPT_X, color=INK, lw=2, path_effects=[patheffects.withStroke(linewidth=4.5, foreground="white")])
    ax.text(CHATGPT_X, -0.75, "ChatGPT launches", ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=INK)
    header(fig, "AI talk reached every sector: tech first, then everyone else",
           "Each cell = % of that sector's earnings calls in the quarter with a real AI discussion (3+ sentences using a clear "
           "AI term).\nRows sorted by the last four quarters. Mag 7 excluded (Alphabet and Meta are Communication Services; "
           "Amazon and Tesla are Consumer Discretionary).", top=0.97)
    pre = cm[cm.post_chatgpt == 0].groupby("gics_sector").real.mean().mul(100)
    NUM["fig03"] = {s: {"pre": round(pre[s], 1), "recent": round(recent[s], 1)} for s in t.index}
    save(fig, "fig03_sector_heatmap.png")


def fig04_lag(cm, mag7):
    series = {"Mag 7": mag7.ai_core_share.reindex(QUARTERS),
              "S&P 493 tech": by_q(cm[cm.tech], "core_pct"),
              "S&P 493 non-tech": by_q(cm[~cm.tech], "core_pct")}
    colors = {"Mag 7": C_MAG7, "S&P 493 tech": C_TECH, "S&P 493 non-tech": C_NON}
    pre_q = [q for q in QUARTERS if QI[q] < QI["2022Q4"]]
    fig, ax = plt.subplots(figsize=(13, 7.2))
    fig.subplots_adjust(left=0.115, right=0.8, top=0.8, bottom=0.12)
    chatgpt(ax, y=0.99)
    ax.axhline(50, color=MUTED, lw=1, ls=(0, (1, 2)))
    ax.text(0, 52, "halfway", fontsize=9.5, color=INK2)
    out, items, crosses = {}, [], {}
    for name, s in series.items():
        pre, now = s.reindex(pre_q).mean(), s.reindex(RECENT).mean()
        prog = (s - pre) / (now - pre) * 100
        x = np.arange(len(QUARTERS))
        ax.plot(x, prog, color=colors[name], lw=3, marker="o", ms=5, zorder=3,
                path_effects=[patheffects.withStroke(linewidth=5, foreground="white")])
        post = [i for i in range(QI["2022Q4"], len(QUARTERS)) if prog.iloc[i] >= 50]
        cross = post[0] if post else None
        crosses[name] = cross
        if cross is not None:
            ax.plot([cross], [prog.iloc[cross]], "o", ms=13, mfc="white", mec=colors[name], mew=2.6, zorder=4)
        out[name] = {"pre_core_pct": round(pre, 3), "recent_core_pct": round(now, 3),
                     "halfway_quarter": QUARTERS[cross] if cross is not None else None}
        items.append((prog.iloc[-1], f"{name}", colors[name]))
    ax.set_ylim(-15, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%\nbefore\nChatGPT", "25%", "50%", "75%", "100%\n= today"])
    ax.set_ylabel("% of the way to its 2025–26 level", labelpad=8)
    quarter_axis(ax)
    end_labels(ax, items, len(QUARTERS) - 0.1, gap=0.06)
    a, b = crosses["Mag 7"], crosses["S&P 493 non-tech"]
    if a is not None and b is not None:
        yb = -8
        ax.annotate("", xy=(b, yb), xytext=(a, yb), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4))
        ax.text((a + b) / 2, yb + 2.5, f"{b - a} quarters (about {(b - a) / 4:.0f} years)", ha="center", va="bottom",
                fontsize=11.5, fontweight="bold", color=INK)
        for q in (a, b):
            ax.plot([q, q], [yb + 1, 50], color=MUTED, lw=0.8, ls=(0, (1, 2)), zorder=1)
    header(fig, "Big Tech moved first; ordinary companies reached the same point about two years later",
           "Each line is rescaled to its own range: 0% = its average before ChatGPT, 100% = its average over the last four "
           "quarters\n(2025 Q3–2026 Q2). Circles mark the first quarter each group passed halfway. Share of sentences "
           "using a clear AI term.")
    fig.text(0.035, 0.012, "Non-tech AI talk is still rising, so its 100% mark is a moving target; the lag is about "
             "timing, not size. Mag 7 data start in 2021 Q4.", fontsize=9, color=MUTED)
    NUM["fig04"] = out
    save(fig, "fig04_diffusion_lag.png")


TOPICS = [
    ("Generative AI & LLMs", r"generative|GenAI/OpenAI/xAI|LLM|language model|OpenAI/ChatGPT|chatbot"),
    ("AI agents", r"agentic|(?:^|;)agent(?:;|$)"),
    ("Machine learning", r"machine learning|neural network|computer vision|ML model phrase|recommendation system|deep learning"),
    ("Compute & inference", r"inference|training/inference compute|tokens|AI accelerator"),
]


def fig05_vocabulary(s):
    core = s[(s.kind == "ai") & (s.uncertain == 0)].copy()
    terms = core.terms.fillna("")
    for name, rx in TOPICS:
        core[name] = terms.str.contains(rx, regex=True)
    fig, axes = plt.subplots(1, 2, figsize=(15, 7.2), sharey=True)
    fig.subplots_adjust(left=0.06, right=0.86, top=0.79, bottom=0.12, wspace=0.42)
    out = {}
    for ax, tech, title in [(axes[0], True, "S&P 493 tech (72 firms)"), (axes[1], False, "Everyone else (415 firms)")]:
        sub = core[core.tech == tech]
        g = sub.groupby("q")[[n for n, _ in TOPICS]].mean().mul(100).reindex(QUARTERS)
        chatgpt(ax, label=(ax is axes[0]))
        items = []
        for (name, _), c in zip(TOPICS, SLOTS):
            ax.plot(range(len(QUARTERS)), g[name], color=c, lw=2.8, marker="o", ms=4.5, zorder=3,
                    path_effects=[patheffects.withStroke(linewidth=4.5, foreground="white")])
            items.append((g[name].iloc[-1], name, c))
        ax.set_ylim(0, 32)
        ax.set_yticks(range(0, 31, 10))
        ax.set_yticklabels([f"{v}%" for v in range(0, 31, 10)])
        quarter_axis(ax)
        ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=10)
        end_labels(ax, items, len(QUARTERS) - 0.1, gap=0.065, fontsize=10.5)
        out["tech" if tech else "non-tech"] = {
            n: {"peak_quarter": g[n].idxmax(), "peak": round(g[n].max(), 1),
                "2023": round(sub[sub.q.str.startswith("2023")][n].mean() * 100, 1),
                "last_4q": round(sub[sub.q.isin(RECENT)][n].mean() * 100, 1)} for n, _ in TOPICS}
        out["tech" if tech else "non-tech"]["core_ai_sentences"] = int(len(sub))
    axes[0].set_ylabel("% of that quarter's AI sentences that mention the topic")
    header(fig, "What companies mean by \"AI\" keeps changing: generative AI in 2023, agents in 2025",
           "Among sentences with a clear AI term, the share that also name each topic. The rest use \"AI\" or "
           "\"artificial intelligence\" without naming a technology.")
    fig.text(0.035, 0.012, "Topics come from the filter's matched terms; a sentence can mention more than one. "
             "Pre-ChatGPT non-tech quarters have only 130–260 AI sentences each, so they are noisy.", fontsize=9,
             color=MUTED)
    generic = core.terms.fillna("").isin(["AI", "artificial intelligence", "AI;artificial intelligence"])
    out["generic_only_share"] = {
        "non-tech_2023": round(generic[(~core.tech) & core.q.str.startswith("2023")].mean() * 100, 1),
        "non-tech_last_4q": round(generic[(~core.tech) & core.q.isin(RECENT)].mean() * 100, 1),
        "tech_last_4q": round(generic[core.tech & core.q.isin(RECENT)].mean() * 100, 1)}
    NUM["fig05"] = out
    save(fig, "fig05_ai_vocabulary_waves.png")


def fig06_script_vs_qa(s, cm):
    ok_calls = cm[(cm.prepared_remarks_only == 0) & (cm.units_prepared > 0) & (cm.units_qa > 0)]
    keys = set(zip(ok_calls.ticker, ok_calls.q))
    s2 = s[[k in keys for k in zip(s.ticker, s.q)]].copy()
    s2["core"] = (s2.kind == "ai") & (s2.uncertain == 0)
    fig, axes = plt.subplots(1, 2, figsize=(15, 7.2))
    fig.subplots_adjust(left=0.06, right=0.86, top=0.79, bottom=0.12, wspace=0.42)
    out = {}
    for ax, tech, title in [(axes[0], True, "S&P 493 tech"), (axes[1], False, "Everyone else")]:
        sub = s2[s2.tech == tech]
        g = sub.groupby(["q", "section"]).core.mean().mul(100).unstack().reindex(QUARTERS)
        chatgpt(ax, label=(ax is axes[0]))
        items = []
        for sec, name, c in [("prepared", "Prepared remarks\n(the script)", SLOTS[0]), ("qa", "Q&A\n(questions + answers)", SLOTS[1])]:
            ax.plot(range(len(QUARTERS)), g[sec], color=c, lw=3, marker="o", ms=5, zorder=3,
                    path_effects=[patheffects.withStroke(linewidth=5, foreground="white")])
            items.append((g[sec].iloc[-1], name, c))
        top = np.nanmax(g.values) * 1.15
        ax.set_ylim(0, top)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
        quarter_axis(ax)
        ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=10)
        end_labels(ax, items, len(QUARTERS) - 0.1, gap=0.1, fontsize=10.5)
        pre = sub[sub.q.map(QI) < QI["2022Q4"]].groupby("section").core.mean() * 100
        rec = sub[sub.q.isin(RECENT)].groupby("section").core.mean() * 100
        out["tech" if tech else "non-tech"] = {"prepared_pre": round(pre["prepared"], 2), "qa_pre": round(pre["qa"], 2),
                                               "prepared_recent": round(rec["prepared"], 2), "qa_recent": round(rec["qa"], 2),
                                               "ratio_recent": round(rec["prepared"] / rec["qa"], 2)}
    axes[0].set_ylabel("Share of sentences using a clear AI term")
    nt = out["non-tech"]
    header(fig, "AI lives in the script: executives' prepared remarks carry more AI talk than the Q&A",
           f"Share of sentences with a clear AI term, prepared remarks vs Q&A. Outside tech, the last four quarters: "
           f"{nt['prepared_recent']:.2f}% of scripted sentences vs {nt['qa_recent']:.2f}% in Q&A.\n"
           "The Q&A includes executives' answers as well as analysts' questions.")
    fig.text(0.035, 0.012, f"Calls with both sections parsed ({len(ok_calls):,} of {len(cm):,}). "
             "Prepared remarks are written in advance, so they show what management chooses to say.", fontsize=9,
             color=MUTED)
    NUM["fig06"] = out
    save(fig, "fig06_script_vs_qa.png")


def fig07_firm_scatter(cm, uni):
    pre = cm[cm.post_chatgpt == 0].groupby("ticker").core_pct.mean()
    post = cm[cm.post_chatgpt == 1].groupby("ticker").core_pct.mean()
    f = pd.DataFrame({"pre": pre, "post": post}).dropna()
    f["tech"] = f.index.map(uni.set_index("ticker").gics_sector).str.fullmatch("Information Technology")
    f["name"] = f.index.map(uni.set_index("ticker").security)
    fig, ax = plt.subplots(figsize=(12, 11))
    fig.subplots_adjust(left=0.1, right=0.95, top=0.84, bottom=0.08)
    lin = 0.02
    ax.set_xscale("symlog", linthresh=lin, linscale=0.35)
    ax.set_yscale("symlog", linthresh=lin, linscale=0.35)
    ax.set_box_aspect(1)
    lim = (0, 40)
    ax.plot([0, 40], [0, 40], color=INK2, lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.text(16, 12.5, "no change", rotation=45, fontsize=10.5, color=INK2, ha="center", va="center")
    xs = np.logspace(np.log10(lin), np.log10(4), 50)
    ax.plot(xs, xs * 10, color=MUTED, lw=1, ls=(0, (1, 2)), zorder=1)
    ax.text(0.5, 11, "10× more", rotation=45, fontsize=10.5, color=MUTED, ha="center", va="center")
    rng = np.random.default_rng(0)
    jitter = np.where(f.pre == 0, rng.uniform(0, lin * 0.35, len(f)), 0.0)    # spread the zero-before strip
    for tech, c, lab in [(False, C_NON, "Everyone else"), (True, C_TECH, "S&P 493 tech")]:
        m = (f.tech == tech).values
        ax.scatter(f.pre[m] + jitter[m], f.post[m], s=34, color=c, alpha=0.85, edgecolor="white", linewidth=0.7,
                   zorder=3, label=lab)
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    ticks = [0, 0.1, 0.3, 1, 3, 10, 30]
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(matplotlib.ticker.FixedLocator(ticks))
        axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
        axis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.grid(True, axis="both", color=RULE, lw=0.7)
    ax.set_xlabel("Before ChatGPT: share of call sentences using a clear AI term (firm average)")
    ax.set_ylabel("After ChatGPT")
    ax.legend(loc="lower right", frameon=False, fontsize=11, markerscale=1.5)
    above = (f.post > f.pre)
    zero_pre = f.pre == 0
    picks = list(f[~f.tech].sort_values("post", ascending=False).head(5).index) + \
        list(f[f.tech].sort_values("post", ascending=False).head(3).index)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    placed = []
    for t in picks:                       # try a few offsets per label and keep the first that overlaps nothing
        r = f.loc[t]
        nm = r["name"].replace(", Inc.", "").replace(" Inc.", "").replace(" Corporation", "").replace(" Corp.", "")
        for dx, dy, ha in [(7, 5, "left"), (7, -13, "left"), (-7, 5, "right"), (-7, -13, "right"), (7, 16, "left"),
                           (-7, 16, "right"), (7, -24, "left"), (-7, -24, "right")]:
            a = ax.annotate(nm, xy=(r.pre, r.post), xytext=(dx, dy), textcoords="offset points", fontsize=9.8,
                            color=INK, ha=ha, fontweight="bold",
                            path_effects=[patheffects.withStroke(linewidth=3, foreground="white")], zorder=5)
            bb = a.get_window_extent(renderer).expanded(1.04, 1.15)
            if not any(bb.overlaps(p) for p in placed):
                placed.append(bb)
                break
            a.remove()
    ax.annotate(f"{int(zero_pre.sum())} firms had no clear AI sentence in any call\nbefore ChatGPT; "
                f"{int((zero_pre & (f.post > 0)).sum())} of them have used one since",
                xy=(0.004, 5), xytext=(0.0005, 16), fontsize=10, color=INK2, ha="left", va="bottom",
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
    header(fig, f"{above.mean() * 100:.0f}% of companies talk more about AI since ChatGPT",
           "Each dot is one S&P 493 company: its average share of call sentences using a clear AI term before ChatGPT "
           "(left to right)\nand after (bottom to top). Dots above the dashed line went up. Axes are logarithmic, with "
           "zero at the corner.")
    NUM["fig07"] = {"firms": int(len(f)), "share_up": round(above.mean() * 100, 1),
                    "tech_up": round(above[f.tech].mean() * 100, 1), "nontech_up": round(above[~f.tech].mean() * 100, 1),
                    "zero_before": int(zero_pre.sum()), "zero_before_now_positive": int((zero_pre & (f.post > 0)).sum()),
                    "median_ratio_nonzero": round(float((f.post / f.pre)[f.pre > 0].median()), 1),
                    "labelled": {t: f.loc[t, "name"] for t in picks}}
    save(fig, "fig07_every_firm_before_after.png")


def fig08_top_nontech(cm, uni):
    d = cm[~cm.tech]
    rec = d[d.q.isin(RECENT)].groupby("ticker").core_pct.mean()
    pre = d[d.post_chatgpt == 0].groupby("ticker").core_pct.mean()
    top = rec.sort_values(ascending=False).head(15)
    info = uni.set_index("ticker")
    fig, ax = plt.subplots(figsize=(12.5, 8.6))
    fig.subplots_adjust(left=0.3, right=0.93, top=0.8, bottom=0.1)
    ax.grid(True, axis="x", color=RULE)
    ax.grid(False, axis="y")
    y = np.arange(len(top))[::-1]
    for yy, (t, v) in zip(y, top.items()):
        p = pre.get(t, np.nan)
        ax.plot([p, v], [yy, yy], color=RULE, lw=3.2, solid_capstyle="round", zorder=1)
        ax.plot([p], [yy], "o", ms=9, mfc="white", mec=MUTED, mew=2, zorder=2)
        ax.plot([v], [yy], "o", ms=10, color=C_NON, mec="white", mew=1.2, zorder=3)
        ax.text(v + 0.12, yy, f"{v:.1f}%", va="center", fontsize=10, color=INK, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{info.loc[t, 'security']}  ·  {info.loc[t, 'gics_sector']}" for t in top.index], fontsize=10.5,
                       color=INK)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.set_xlim(0, top.max() * 1.15)
    ax.set_xlabel("Share of call sentences using a clear AI term")
    ax.plot([], [], "o", ms=9, mfc="white", mec=MUTED, mew=2, ls="none", label="Before ChatGPT (2021–22)")
    ax.plot([], [], "o", ms=10, color=C_NON, ls="none", label="Last four quarters (2025 Q3–2026 Q2)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=10.5)
    header(fig, "Outside tech, these companies now talk about AI the most",
           "Top 15 non-tech S&P 493 companies by share of earnings-call sentences using a clear AI term over the last "
           "four quarters.\nDescriptive only: talking about AI is not evidence of AI washing (the coded sample is what "
           "tests that).")
    NUM["fig08"] = {t: {"name": info.loc[t, "security"], "sector": info.loc[t, "gics_sector"],
                        "pre": round(float(pre.get(t, np.nan)), 2), "recent": round(float(v), 2)} for t, v in top.items()}
    save(fig, "fig08_top_nontech_ai_talkers.png")


def fig09_model_problem(cm):
    fig, axes = plt.subplots(1, 2, figsize=(15, 7))
    fig.subplots_adjust(left=0.06, right=0.86, top=0.79, bottom=0.12, wspace=0.42)
    out = {}
    for ax, tech, title in [(axes[0], False, "Everyone else (415 firms)"), (axes[1], True, "S&P 493 tech (72 firms)")]:
        d = cm[cm.tech == tech]
        core = by_q(d, "ai_core")
        weak = by_q(d, "ai_weak_only")
        x = np.arange(len(QUARTERS))
        chatgpt(ax, label=(ax is axes[0]), shade=False)
        ax.stackplot(x, core, weak, colors=[C_NON if not tech else C_TECH, "#d6d5cc"], edgecolor="white", lw=1.5,
                     zorder=2)
        ax.set_ylim(0, (core + weak).max() * 1.18)
        quarter_axis(ax)
        ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=10)
        end_labels(ax, [(core.iloc[-1] / 2, "Clear AI term", C_NON if not tech else C_TECH),
                        (core.iloc[-1] + weak.iloc[-1] / 2, "Only \"model\", \"agent\",\n\"algorithm\" ...", "#d6d5cc")],
                   len(QUARTERS) - 0.1, gap=0.12, fontsize=10.5)
        pre = d[d.post_chatgpt == 0]
        post = d[d.post_chatgpt == 1]
        out["tech" if tech else "non-tech"] = {
            "weak_only_share_pre": round(pre.ai_weak_only.sum() / pre.ai.sum() * 100, 1),
            "weak_only_share_post": round(post.ai_weak_only.sum() / post.ai.sum() * 100, 1)}
    axes[0].set_ylabel("AI-flagged sentences per call (average)")
    nt = out["non-tech"]
    header(fig, "Before ChatGPT, most of the \"AI\" our filter found outside tech was the word \"model\"",
           f"Sentences the keyword filter flags as AI, split by what triggered it. Outside tech, {nt['weak_only_share_pre']:.0f}% "
           f"of flagged sentences before ChatGPT had only a weak word,\nfalling to {nt['weak_only_share_post']:.0f}% after. "
           "The 900-sentence coder sample measures how many weak hits are really about AI.")
    fig.text(0.035, 0.012, "This is why the core-term numbers are the headline: counting weak words inflates the "
             "pre-ChatGPT baseline and understates the rise.", fontsize=9, color=MUTED)
    NUM["fig09"] = out
    save(fig, "fig09_model_problem.png")


def main():
    cm, s, uni, mag7 = load()
    print(f"{len(cm):,} calls, {cm.ticker.nunique()} firms, {len(s):,} sentences")
    fig01_wall(cm)
    fig02_real_discussion(cm)
    fig03_sector_heatmap(cm)
    fig04_lag(cm, mag7)
    fig05_vocabulary(s)
    fig06_script_vs_qa(s, cm)
    fig07_firm_scatter(cm, uni)
    fig08_top_nontech(cm, uni)
    fig09_model_problem(cm)
    (OUT / "figure_numbers.json").write_text(json.dumps(NUM, indent=1, default=str), encoding="utf-8")
    print("wrote", OUT / "figure_numbers.json")


if __name__ == "__main__":
    main()
