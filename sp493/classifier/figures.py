"""Aggregate-only figures for the classifier robustness check (same palette as sp493/analysis_full/summarize.py;
the two series colours pass the dataviz validator in light mode)."""
from __future__ import annotations

import textwrap

INK, MUTED, GRID, SURFACE = "#0b0b0b", "#898781", "#e1e0d9", "#fcfcfb"
BLUE, ORANGE = "#2a78d6", "#eb6834"          # categorical slots 1-2: classifier, keyword filter


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _style(ax):
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(labelcolor=MUTED, labelsize=8, color=MUTED)


def calibration_plot(bins, path, subtitle):
    """bins: list of dicts with mean_predicted, observed_rate, n (bins with n == 0 are skipped)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(5.2, 5.0), facecolor=SURFACE)
    _style(ax)
    ax.plot([0, 1], [0, 1], color=MUTED, lw=1, ls=":", label="perfect calibration")
    pts = [b for b in bins if b["n"]]
    ax.plot([b["mean_predicted"] for b in pts], [b["observed_rate"] for b in pts], color=BLUE, lw=2, marker="o",
            ms=5, label="classifier (out-of-fold)")
    for k, b in enumerate(pts):                     # alternate above/below so neighbouring bins don't collide
        ax.annotate(f"n={b['n']}", (b["mean_predicted"], b["observed_rate"]), xytext=(0, 9 if k % 2 else -13),
                    textcoords="offset points", fontsize=7, color=MUTED, ha="center")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("mean predicted probability (bin)", color=MUTED, fontsize=9)
    ax.set_ylabel("share coded about AI by humans", color=MUTED, fontsize=9)
    ax.set_title("Calibration, grouped out-of-fold predictions", loc="left", fontsize=11, color=INK)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.text(0.01, 0.01, textwrap.fill(subtitle, 85), fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(path, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def quarterly_plot(quarters, series, path, subtitle, chatgpt_after="2022Q3"):
    """series: {label: {quarter: share_pct}}, at most two (classifier first, keyword second)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(9, 4.4), facecolor=SURFACE)
    _style(ax)
    ax.grid(axis="x", visible=False)
    x = {q: i for i, q in enumerate(quarters)}
    for (label, s), color in zip(series.items(), (BLUE, ORANGE)):
        ks = [q for q in quarters if q in s]
        if not ks:
            continue
        ax.plot([x[q] for q in ks], [s[q] for q in ks], color=color, lw=2, marker="o", ms=4, label=label)
        ax.annotate(label.split(" (")[0], (x[ks[-1]], s[ks[-1]]), xytext=(6, 0), textcoords="offset points",
                    color=INK, fontsize=8, va="center")
    post = [q for q in quarters if q > chatgpt_after]
    if post and len(post) < len(quarters):          # line between the last pre and first post quarter on the axis
        at = x[post[0]] - 0.5
        ax.axvline(at, color=MUTED, lw=1)
        ax.text(at + 0.1, ax.get_ylim()[1] * 0.95, "ChatGPT, 30 Nov 2022", color=MUTED, fontsize=8,
                va="top")
    step = 1 if len(quarters) <= 12 else 2
    ax.set_xticks(range(0, len(quarters), step))
    ax.set_xticklabels(quarters[::step], rotation=45, fontsize=8)
    ax.set_ylabel("mean share of call units about AI (%)", color=MUTED, fontsize=9)
    ax.set_title("AI share by quarter: classifier vs keyword filter (robustness check)", loc="left", fontsize=11,
                 color=INK)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.text(0.01, 0.01, subtitle, fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=160, facecolor=SURFACE)
    plt.close(fig)
