"""Paper version of fig09 ("the model problem"): AI-flagged sentences per call, split by filter tier.

Same data and aggregation as sp493/analysis_full/make_figures.py fig09_model_problem (mean per call, by calendar
quarter, of sentences with a core AI term and of sentences flagged by weak terms only), drawn in a plain academic
style with no headline text; the explanation lives in the caption.

Reads   sp493/analysis_full/call_measures.csv, sp493/universe.csv   (counts and metadata only)
Writes  sp493/paper_figures/fig_filter_tiers.png (300 dpi) and .pdf
        sp493/obsidian_meeting/assets/fig_filter_tiers.png          (for the Obsidian note)
Usage:  python sp493/paper_figures/fig_filter_tiers.py
"""
import json
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
VAULT_ASSETS = ROOT / "sp493" / "obsidian_meeting" / "assets"
QUARTERS = [f"{y}Q{q}" for y in range(2021, 2027) for q in range(1, 5)][:22]          # 2021Q1 .. 2026Q2
CHATGPT_X = QUARTERS.index("2022Q4") - 0.5          # calendar 2022 Q4 calls were held after 2022-11-30
CORE, WEAK, INK, RULE = "#1f3a5f", "#c8c8c8", "#222222", "#e4e4e4"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 10.5,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "axes.edgecolor": INK, "axes.linewidth": 0.6, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 3,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
})


def load():
    cm = pd.read_csv(ROOT / "sp493" / "analysis_full" / "call_measures.csv")
    uni = pd.read_csv(ROOT / "sp493" / "universe.csv")[["ticker", "gics_sector"]]
    cm = cm.merge(uni, on="ticker", how="left")
    cm["q"] = cm.calendar_year.astype(str) + "Q" + cm.calendar_quarter.astype(str)
    cm = cm[cm.q.isin(QUARTERS)].copy()
    cm["tech"] = cm.gics_sector.eq("Information Technology")
    return cm


def main():
    cm = load()
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.0), sharex=True)
    fig.subplots_adjust(left=0.08, right=0.99, top=0.88, bottom=0.25, wspace=0.22)
    x = np.arange(len(QUARTERS))
    stats = {}
    for ax, tech, label in [(axes[0], False, "(a) Non-technology firms"), (axes[1], True, "(b) Information technology firms")]:
        d = cm[cm.tech == tech]
        core = d.groupby("q").ai_core.mean().reindex(QUARTERS)
        weak = d.groupby("q").ai_weak_only.mean().reindex(QUARTERS)
        ax.stackplot(x, core, weak, colors=[CORE, WEAK], edgecolor="white", lw=0.4, zorder=2)
        ax.axvline(CHATGPT_X, color=INK, lw=0.7, ls=(0, (4, 3)), zorder=3)
        ax.set_ylim(0, (core + weak).max() * 1.08)
        ax.set_xlim(0, len(QUARTERS) - 1)
        ax.yaxis.grid(True, color=RULE, lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.set_xticks([QUARTERS.index(f"{y}Q1") for y in range(2021, 2027)])
        ax.set_xticklabels([str(y) for y in range(2021, 2027)])
        ax.set_title(f"{label} ($n$ = {d.ticker.nunique()})", loc="left", pad=6)
        pre, post = d[d.post_chatgpt == 0], d[d.post_chatgpt == 1]
        stats["tech" if tech else "non_tech"] = {
            "firms": int(d.ticker.nunique()),
            "weak_only_share_of_flagged_pre_pct": round(pre.ai_weak_only.sum() / pre.ai.sum() * 100, 1),
            "weak_only_share_of_flagged_post_pct": round(post.ai_weak_only.sum() / post.ai.sum() * 100, 1)}
    axes[0].set_ylabel("Mean flagged sentences per call")
    handles = [Patch(facecolor=CORE, label="Core AI term"),
               Patch(facecolor=WEAK, label="Weak term only"),
               Line2D([], [], color=INK, lw=0.7, ls=(0, (4, 3)), label="ChatGPT release (30 Nov 2022)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.0),
               handlelength=1.6, columnspacing=1.8)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"fig_filter_tiers.{ext}")
    plt.close(fig)
    VAULT_ASSETS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(OUT / "fig_filter_tiers.png", VAULT_ASSETS / "fig_filter_tiers.png")
    (OUT / "fig_filter_tiers_numbers.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
