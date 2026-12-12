"""Put each Nov 18 meeting chart next to the same chart drawn with our model's counts.

Left  = the PNG shown to Prof. Schloetzer on Nov 18, unchanged (sp493/figures_nov13/<name>.png).
Right = the same code with the model's AI-sentence counts (sp493/figures_dec12_compare/model/<name>.png).
The "what changed" line is computed from filter/data and model/data (written by nov18_charts.py).

Run from the repo root, after MODE=filter and MODE=model runs of nov18_charts.py:
    python3 sp493/figures_dec12_compare/side_by_side.py
Writes sp493/figures_dec12_compare/<name>_side_by_side.png and SP493_Nov18_vs_model_Dec12.pdf.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NOV = ROOT / "sp493/figures_nov13"
SURFACE, INK, INK2, MUTED, LAUNCH, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#d23f3f", "#e6e5df"
plt.rcParams.update({"font.family": "Helvetica Neue", "figure.facecolor": SURFACE, "savefig.facecolor": SURFACE})

F = json.load(open(HERE / "filter/data/summary.json"))       # used only where it equals the Nov 18 slide
M = json.load(open(HERE / "model/data/summary.json"))
ND = NOV / "data"                                             # left-side numbers: exactly as printed on Nov 18
NOV_TILES = pd.read_csv(ND / "00_at_a_glance.csv").set_index("tile").value
NOV_LAGS = json.load(open(ND / "02_lags.json"))
BRIEF = json.load(open(ROOT / "sp493/analysis_full/brief_numbers.json"))


def spearman(a, b):
    return pd.Series(a).rank().corr(pd.Series(b).rank())


def waves_line():
    on_f = pd.read_csv(ND / "01_firm_onsets.csv").set_index("ticker").bucket
    on_m = pd.read_csv(HERE / "model/data/01_firm_onsets.csv").set_index("ticker").bucket
    same = (on_f == on_m.reindex(on_f.index)).mean()
    nb = on_f.value_counts()
    lab = {"pre": "before ChatGPT", "w1": "Wave 1", "mid": "steady joiners", "w2": "Wave 2", "never": "not yet"}
    parts = ", ".join(f"{lab[k]} {nb[k]} to {M['buckets'][k]}" for k in lab)
    return (f"Firms per group, keyword to model: {parts}.",
            f"{100 * same:.0f}% of firms land in the same group. The second wave is still the bigger one; "
            f"Wave 1 shrinks because the model finds {M['buckets']['pre'] - nb['pre']} more firms already "
            "talking AI before ChatGPT.")


def glance_line():
    h = M["glance"]
    t, n = "S&P 493 tech", "S&P 493 non-tech"
    return (f"Rise from before to after ChatGPT, keyword to model: tech {NOV_TILES['Tech firms (72)']} to "
            f"×{h[t]['ratio']:.0f}, non-tech {NOV_TILES['Non-tech firms (415)']} to ×{h[n]['ratio']:.1f}.",
            f"The model finds about {M['model_over_filter']:.0f}× as many AI sentences, and relatively more of them before "
            "ChatGPT, so the jump looks smaller. Both say AI talk rose several-fold.")


def ripple_line():
    f, m = NOV_LAGS, M["ripple"]
    return (f"Non-tech's lag behind tech: {f['lag_years_nontech_vs_tech']:.1f} years (keyword) and "
            f"{m['lag_nontech_vs_tech_years']:.1f} years (model).",
            f"Levels roughly double (tech today {f['tech_level_last4']:.1f}% to {m['tech_last4_pct']:.1f}%, non-tech "
            f"{f['nontech_level_last4']:.1f}% to {m['nontech_last4_pct']:.1f}%), but the time gap does not move. "
            "Mag 7 line left out: the model was not run on the Mag 7.")


def sectors_line():
    p = pd.read_csv(ND / "03_pct_firms_with_3plus_core_ai.csv", index_col=0)
    a, b = p.iloc[:, -4:].mean(axis=1).to_dict(), M["sectors_last4_pct"]
    secs = list(a)
    r = spearman([a[s] for s in secs], [b[s] for s in secs])
    fo = sorted(secs, key=lambda s: -a[s])
    mo = sorted(secs, key=lambda s: -b[s])
    return (f"Sector order: rank correlation {r:.2f} between the two counts. Top 3 keyword: {', '.join(fo[:3])}; "
            f"model: {', '.join(mo[:3])}.",
            f"Bottom two both ways: {', '.join(fo[-2:])} (keyword) and {', '.join(mo[-2:])} (model). "
            "Bar: 3 core-AI sentences (keyword) vs 6 model sentences.")


def who_line():
    a = pd.read_csv(ND / "06_firm_core_share_last4q.csv").set_index("ticker").core_pct
    b = pd.read_csv(HERE / "model/data/06_firm_share_last4q_all.csv").set_index("ticker").core_pct
    j = pd.concat([a, b], axis=1, join="inner")
    r = spearman(j.iloc[:, 0].values, j.iloc[:, 1].values)
    top = ", ".join(n for n, _ in M["who_top_nontech"][:6])
    return (f"Firm ranking (last 4 quarters): rank correlation {r:.2f} across {len(j)} firms.",
            f"Top non-tech firms by the model: {top}. Data sellers, travel and data-center REITs lead both ways.")


def sources_line():
    a = {r["subset"]: r["ratio"] for r in BRIEF["within_source"] if r["measure"] == "ai_core_share"}
    b = M["within_source_ratio"]
    return (f"Rise within one source, keyword to model: Fool ×{a['fool']:.0f} to ×{b['fool']:.0f}, Quartr-based "
            f"×{a['secondary']:.0f} to ×{b['secondary']:.0f}, official ×{a['official']:.0f} to ×{b['official']:.0f}.",
            "Every source still shows the same climb, so the rise is not caused by switching transcript sources.")


PAGES = [
    ("00_at_a_glance", "At a glance", glance_line),
    ("01_two_waves", "Fig 1 · The two waves (heat map)", waves_line),
    ("02_ripple", "Fig 2 · Leaders and followers", ripple_line),
    ("03_sector_diffusion", "Fig 3 · Diffusion by sector", sectors_line),
    ("06_who_talks_ai", "Fig 6 · Who is talking", who_line),
    ("07_same_rise_every_source", "Fig 7 · Is it the data?", sources_line),
]


def page(name, kicker, line_fn):
    L, R = plt.imread(NOV / f"{name}.png"), plt.imread(HERE / "model" / f"{name}.png")
    assert L.shape[:2] == R.shape[:2], (name, L.shape, R.shape)
    h_px, w_px = L.shape[:2]
    dpi = 200
    w_in, h_in = w_px / dpi, h_px / dpi
    band, gap, side, foot = 2.15, 0.35, 0.3, 0.45
    W, H = 2 * w_in + gap + 2 * side, h_in + band + foot
    fig = plt.figure(figsize=(W, H), dpi=dpi)
    for k, (img, lab, sub) in enumerate((
            (L, "NOV 18 MEETING  ·  KEYWORD FILTER", "The slide Prof. Schloetzer saw: sentences with a core AI term"),
            (R, "DEC 12  ·  SAME CHART, OUR MODEL", "Sentences our model scores as about AI (raw counts, not corrected)"))):
        x0 = (side + k * (w_in + gap)) / W
        ax = fig.add_axes([x0, foot / H, w_in / W, h_in / H])
        ax.imshow(img, interpolation="lanczos")
        ax.set_axis_off()
        fig.patches.append(plt.Rectangle((x0, foot / H), w_in / W, h_in / H, transform=fig.transFigure, fill=False,
                                         ec=GRID, lw=1.2))
        fig.text(x0, (foot + h_in + 0.32) / H, lab, fontsize=15, fontweight="bold", color=LAUNCH if k else INK2,
                 va="bottom")
        fig.text(x0, (foot + h_in + 0.1) / H, sub, fontsize=12.5, color=INK2, va="bottom")
    a, b = line_fn()
    fig.text(side / W, (H - 0.22) / H, f"{kicker}  ·  what changed with the model", fontsize=12, color=LAUNCH,
             fontweight="bold", va="top")
    fig.text(side / W, (H - 0.52) / H, a, fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(side / W, (H - 0.9) / H, b, fontsize=14, color=INK2, va="top")
    fig.text(side / W, 0.14 / H, "Right side: the same code as the Nov 18 charts with one swap, the count of AI sentences per "
             "call (sp493/model/results/call_scores.csv, 10,490 of the 10,491 calls). \"Regular talking point\" bar = 6 model "
             "AI sentences instead of 3 core-AI sentences, because the model counts about twice as many. Not the "
             "design-based correction.", fontsize=10.5, color=MUTED, va="bottom")
    out = HERE / f"{name}_side_by_side.png"
    fig.savefig(out, dpi=dpi)
    return fig


if __name__ == "__main__":
    with PdfPages(HERE / "SP493_Nov18_vs_model_Dec12.pdf") as pdf:
        for name, kicker, fn in PAGES:
            fig = page(name, kicker, fn)
            pdf.savefig(fig, dpi=110)
            plt.close(fig)
            print("wrote", name)
