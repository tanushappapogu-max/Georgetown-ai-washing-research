"""The Nov 18 meeting charts (copied from sp493/figures_nov13/make_figures.py), drawn two ways for a side-by-side.

  MODE=filter  the keyword filter, exactly as shown to Prof. Schloetzer on Nov 18 (same code, same numbers)
  MODE=v2      the same as model, with the v2 model's counts (sp493/model/results_v2/call_scores.csv, Dec 13)
  OUT=<folder> write somewhere other than sp493/figures_dec12_compare/<MODE>/ (sp493/figures_dec17 uses this)
  MODE=model   the same charts with our model's counts (sp493/model/results/call_scores.csv): a sentence counts as
               AI talk when the model gives P(about AI) >= 0.5. Raw counts, not the design-based correction.

Run from the repo root:  MODE=filter python3 sp493/figures_dec12_compare/nov18_charts.py   (then MODE=model)
then python3 sp493/figures_dec12_compare/side_by_side.py. Writes to sp493/figures_dec12_compare/<MODE>/.
Figs 4 and 5 (topics, vocabulary) are not redrawn: they need sentence-level model scores, which are not on this
machine (probs.npy is on Drive). Changes from the Nov 13 script are marked "MODE".

Inputs (all committed, no transcript text needed):
  sp493/analysis_full/call_measures.csv     one row per call (run_measure.py); the 18 zero-unit calls are dropped
  sp493/universe.csv                        ticker -> GICS sector ("tech" = Information Technology)
  sp493/analysis_full/brief_numbers.json    Mag 7 quarterly core-AI share, pre/post CIs, within-firm shares
  sp493/analysis_full/meeting_figures.py    stored topic counts (TOPIC_BY_QUARTER, SECTOR_TOPIC) and TOPICS patterns
  earnings_calls_canonical_extended/earnings_call_sentences.csv   Mag 7 AI sentences (for the Mag 7 vocabulary panel)

Definitions follow meeting_figures.py: calendar quarter of the call, ChatGPT line between 2022 Q3 and 2022 Q4 calls,
core-AI share = core-AI sentences / all sentences in the call, unweighted mean over calls. Everything is descriptive and
pre-validation (the 900-unit hand-coded sample has not been scored yet).
"""
import glob
import importlib.util
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.transforms as mtrans
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, LogNorm, to_rgba
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path as MPath

MODE = os.environ.get("MODE", "filter")
assert MODE in ("filter", "model", "v2"), MODE
SRC_DIR = Path(__file__).resolve().parent
ROOT = SRC_DIR.parents[1]
HERE = Path(os.environ["OUT"]).resolve() if os.environ.get("OUT") else SRC_DIR / MODE                                     # MODE: output folder per measure
DATA = HERE / "data"
TECH = "Information Technology"
# "AI is a talking point": at least 3 core-AI sentences on the call. MODE: the model counts about twice as many AI
# sentences on the same calls (model/data/summary.json, "model_over_filter"), so its bar is 6.
# v2 counts about 1.8 times as many (1.78 over the same 10,490 calls), so its bar is 5.
TH = {"filter": 3, "model": 6, "v2": 5}[MODE]
MANY = {"filter": "", "model": "about twice as many", "v2": "about 1.8 times as many"}[MODE]
CALL_SRC = {"filter": "sp493/analysis_full/call_measures.csv", "model": "sp493/model/results/call_scores.csv",
            "v2": "sp493/model/results_v2/call_scores.csv"}[MODE]

# ---------------------------------------------------------------- design tokens
SURFACE, INK, INK2, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GRID, BASE = "#e6e5df", "#c3c2b7"
C_TECH, C_NON, C_MAG7 = "#2a78d6", "#eb6834", "#2b2a27"
C_GEN, C_AGENT = "#6250d6", "#1baf7a"
LAUNCH, LAUNCH_TINT = "#d23f3f", "#fbefed"
# topic colors (validated adjacent order: magenta, violet, aqua, yellow, red; ML stays neutral gray on purpose)
T_COL = {"Machine learning": "#9a9892", "LLMs / foundation models": "#e87ba4", "Generative AI": C_GEN,
         "AI agents": C_AGENT, "Training & inference compute": "#eda100", "PRODUCT": "#e34948"}
# sources (validated all-pairs)
S_COL = {"Motley Fool": "#eda100", "Quartr-based sites": "#1baf7a", "Official company transcripts": "#6250d6"}
# sequential heat ramp for the firm x quarter grid (analogous warm neighbors, light -> dark, with a scale legend)
HEAT = LinearSegmentedColormap.from_list("heat", ["#fde9c4", "#f8c36b", "#f2913e", "#dc5a35", "#b02f4a", "#6f1d55", "#2e0d3d"])
ZERO, NOCALL = "#eeede8", SURFACE

for f in glob.glob("/usr/share/fonts/opentype/inter/*.otf"):
    fm.fontManager.addfont(f)
# MODE: Inter is not installed on this Mac, so both versions use Helvetica Neue (the Dec 11/12 figures' font)
FONT = "Inter" if any(x.name == "Inter" for x in fm.fontManager.ttflist) else "Helvetica Neue"
plt.rcParams.update({
    "font.family": FONT, "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": BASE, "axes.linewidth": 0.9,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 6, "ytick.major.pad": 6,
    "legend.frameon": False, "savefig.dpi": 200,
})
TITLE_FONT = "Inter Display" if FONT == "Inter" else FONT


# ---------------------------------------------------------------- data
def load_calls():
    c = pd.read_csv(ROOT / "sp493/analysis_full/call_measures.csv")
    c = c[c.ai_share.notna()].copy()                     # 18 calls parse to zero units
    if MODE != "filter":                                 # MODE: swap in the model's AI-sentence count and share
        k = ["ticker", "calendar_year", "calendar_quarter"]
        s = pd.read_csv(ROOT / CALL_SRC)[k + ["ai_sentences", "model_ai_share"]]
        c = c.merge(s, on=k, how="inner", validate="one_to_one")   # 10,490 of 10,491 (MET 2025 Q2 not scored)
        c["kw_core"] = c.ai_core
        c["ai_core"], c["ai_core_share"] = c.ai_sentences, c.model_ai_share
    u = pd.read_csv(ROOT / "sp493/universe.csv")[["ticker", "gics_sector"]]
    c = c.merge(u, on="ticker", how="left")
    c["q"] = c.calendar_year.astype(str) + "Q" + c.calendar_quarter.astype(str)
    c["tech"] = c.gics_sector == TECH
    c["core_pct"] = c.ai_core_share * 100
    c["src"] = c.source_tier.map({"fool": "Motley Fool", "official": "Official company transcripts",
                                  "secondary": "Quartr-based sites", "machine": "Machine (official audio)"})
    return c


def load_meeting_module():
    spec = importlib.util.spec_from_file_location("mf", ROOT / "sp493/analysis_full/meeting_figures.py")
    mf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mf)
    return mf


CALLS = load_calls()
Q = sorted(CALLS.q.unique())
QI = {q: i for i, q in enumerate(Q)}
CALLS["qi"] = CALLS.q.map(QI)
LX = QI["2022Q4"] - 0.5                                   # ChatGPT line (calls for 2022 Q4 were held in early 2023)
BRIEF = json.load(open(ROOT / "sp493/analysis_full/brief_numbers.json"))
MF = None                                                 # MODE: only Figs 4-5 use it, and they are not redrawn
DATA.mkdir(parents=True, exist_ok=True)
SUMMARY = {"mode": MODE, "TH": TH}                         # MODE: key numbers for the side-by-side captions
N_CALLS, N_FIRMS = len(CALLS), CALLS.ticker.nunique()

NAME_FIX = {"Moody's Corporation": "Moody's", "Fidelity National Information Services": "FIS",
            "News Corp (Class A)": "News Corp", "Automatic Data Processing": "ADP", "Booking Holdings": "Booking",
            "Verisk Analytics": "Verisk", "Home Depot (The)": "Home Depot", "Willis Towers Watson": "WTW",
            "Intercontinental Exchange": "ICE", "Schlumberger": "SLB", "Colgate-Palmolive": "Colgate",
            "PG&E Corporation": "PG&E", "Oracle Corporation": "Oracle", "Workday, Inc.": "Workday",
            "eBay Inc.": "eBay", "Visa Inc.": "Visa", "Nasdaq, Inc.": "Nasdaq", "Adobe Inc.": "Adobe",
            "American International Group": "AIG", "Dow Inc.": "Dow", "JPMorgan Chase": "JPMorgan",
            "PPG Industries": "PPG", "Veeva Systems": "Veeva", "Devon Energy": "Devon", "Baker Hughes": "Baker Hughes",
            "Omnicom Group": "Omnicom", "Expedia Group": "Expedia", "Xcel Energy": "Xcel"}


def short_name(s):
    s = NAME_FIX.get(s, s)
    for suf in (" Corporation", " Corp.", " Corp", " Inc.", " Inc", " Holdings", " Group", " Company", " Co."):
        if s.endswith(suf):
            s = s[: -len(suf)]
    return s.strip().rstrip(",")


def qlabel(q, two_line=False):
    return f"Q{q[-1]}\n{q[:4]}" if two_line else f"{q[:4]} Q{q[-1]}"


# ---------------------------------------------------------------- chrome helpers
def new_fig(w=13.333, h=7.5):
    return plt.figure(figsize=(w, h))


def header(fig, kicker, title, sub, top=0.955):
    """Kicker + title + subtitle. Returns the figure-y just below the subtitle."""
    H = fig.get_figheight()
    fig.text(0.035, top, kicker.upper(), fontsize=10, fontweight="semibold", color=LAUNCH, ha="left", va="top")
    stamp = {"filter": "AI-WASHING PROJECT  ·  S&P 493 EXPANSION  ·  NOV 13, 2026",
             "model": "AI DIFFUSION PROJECT  ·  S&P 493  ·  OUR MODEL  ·  DEC 12, 2026",
             "v2": "AI DIFFUSION PROJECT  ·  S&P 493  ·  OUR MODEL (V2)  ·  DEC 17, 2026"}[MODE]
    fig.text(0.965, top, stamp, fontsize=9, color=MUTED, ha="right", va="top", fontweight="medium")
    nlines = title.count("\n") + 1
    y = top - 0.30 / H
    fig.text(0.035, y, title, fontsize=22, fontweight="bold", family=TITLE_FONT, ha="left", va="top", linespacing=1.12)
    y -= (22 * 1.25 * nlines + 8) / 72 / H
    nsub = sub.count("\n") + 1
    fig.text(0.035, y, sub, fontsize=12.5, color=INK2, ha="left", va="top", linespacing=1.35)
    return y - (12.5 * 1.4 * nsub) / 72 / H


def footer(fig, text, y=0.02):
    fig.text(0.035, y, text, fontsize=8.8, color=MUTED, ha="left", va="bottom", linespacing=1.45)


def quarter_axis(ax, every=2, two_line=True, launch=True, tint=True, label_launch=True, fs=10):
    ax.set_xticks(range(0, len(Q), every))
    ax.set_xticklabels([qlabel(q, two_line) for q in Q[::every]], fontsize=fs)
    ax.set_xlim(-0.6, len(Q) - 0.4)
    if tint:
        ax.axvspan(LX, len(Q) - 0.4, color=LAUNCH_TINT, zorder=0, lw=0)
    if launch:
        ax.axvline(LX, color=LAUNCH, lw=1.6, zorder=1)
        if label_launch:
            ax.text(LX - 0.15, 0.985, "ChatGPT\nlaunches", transform=ax.get_xaxis_transform(), ha="right", va="top",
                    fontsize=10, color=LAUNCH, fontweight="semibold", linespacing=1.1)


def hgrid(ax):
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)


def log_pct_axis(ax, ticks, lo, hi):
    ax.set_yscale("log")
    ax.set_ylim(lo, hi)
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{t:g}%" for t in ticks])
    ax.minorticks_off()


def legend_row(fig, x, y, items, fs=11):
    """Colored square + label, laid out left to right in figure coords. Text stays in ink (identity is the square)."""
    r = fig.canvas.get_renderer()
    for lab, col in items:
        h = 0.009 * fig.get_figwidth() / fig.get_figheight()
        fig.patches.append(Rectangle((x, y - h / 2), 0.009, h, transform=fig.transFigure, fc=col, ec="none"))
        t = fig.text(x + 0.014, y, lab, fontsize=fs, color=INK, va="center", fontweight="medium")
        w = t.get_window_extent(renderer=r).width / fig.bbox.width
        x += 0.014 + w + 0.025
    return x


MODEL_WORDS = [                                           # MODE: relabel the measure on every model-version chart
    ("Core-AI share", "Model AI share"), ("core-AI share", "model AI share"),
    ("Core-AI sentences", "Model AI sentences"), ("core-AI sentences", "model AI sentences"),
    ("core-AI sentence", "model AI sentence"), ("core-AI", "model AI"),
    ("Source: sp493/analysis_full/call_measures.csv", "Source: " + CALL_SRC),
    ("sp493/analysis_full/call_measures.csv", CALL_SRC),
    ("→", "to"),                                          # Helvetica Neue has no arrow glyph
]


def save(fig, name):
    if MODE != "filter":
        import matplotlib.text as mtext
        for t in fig.findobj(mtext.Text):
            s = t.get_text()
            for a, b in MODEL_WORDS:
                s = s.replace(a, b)
            t.set_text(s)
    fig.savefig(HERE / f"{name}.png")
    plt.close(fig)
    print("wrote", MODE, name)


def firm_boot_diff(c, reps=1000, seed=20261107):
    """MODE: post minus pre mean of call-level share (pct points), 95% CI from resampling firms (as brief_numbers)."""
    rng = np.random.default_rng(seed)
    g = c.groupby(["ticker", "post_chatgpt"]).ai_core_share.agg(["sum", "size"]).unstack(fill_value=0)
    S, N = g["sum"].values, g["size"].values
    out = []
    for _ in range(reps):
        i = rng.integers(0, len(g), len(g))
        s, n = S[i].sum(0), N[i].sum(0)
        out.append(100 * (s[1] / n[1] - s[0] / n[0]))
    return np.percentile(out, [2.5, 97.5])


def pre_post(c):
    pre, post = 100 * c[c.post_chatgpt == 0].ai_core_share.mean(), 100 * c[c.post_chatgpt == 1].ai_core_share.mean()
    lo, hi = firm_boot_diff(c)
    f = c.groupby(["ticker", "post_chatgpt"]).ai_core_share.mean().unstack().dropna()
    return {"pre_pct": pre, "post_pct": post, "ratio": post / pre, "ci_lo_pp": lo, "ci_hi_pp": hi,
            "share_up": float((f[1] > f[0]).mean()), "firms_both": len(f)}


# ======================================================================================= FIG 0: at a glance
def fig0_glance():
    pp = {r["subset"]: r for r in BRIEF["pre_post"] if r["measure"] == "ai_core_share"}
    wf = BRIEF["within_firm"]
    # MODE: recompute the same numbers from CALLS (filter mode: check that they reproduce brief_numbers.json)
    mine = {"S&P 493 tech": pre_post(CALLS[CALLS.tech]), "S&P 493 non-tech": pre_post(CALLS[~CALLS.tech])}
    if MODE == "filter":
        for k, v in mine.items():
            assert abs(v["pre_pct"] - pp[k]["pre_pct"]) < 6e-4 and abs(v["post_pct"] - pp[k]["post_pct"]) < 6e-4, (k, v)
            assert abs(v["share_up"] - wf[k]["core_only_all_sources"]["share_up"]) < 6e-4, (k, v)
            print("check", k, "CI", v["ci_lo_pp"], v["ci_hi_pp"], "vs brief", pp[k]["ci_lo_pp"], pp[k]["ci_hi_pp"])
    else:
        pp = mine
        wf = {k: {"core_only_all_sources": {"share_up": v["share_up"]}} for k, v in mine.items()}
    SUMMARY["glance"] = {k: {kk: float(vv) for kk, vv in v.items()} for k, v in mine.items()}
    q_last = Q[-1]
    nt_last = CALLS[(CALLS.q == q_last) & ~CALLS.tech]
    nt_pre = CALLS[(CALLS.post_chatgpt == 0) & ~CALLS.tech]
    talk_now = 100 * (nt_last.ai_core >= TH).mean()
    talk_pre = 100 * (nt_pre.ai_core >= TH).mean()
    eligible = 10535
    SUMMARY["talk_now_pre"] = [float(talk_pre), float(talk_now)]
    fig = new_fig(13.333, 7.5)
    if MODE == "filter":
        header(fig, "The S&P 493 expansion at a glance",
               "AI talk on earnings calls rose about tenfold across the S&P 493",
               f"{N_CALLS:,} earnings calls from {N_FIRMS} companies, calendar 2021 Q1 to 2026 Q2. "
               "Core-AI share = sentences using a core AI term ÷ all sentences on the call.")
    else:
        header(fig, "The S&P 493 expansion at a glance, by our model",
               f"By our model's count AI talk rose ×{pp['S&P 493 tech']['ratio']:.0f} at tech firms and "
               f"×{pp['S&P 493 non-tech']['ratio']:.0f} elsewhere",
               f"Same {N_CALLS:,} calls from {N_FIRMS} companies. Model AI share = sentences our model scores as about AI "
               "(P ≥ 0.5) ÷ all sentences on the call.")
    tiles = [
        ("Coverage", f"{100 * N_CALLS / eligible:.1f}%", f"{N_CALLS:,} of {eligible:,} eligible\ncompany-quarters measured", INK),
        ("Tech firms (72)", f"×{pp['S&P 493 tech']['ratio']:.0f}",
         f"core-AI share {pp['S&P 493 tech']['pre_pct']:.2f}% → {pp['S&P 493 tech']['post_pct']:.2f}%,\n"
         f"before vs after ChatGPT", C_TECH),
        ("Non-tech firms (415)", f"×{pp['S&P 493 non-tech']['ratio']:.1f}",
         f"core-AI share {pp['S&P 493 non-tech']['pre_pct']:.2f}% → {pp['S&P 493 non-tech']['post_pct']:.2f}%;\n"
         f"95% CI of the rise +{pp['S&P 493 non-tech']['ci_lo_pp']:.2f} to +{pp['S&P 493 non-tech']['ci_hi_pp']:.2f} pts", C_NON),
        ("AI as a talking point", f"{talk_pre:.0f}% → {talk_now:.0f}%",
         f"of non-tech calls have ≥{TH} core-AI sentences\n(before ChatGPT → {qlabel(q_last)})", C_NON),
        ("Within firms", f"{100 * wf['S&P 493 non-tech']['core_only_all_sources']['share_up']:.0f}%",
         f"of non-tech firms raised their own core-AI\nshare ({100 * wf['S&P 493 tech']['core_only_all_sources']['share_up']:.0f}% of tech firms)", C_NON),
        ("Plateau at the top", "~16%",
         "Mag 7 core-AI share, flat since 2023\nwhile the S&P 493 keeps climbing", C_MAG7),
    ]
    if MODE != "filter":                                 # MODE: the model was not run on the Mag 7 calls
        r = CALLS.ai_core.sum() / CALLS.kw_core.sum()
        SUMMARY["model_over_filter"] = float(r)
        tiles[-1] = ("Model vs. keyword filter", f"{r:.1f}×",
                     "as many AI sentences as the filter finds\non the same calls (Mag 7 not re-scored)", C_MAG7)
    x0s, y0s = [0.035, 0.35, 0.665], [0.445, 0.115]
    tw, th_ = 0.30, 0.295
    for k, (lab, big, small, col) in enumerate(tiles):
        x0, y0 = x0s[k % 3], y0s[k // 3]
        fig.patches.append(FancyBboxPatch((x0, y0), tw, th_, boxstyle="round,pad=0,rounding_size=0.012",
                                          transform=fig.transFigure, facecolor="#ffffff", edgecolor="#e6e5df", lw=1.0))
        fig.patches.append(Rectangle((x0 + 0.018, y0 + th_ - 0.058), 0.005, 0.032, transform=fig.transFigure,
                                     facecolor=col, edgecolor="none"))
        fig.text(x0 + 0.03, y0 + th_ - 0.042, lab, fontsize=12.5, color=INK2, fontweight="semibold", va="center")
        fig.text(x0 + 0.018, y0 + th_ - 0.09, big, fontsize=42, fontweight="bold", family=TITLE_FONT, va="top")
        fig.text(x0 + 0.018, y0 + 0.032, small, fontsize=11, color=INK2, va="bottom", linespacing=1.4)
    if MODE == "filter":
        footer(fig, "Unweighted means of call-level shares; firm-bootstrap 95% CIs (1,000 draws, seed 20261107) from "
                    "brief_numbers.json. Mag 7 = Advik's 6 sentence-comparable firms (Amazon excluded).\n"
                    "Pre-validation: the 900-unit hand-coded sample is not scored yet.")
    else:
        footer(fig, "Unweighted means of call-level shares; firm-bootstrap 95% CIs (1,000 draws, seed 20261107), same "
                    f"method as the keyword version. \"Talking point\" bar = {TH} model AI sentences (the model counts\n"
                    f"{MANY}). Raw model counts, not corrected with the 888 hand-coded sentences. "
                    f"Source: {CALL_SRC}.")
    save(fig, "00_at_a_glance")
    pd.DataFrame([{"tile": t[0], "value": t[1], "detail": t[2].replace("\n", " ")} for t in tiles]).to_csv(
        DATA / "00_at_a_glance.csv", index=False)


# ======================================================================================= FIG 1: the two waves
def onset_quarter(g):
    """First quarter from which the firm says >= TH core-AI sentences on at least half of its calls from then on."""
    g = g.sort_values("qi")
    hit, qs = (g.ai_core >= TH).values, g.qi.values
    for k in range(len(hit)):
        if hit[k] and hit[k:].mean() >= 0.5:
            return qs[k]
    return np.nan


def fig1_waves():
    on = CALLS.groupby("ticker").apply(onset_quarter, include_groups=False).rename("onset")
    firms = CALLS.groupby("ticker").agg(name=("security", "first"), tech=("tech", "first"),
                                         sector=("gics_sector", "first"))
    post_mean = CALLS[CALLS.post_chatgpt == 1].groupby("ticker").core_pct.mean()
    firms = firms.join(on).join(post_mean.rename("post_mean"))
    firms["okey"] = firms.onset.fillna(99)
    firms = firms.sort_values(["okey", "post_mean"], ascending=[True, False])
    M = CALLS.pivot(index="ticker", columns="qi", values="core_pct").reindex(index=firms.index, columns=range(len(Q)))

    def bucket(o):
        if np.isnan(o):
            return "never"
        if o <= QI["2022Q3"]:
            return "pre"
        if o <= QI["2023Q2"]:
            return "w1"
        if o <= QI["2024Q3"]:
            return "mid"
        return "w2"
    firms["bucket"] = firms.onset.map(bucket)
    nb = firms.bucket.value_counts()
    SUMMARY["buckets"] = {k: int(v) for k, v in nb.items()}
    assert nb.get("w2", 0) > nb.get("w1", 0), "MODE: title below says the second wave is bigger"

    norm = LogNorm(vmin=0.1, vmax=20)
    rgba = np.zeros(M.shape + (4,))
    vals = M.values
    pos = np.nan_to_num(vals, nan=0) > 0
    rgba[pos] = HEAT(norm(np.clip(vals[pos], 0.1, 20)))
    rgba[(vals == 0)] = to_rgba(ZERO)
    rgba[np.isnan(vals)] = to_rgba(NOCALL)

    fig = new_fig(13.333, 8.6)
    header(fig, "Fig 1 · Diffusion across the S&P 493",
           "AI talk swept the S&P 493 in two waves, and the second one is bigger",
           f"Each row is one of {len(firms)} companies; each column is a quarter. Rows are sorted by the quarter AI became "
           f"a regular talking point on that firm's calls.", top=0.962)
    L, R, B, T = 0.215, 0.865, 0.115, 0.67
    axh = fig.add_axes([L, T + 0.012, R - L, 0.13])
    ax = fig.add_axes([L, B, R - L, T - B])

    ax.imshow(rgba, aspect="auto", interpolation="nearest", extent=(-0.5, len(Q) - 0.5, len(firms) - 0.5, -0.5))
    ys, xs = [], []
    for i, o in enumerate(firms.onset.values):         # the wave front: a step line along each firm's onset
        if np.isnan(o):
            break
        xs += [o - 0.5, o - 0.5]
        ys += [i - 0.5, i + 0.5]
    ax.plot(xs, ys, color=INK, lw=1.1, zorder=3, solid_joinstyle="miter")
    ax.axvline(LX, color=LAUNCH, lw=1.8, zorder=4)
    groups = [("pre", "Talking AI before ChatGPT", "already there in 2021–22"),
              ("w1", "Wave 1: the ChatGPT moment", "calls held in 2023"),
              ("mid", "Steady joiners", "2023 Q3 – 2024 Q3"),
              ("w2", "Wave 2: the agents era", "calls held in 2025–26"),
              ("never", "Not a regular topic yet", "")]
    start = 0
    for key, lab, sub in groups:
        n = int(nb.get(key, 0))
        mid = start + n / 2 - 0.5
        if start:
            ax.axhline(start - 0.5, color=SURFACE, lw=2.4, zorder=5)
        ax.plot([-0.8, -0.8], [start - 0.2, start + n - 0.8], color=INK2 if key in ("w1", "w2") else BASE,
                lw=1.6, clip_on=False, zorder=6, solid_capstyle="butt")
        strong = key in ("w1", "w2")
        ax.annotate(lab, (-1.1, mid), xytext=(0, 3), textcoords="offset points", ha="right", va="bottom",
                    fontsize=11.5, color=INK if strong else INK2, fontweight="bold" if strong else "semibold",
                    annotation_clip=False)
        ax.annotate(f"{n} firms" + (f" · {sub}" if sub else ""), (-1.1, mid), xytext=(0, -2),
                    textcoords="offset points", ha="right", va="top", fontsize=9.5, color=MUTED, annotation_clip=False)
        start += n
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks(range(0, len(Q), 2))
    ax.set_xticklabels([qlabel(q, True) for q in Q[::2]], fontsize=10)
    ax.set_xlim(-0.5, len(Q) - 0.5)
    # tech / non-tech strip on the right
    axs = fig.add_axes([R + 0.004, B, 0.009, T - B])
    strip = np.array([[to_rgba(C_TECH if t else C_NON)] for t in firms.tech.values])
    axs.imshow(strip, aspect="auto", interpolation="nearest")
    axs.set_axis_off()
    for i, (lab, col) in enumerate((("tech", C_TECH), ("non-tech", C_NON))):
        fig.patches.append(Rectangle((R + 0.018, T - 0.018 - 0.026 * i), 0.008, 0.013, transform=fig.transFigure,
                                     fc=col, ec="none"))
        fig.text(R + 0.03, T - 0.0115 - 0.026 * i, lab, fontsize=9.5, va="center", color=INK, fontweight="medium")
    # color scale
    axc = fig.add_axes([R + 0.06, B + 0.13, 0.012, 0.27])
    grad = np.logspace(np.log10(0.1), np.log10(20), 256)[::-1].reshape(-1, 1)
    axc.imshow(HEAT(norm(grad)), aspect="auto", extent=(0, 1, np.log10(0.1), np.log10(20)))
    axc.set_xticks([])
    axc.yaxis.tick_right()
    tks = [0.1, 0.3, 1, 3, 10, 20]
    axc.set_yticks(np.log10(tks))
    axc.set_yticklabels([f"{t:g}%" + ("+" if t == 20 else "") for t in tks], fontsize=9)
    for s_ in axc.spines.values():
        s_.set_visible(False)
    fig.text(R + 0.052, B + 0.415, "Core-AI share\nof the call", fontsize=9.5, color=INK2, va="bottom", linespacing=1.2)
    for yy, fc, lab in ((B + 0.075, ZERO, "no AI"), (B + 0.04, NOCALL, "no call")):
        fig.patches.append(Rectangle((R + 0.06, yy), 0.012, 0.02, transform=fig.transFigure, fc=fc, ec=BASE, lw=0.5))
        fig.text(R + 0.077, yy + 0.01, lab, fontsize=9, color=INK2, va="center")

    # onset histogram
    cnt_t = firms[firms.tech].onset.value_counts().reindex(range(len(Q)), fill_value=0)
    cnt_n = firms[~firms.tech].onset.value_counts().reindex(range(len(Q)), fill_value=0)
    x = np.arange(len(Q))
    axh.bar(x, cnt_t.values, width=0.8, color=C_TECH, lw=0)
    axh.bar(x, cnt_n.values, width=0.8, bottom=cnt_t.values + 0.35, color=C_NON, lw=0)
    tot = cnt_t + cnt_n
    axh.set_xlim(-0.5, len(Q) - 0.5)
    axh.set_ylim(0, tot.max() * 1.6)
    axh.set_xticks([])
    axh.set_yticks([])
    axh.spines["left"].set_visible(False)
    axh.spines["bottom"].set_color(BASE)
    axh.axvline(LX, color=LAUNCH, lw=1.8)
    axh.text(LX - 0.2, 0.98, "ChatGPT\nlaunches", transform=axh.get_xaxis_transform(), ha="right", va="top",
             fontsize=10, color=LAUNCH, fontweight="semibold", linespacing=1.1)
    for i in x:
        if tot[i] >= 18:
            axh.text(i, tot[i] + 0.8, f"{tot[i]}" + ("*" if i == 0 else ""), ha="center", va="bottom", fontsize=9,
                     color=INK2)
    for key, (a, b_) in (("w1", (QI["2022Q4"], QI["2023Q2"])), ("w2", (QI["2024Q4"], QI["2026Q2"]))):
        ytop = tot.max() * 1.33
        axh.plot([a - 0.4, a - 0.4, b_ + 0.4, b_ + 0.4], [ytop - 2.5, ytop, ytop, ytop - 2.5], color=INK, lw=1.2)
        axh.text(a - 0.4 if key == "w1" else (a + b_) / 2, ytop + 1.2,
                 f"Wave {key[1]} · {int(nb[key])} firms", ha="left" if key == "w1" else "center", va="bottom",
                 fontsize=11.5, fontweight="bold")
    fig.text(L - 0.012, T + 0.012 + 0.065, "Firms whose AI talk\nbecomes regular\nthat quarter", ha="right", va="center",
             fontsize=9.5, color=INK2, linespacing=1.2)
    footer(fig, f"\"Regular talking point\": the firm says ≥{TH} core-AI sentences on a call, and on at least half of its "
                "calls after that. *2021 Q1 = at or before the first quarter of data. Onsets in the last two quarters rest "
                "on one or two calls.\nWave 2 also shows up within a single transcript source (Fig 7). Color = core-AI "
                f"sentences ÷ all sentences on that call (log scale). {N_CALLS:,} calls, {len(firms)} firms. "
                "Source: sp493/analysis_full/call_measures.csv.", y=0.014)
    if MODE != "filter":                                  # MODE: name the bar change where the chart is read
        fig.text(0.035, 0.81, f"Bar: ≥{TH} model AI sentences\n(keyword version: ≥3), since the\nmodel counts {MANY}",
                 fontsize=9.5, color=LAUNCH, fontweight="semibold", va="center", linespacing=1.25)
    save(fig, "01_two_waves")
    out = firms.reset_index()[["ticker", "name", "sector", "tech", "onset", "bucket", "post_mean"]]
    out["onset_quarter"] = out.onset.map(lambda i: Q[int(i)] if i == i else "")
    out.to_csv(DATA / "01_firm_onsets.csv", index=False)
    pd.DataFrame({"quarter": Q, "onsets_tech": cnt_t.values, "onsets_nontech": cnt_n.values}).to_csv(
        DATA / "01_onsets_by_quarter.csv", index=False)
    return nb


# ======================================================================================= FIG 2: the ripple
def first_cross(series, level, idx):
    """Fractional index where `series` first reaches `level` and stays at or above it for the next 2 points
    (log-linear interpolation between the two quarters around the crossing)."""
    v = np.asarray(series, float)
    for k in range(1, len(v)):
        if v[k] >= level and v[k - 1] < level and np.all(v[k:k + 3] >= level * 0.999):
            f = (np.log(level) - np.log(v[k - 1])) / (np.log(v[k]) - np.log(v[k - 1]))
            return idx[k - 1] + f
    return np.nan


def fig2_ripple():
    t = CALLS[CALLS.tech].groupby("qi").core_pct.mean().reindex(range(len(Q)))
    n = CALLS[~CALLS.tech].groupby("qi").core_pct.mean().reindex(range(len(Q)))
    m = pd.Series({QI[r["quarter"]]: r["ai_core_share"] for r in BRIEF["by_quarter"] if r["group"] == "Mag 7"})
    lvl_n, lvl_t = n.iloc[-4:].mean(), t.iloc[-4:].mean()
    x_t = first_cross(t.values, lvl_n, t.index.values)
    x_m = first_cross(m.values, lvl_t, m.index.values)
    today = len(Q) - 2.5                                   # middle of the last 4 quarters
    yrs_n, yrs_t = (today - x_t) / 4, (today - x_m) / 4
    if MODE != "filter":                                   # MODE: the Mag 7 line is keyword-only; the model never
        m, x_m, yrs_t = None, np.nan, np.nan               # scored those calls, so it and its lag are left out
    SUMMARY["ripple"] = {"lag_nontech_vs_tech_years": float(yrs_n), "lag_tech_vs_mag7_years": float(yrs_t),
                         "tech_last4_pct": float(lvl_t), "nontech_last4_pct": float(lvl_n)}

    fig = new_fig()
    if MODE == "filter":
        yb = header(fig, "Fig 2 · Leaders and followers",
                    "Each ring of the market runs about three years behind the one inside it",
                    "Core-AI share of earnings-call sentences, log scale. The Mag 7 have been flat since 2023; "
                    "S&P 493 tech is still edging up; non-tech is still climbing.")
    else:
        yb = header(fig, "Fig 2 · Leaders and followers, by our model",
                    f"Non-tech still runs about {yrs_n:.0f} years behind tech by the model's count",
                    "Model AI share of earnings-call sentences, log scale. The Mag 7 line is not redrawn: the model "
                    "was not run on the Mag 7 calls.")
    ax = fig.add_axes([0.075, 0.155, 0.75, yb - 0.175])
    quarter_axis(ax)
    hgrid(ax)
    log_pct_axis(ax, [0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20], 0.045, 30)
    ax.set_ylabel("Core-AI sentences, % of the call", fontsize=11)
    for s, col, lab, lw in ((m, C_MAG7, "Mag 7", 2.8), (t, C_TECH, "S&P 493 tech", 2.4), (n, C_NON, "S&P 493 non-tech", 2.4)):
        if s is None:
            continue
        ax.plot(s.index, s.values, color=col, lw=lw, zorder=4, solid_capstyle="round")
        ax.scatter(s.index, s.values, s=22, color=col, zorder=5, edgecolor=SURFACE, lw=1.2)
        v = s.values[-1]
        ax.annotate(f"{lab}  ", (s.index[-1], v), xytext=(12, 0), textcoords="offset points", va="center",
                    fontsize=12.5, fontweight="bold", color=INK)
        ax.annotate(f"{v:.1f}%" if v >= 1 else f"{v:.2f}%", (s.index[-1], v), xytext=(12, -16),
                    textcoords="offset points", va="center", fontsize=11, color=INK2)

    def lag_arrow(x0, level, col, text, ytxt, xtxt):
        x1 = len(Q) - 4.15
        ax.add_patch(FancyArrowPatch((x0, level), (x1, level), arrowstyle="-|>,head_length=7,head_width=4",
                                     color=col, lw=1.6, zorder=6, shrinkA=6, shrinkB=0))
        ax.scatter([x0], [level], s=70, facecolor=SURFACE, edgecolor=col, lw=2, zorder=7)
        ax.plot([len(Q) - 4, len(Q) - 1], [level, level], color=col, lw=7, alpha=0.3, zorder=3, solid_capstyle="butt")
        ax.text(xtxt, ytxt, text, ha="center", va="center", fontsize=10.5, color=INK, fontweight="semibold",
                bbox=dict(boxstyle="round,pad=0.35", fc=SURFACE, ec=col, lw=1.3), zorder=8)

    if MODE == "filter":
        lag_arrow(x_m, lvl_t, C_TECH, f"Tech today ({lvl_t:.1f}%) = the Mag 7 at launch  ·  {yrs_t:.1f} years", lvl_t, 12.0)
    lag_arrow(x_t, lvl_n, C_NON, f"Non-tech today ({lvl_n:.1f}%) = tech at launch  ·  {yrs_n:.1f} years", lvl_n, 12.0)
    if MODE == "filter":
        ax.text(QI["2024Q4"], 23.5, "Mag 7 plateau: ~16% since 2023", ha="center", fontsize=10, color=INK2, va="center")
    ax.text(len(Q) - 2.5, 0.06, "\"today\" = last\n4 quarters", ha="center", fontsize=9, color=MUTED, va="bottom",
            linespacing=1.15)
    ax.set_xlim(-0.6, len(Q) + 2.4)
    footer(fig, "Crossing = first quarter a series reaches the level and stays there 2 more quarters (log-linear "
                "interpolation); lag = crossing to the middle of the last four quarters. Descriptive, not a forecast.\n"
                + ("Mag 7 = 6 firms with sentence-comparable calls (Amazon excluded), from 2021 Q4. S&P 493: "
                 if MODE == "filter" else "Mag 7 not shown: the model was only run on the S&P 493 calls. S&P 493: ")
                + f"{N_CALLS:,} calls; unweighted mean of call-level core-AI share.")
    save(fig, "02_ripple")
    pd.DataFrame({"quarter": Q, "mag7": m.reindex(range(len(Q))).values if m is not None else np.nan,
                  "sp493_tech": t.values,
                  "sp493_nontech": n.values}).to_csv(DATA / "02_series.csv", index=False)
    with open(DATA / "02_lags.json", "w") as f:
        json.dump({"nontech_level_last4": lvl_n, "tech_reached_it_at_index": x_t, "lag_years_nontech_vs_tech": yrs_n,
                   "tech_level_last4": lvl_t, "mag7_reached_it_at_index": x_m, "lag_years_tech_vs_mag7": yrs_t,
                   "today_index": today, "quarters": Q}, f, indent=1)
    return yrs_n, yrs_t


# ======================================================================================= FIG 3: sector diffusion
def fig3_sectors():
    c = CALLS.assign(hit=CALLS.ai_core >= TH)
    p = c.groupby(["gics_sector", "qi"]).hit.mean().unstack() * 100
    nf = c.groupby("gics_sector").ticker.nunique()
    allnt = c[~c.tech].groupby("qi").hit.mean() * 100
    pre = c[c.post_chatgpt == 0].groupby("gics_sector").hit.mean() * 100
    order = p.iloc[:, -4:].mean(axis=1).sort_values(ascending=False).index.tolist()

    last4 = p.iloc[:, -4:].mean(axis=1)
    SUMMARY["sectors_last4_pct"] = {s: float(v) for s, v in last4.items()}
    SUMMARY["sectors_now_pct"] = {s: float(v) for s, v in p.iloc[:, -1].items()}
    nt = [s for s in order if s != TECH]
    title = ("Financials and Communication Services have nearly caught up with tech.\n"
             "Utilities and Materials have barely moved." if MODE == "filter" else
             f"By the model's count, {nt[0]} and {nt[1]} are closest to tech.\n"
             f"{nt[-1]} and {nt[-2]} have moved least.")
    fig = new_fig(13.333, 8.4)
    yb = header(fig, "Fig 3 · Diffusion by sector" + ("" if MODE == "filter" else ", by our model"), title,
                f"Share of a sector's firms whose call that quarter has ≥{TH} core-AI sentences, i.e. AI is a talking point, "
                f"not a passing mention.", top=0.965)
    gs = fig.add_gridspec(3, 4, left=0.05, right=0.985, bottom=0.105, top=yb - 0.06, wspace=0.13, hspace=0.5)
    for k, sec in enumerate(order):
        ax = fig.add_subplot(gs[k // 4, k % 4])
        col = C_TECH if sec == TECH else C_NON
        ax.axvline(LX, color=LAUNCH, lw=1.1, zorder=1)
        ax.axhline(50, color=BASE, lw=0.8, zorder=1)
        if sec != TECH:
            ax.plot(allnt.index, allnt.values, color=MUTED, lw=1.0, ls=(0, (2, 2)), zorder=2)
        y = p.loc[sec]
        ax.fill_between(y.index, 0, y.values, color=col, alpha=0.16, lw=0, zorder=2)
        ax.plot(y.index, y.values, color=col, lw=2.2, zorder=3)
        ax.scatter([y.index[-1]], [y.values[-1]], s=30, color=col, zorder=4, edgecolor=SURFACE, lw=1.2)
        ax.set_ylim(0, 104)
        ax.set_xlim(-0.5, len(Q) - 0.5)
        ax.set_yticks([0, 50, 100])
        ax.set_yticklabels(["0", "50%", "100%"] if k % 4 == 0 else [], fontsize=9)
        bottom_row = k + 4 >= len(order) + 1
        ax.set_xticks([0, QI["2023Q1"], QI["2025Q1"]] if bottom_row else [])
        ax.set_xticklabels(["2021", "2023", "2025"] if bottom_row else [], fontsize=9)
        ax.spines["left"].set_visible(False)
        ax.text(0, 1.1, sec, transform=ax.transAxes, fontsize=11.5, fontweight="bold", va="bottom")
        ax.text(1, 1.1, f"{nf[sec]} firms", transform=ax.transAxes, fontsize=9, color=MUTED, va="bottom", ha="right")
        ax.text(0.02, 0.97, f"{y.values[-1]:.0f}%", transform=ax.transAxes, fontsize=21, fontweight="bold",
                family=TITLE_FONT, va="top", color=INK)
        ax.text(0.02, 0.715, f"was {pre[sec]:.0f}% before ChatGPT", transform=ax.transAxes, fontsize=9, color=INK2,
                va="top", zorder=6, bbox=dict(boxstyle="square,pad=0.15", fc=SURFACE, ec="none", alpha=0.9))
        cross = [i for i in y.index if y[i] >= 50 and all(y[j] >= 50 for j in y.index if j >= i)]
        if cross:
            i0 = cross[0]
            ax.scatter([i0], [50], s=28, facecolor=SURFACE, edgecolor=INK, lw=1.4, zorder=5)
            late = i0 > len(Q) * 0.6
            if late:
                ax.text(0.02, 0.6, f"50%+ since {qlabel(Q[i0])}", transform=ax.transAxes, fontsize=9, color=INK,
                        fontweight="semibold", va="top", zorder=6,
                        bbox=dict(boxstyle="square,pad=0.15", fc=SURFACE, ec="none", alpha=0.9))
            else:
                ax.annotate(f"50%+ since {qlabel(Q[i0])}", (i0, 50), xytext=(7, -5), textcoords="offset points",
                            ha="left", va="top", fontsize=9, color=INK, fontweight="semibold", zorder=6)
    ax = fig.add_subplot(gs[2, 3])
    ax.set_axis_off()
    ax.text(0.04, 1.1, "How to read", fontsize=11.5, fontweight="bold", va="bottom", transform=ax.transAxes)
    ax.text(0.04, 0.97,
            f"Big number: share of the sector's firms with\n≥{TH} core-AI sentences on their {qlabel(Q[-1])} call.\n"
            "Dashed gray: all non-tech firms.\n"
            "Open dot: quarter the sector passed 50%\nand stayed there.   Red line: ChatGPT.",
            fontsize=9.5, color=INK2, va="top", transform=ax.transAxes, linespacing=1.45)
    footer(fig, "Panels sorted by the average of the last four quarters. One call per firm per quarter. Small sectors "
                "(Communication Services 17 firms, Energy 21, Materials 24) move in big steps.\n"
                f"Source: sp493/analysis_full/call_measures.csv ({N_CALLS:,} calls); GICS sectors from sp493/universe.csv.",
           y=0.014)
    save(fig, "03_sector_diffusion")
    out = p.copy()
    out.columns = Q
    out.insert(0, "firms", nf)
    out.to_csv(DATA / "03_pct_firms_with_3plus_core_ai.csv")


# ======================================================================================= FIG 4: sector -> topic map
def ribbon(ax, p0, p1, color, lw, alpha, z=2):
    (x0, y0), (x1, y1) = p0, p1
    dx = (x1 - x0) * 0.55
    path = MPath([(x0, y0), (x0 + dx, y0), (x1 - dx, y1), (x1, y1)],
                 [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4])
    ax.add_patch(PathPatch(path, fc="none", ec=color, lw=lw, alpha=alpha, zorder=z, capstyle="butt"))


def fig4_topic_map():
    names = MF.TOPIC_NAMES
    keep = [("machine learning", "Machine learning", "Machine learning"),
            ("LLMs / foundation models", "LLMs / foundation models", "LLMs / foundation models"),
            ("generative AI", "Generative AI", "Generative AI"),
            ("AI agents", "AI agents", "AI agents"),
            ("training & inference compute", "Training & inference compute", "Training & inference compute"),
            ("OpenAI / ChatGPT", "OpenAI / ChatGPT", "PRODUCT"),
            ("NVIDIA stack (Blackwell, Hopper, CUDA...)", "NVIDIA GPUs", "PRODUCT"),
            ("DeepSeek", "DeepSeek", "PRODUCT")]
    sectors = list(MF.SECTOR_TOPIC)
    post_units = {s: MF.SECTOR_TOPIC[s]["post"][0] for s in sectors}
    sectors.sort(key=lambda s: -post_units[s])
    MIN_SHARE, MIN_N = 2.0, 3

    fig = new_fig(13.333, 8.6)
    yb = header(fig, "Fig 4 · What \"AI\" means, sector by sector",
                "Outside tech, \"AI\" used to mean machine learning. Now it means\ngenerative AI and agents, and for "
                "data-center landlords, compute.",
                "Ribbon = the topic is at least 2% of that sector's core-AI sentences (3+ sentences); thicker = bigger "
                "share.", top=0.965)
    ax = fig.add_axes([0.0, 0.075, 1.0, yb - 0.11])
    ax.set_xlim(-1.86, 1.86)
    ax.set_ylim(-0.06, 1.1)
    ax.set_axis_off()
    ny, nt = len(sectors), len(keep)
    sy = {s: (ny - 1 - i) / (ny - 1) for i, s in enumerate(sectors)}
    ty, yy, gap = {}, 0.97, 0.07
    for i, (_, lab, kind) in enumerate(keep):
        if kind == "PRODUCT" and keep[i - 1][2] != "PRODUCT":
            yy -= gap
        ty[lab] = yy
        yy -= (0.94 - gap) / (nt - 1)
    PX, SX = 0.32, 1.0                         # topic ports at +-PX, sector nodes at +-SX
    SHORT_T = {"Training & inference compute": "compute", "LLMs / foundation models": "LLMs",
               "Machine learning": "machine learning", "Generative AI": "generative AI"}
    rows = []
    for side, per, ttl, sub in ((-1, "pre", "Before ChatGPT", "calls 2021 Q1 – 2022 Q3"),
                                (1, "post", "After ChatGPT", "calls 2022 Q4 – 2026 Q2")):
        tot_units = sum(MF.SECTOR_TOPIC[s][per][0] for s in sectors)
        ha = "right" if side < 0 else "left"
        ax.text(side * 0.66, 1.075, ttl, ha="center", fontsize=16, fontweight="bold", va="bottom", family=TITLE_FONT)
        ax.text(side * 0.66, 1.04, f"{sub}  ·  {tot_units:,} core-AI sentences", ha="center", fontsize=10,
                color=INK2, va="bottom")
        for s in sectors:
            arr = MF.SECTOR_TOPIC[s][per]
            units = arr[0]
            best = None
            for raw, lab, kind in keep:
                cnt = arr[names.index(raw) + 1]
                share = 100 * cnt / units if units else 0
                rows.append({"period": per, "sector": s, "topic": lab, "core_units": units, "topic_units": cnt,
                             "pct_of_core": round(share, 2)})
                if share >= MIN_SHARE and cnt >= MIN_N:
                    col = T_COL["PRODUCT"] if kind == "PRODUCT" else T_COL[lab]
                    ribbon(ax, (side * SX, sy[s]), (side * PX, ty[lab]), col, lw=min(0.8 + 0.5 * share, 22), alpha=0.55)
                if best is None or share > best[1]:
                    best = (lab, share)
            col = C_TECH if s == TECH else C_NON
            r = 30 + 300 * np.sqrt(units / max(post_units.values()))
            ax.scatter([side * SX], [sy[s]], s=r, color=col, zorder=6, edgecolor=SURFACE, lw=1.5)
            lx = side * (SX + 0.06)
            ax.text(lx, sy[s] + 0.008, s, ha=ha, va="bottom", fontsize=10.5, fontweight="semibold", color=INK)
            topl = f"top: {SHORT_T.get(best[0], best[0])} {best[1]:.0f}%" if best and best[1] > 0 else ""
            ax.text(lx, sy[s] - 0.006, f"{units:,} sentences · {topl}", ha=ha, va="top", fontsize=8.3, color=INK2)
    for raw, lab, kind in keep:
        col = T_COL["PRODUCT"] if kind == "PRODUCT" else T_COL[lab]
        mk = "s" if kind == "PRODUCT" else "o"
        ax.scatter([-PX, PX], [ty[lab]] * 2, s=40, marker=mk, color=col, zorder=7, edgecolor=SURFACE, lw=1.2)
        ax.text(0, ty[lab], lab, ha="center", va="center", fontsize=10.5, color=INK, fontweight="medium", zorder=8,
                bbox=dict(boxstyle="round,pad=0.3", fc=SURFACE, ec="none"))
    ax.text(0, ty["Machine learning"] + 0.05, "AI CONCEPTS", ha="center", fontsize=8.5, color=MUTED, fontweight="bold")
    ax.text(0, ty["OpenAI / ChatGPT"] + 0.05, "NAMED PRODUCTS", ha="center", fontsize=8.5, color=T_COL["PRODUCT"],
            fontweight="bold")
    footer(fig, "Counts: meeting_figures.py --recount-topics (core-AI sentences; topic patterns of analysis_calls/04_network.py). "
                "Circle size = core-AI sentences after ChatGPT. Pre-ChatGPT counts are small outside tech (13–480).\n"
                "Left out on purpose: Anthropic/Claude (also matches people named Claude: 15 pre-ChatGPT hits in Industrials), "
                "Copilot (aviation), AWS (\"Nova\", \"Alexa\").", y=0.014)
    save(fig, "04_sector_topic_map")
    pd.DataFrame(rows).to_csv(DATA / "04_sector_topic_shares.csv", index=False)


# ======================================================================================= FIG 5: vocabulary relay
def mag7_vocab():
    s = pd.read_csv(ROOT / "earnings_calls_canonical_extended/earnings_call_sentences.csv",
                    usecols=["calendar_year", "calendar_quarter", "text_verbatim", "core_terms"])
    s = s[s.core_terms.notna()].copy()
    s["qi"] = (s.calendar_year.astype(str) + "Q" + s.calendar_quarter.astype(str)).map(QI)
    rx = {t[0]: t[2] for t in MF.TOPICS}
    s["gen"] = s.text_verbatim.str.contains(rx["generative AI"], case=False, regex=True)
    s["ag"] = s.text_verbatim.str.contains(rx["AI agents"], case=False, regex=True)
    return s.groupby("qi").agg(core=("gen", "size"), gen=("gen", "sum"), ag=("ag", "sum"))


def crossing(gen, ag):
    idx = list(gen.index)
    for k, i in enumerate(idx):
        if ag[i] > gen[i] and all(ag[j] > gen[j] for j in idx[k:]):
            return i
    return None


def fig5_relay():
    tb = MF.TOPIC_BY_QUARTER
    sp = {g: pd.DataFrame({QI[q]: v[g] for q, v in tb.items()}, index=["core", "gen", "ag"]).T for g in ("tech", "nontech")}
    groups = [("Mag 7", mag7_vocab(), "last meeting's corpus, from 2021 Q4"),
              ("S&P 493 tech", sp["tech"], "72 firms"), ("S&P 493 non-tech", sp["nontech"], "415 firms")]
    fig = new_fig()
    yb = header(fig, "Fig 5 · The vocabulary relay",
                "\"Agents\" overtook \"generative AI\" at tech firms around New Year 2025.\n"
                "The rest of the market followed 2–3 quarters later.",
                "Share of core-AI sentences that use generative terms (generative, gen AI) vs agent terms "
                "(agentic, AI agents, agents).", top=0.965)
    legend_row(fig, 0.05, yb - 0.025, [("generative-AI vocabulary", C_GEN), ("agent vocabulary", C_AGENT)])
    fig.text(0.95, yb - 0.025, "Volume of AI talk takes years to spread (Fig 2). Vocabulary spreads in quarters.",
             fontsize=11, color=INK2, va="center", ha="right", style="italic")
    rows, cross_q = [], {}
    top = yb - 0.165
    for k, (lab, d, sub) in enumerate(groups):
        ax = fig.add_axes([0.05 + k * 0.315, 0.135, 0.285, top - 0.135])
        gen, ag = 100 * d.gen / d.core, 100 * d.ag / d.core
        ax.axvline(LX, color=LAUNCH, lw=1.3, zorder=1)
        hgrid(ax)
        ax.fill_between(gen.index, gen.values, ag.values, where=(ag.values > gen.values), interpolate=True,
                        color=C_AGENT, alpha=0.16, lw=0, zorder=2)
        ax.fill_between(gen.index, gen.values, ag.values, where=(ag.values <= gen.values), interpolate=True,
                        color=C_GEN, alpha=0.10, lw=0, zorder=2)
        ax.plot(gen.index, gen.values, color=C_GEN, lw=2.4, zorder=4)
        ax.plot(ag.index, ag.values, color=C_AGENT, lw=2.4, zorder=4)
        ax.set_ylim(0, 30)
        ax.set_yticks([0, 10, 20, 30])
        ax.set_yticklabels([f"{v}%" for v in [0, 10, 20, 30]] if k == 0 else [], fontsize=9.5)
        ax.set_xlim(-0.6, len(Q) - 0.4)
        ax.set_xticks([0, 4, 8, 12, 16, 20])
        ax.set_xticklabels(["2021", "2022", "2023", "2024", "2025", "2026"], fontsize=9.5)
        ax.spines["left"].set_visible(False)
        ax.text(0, 1.11, lab, transform=ax.transAxes, fontsize=14, fontweight="bold", family=TITLE_FONT, va="bottom")
        ax.text(0, 1.035, sub, transform=ax.transAxes, fontsize=9.5, color=INK2, va="bottom")
        if k == 0:
            ax.text(LX - 0.2, 0.985, "ChatGPT", transform=ax.get_xaxis_transform(), ha="right", va="top", fontsize=9.5,
                    color=LAUNCH, fontweight="semibold")
        pk = gen.idxmax()
        ax.annotate(f"generative\npeak {gen[pk]:.0f}%", (pk, gen[pk]), xytext=(-9, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=9.5, color=INK, fontweight="semibold", linespacing=1.1,
                    bbox=dict(boxstyle="square,pad=0.1", fc=SURFACE, ec="none", alpha=0.9))
        cx = crossing(gen, ag)
        cross_q[lab] = Q[cx] if cx is not None else None
        if cx is not None:
            ax.scatter([cx], [ag[cx]], s=80, facecolor=SURFACE, edgecolor=INK, lw=1.8, zorder=6)
            ax.annotate(f"agents pass\ngenerative\n{qlabel(Q[cx])}", (cx, ag[cx]), xytext=(len(Q) - 0.6, 20.5),
                        ha="right", va="bottom", fontsize=10.5, fontweight="bold", color=INK, linespacing=1.12,
                        arrowprops=dict(arrowstyle="-", color=INK, lw=1, shrinkB=7, shrinkA=2,
                                        connectionstyle="angle,angleA=0,angleB=90,rad=0"))
        for i in d.index:
            rows.append({"group": lab, "quarter": Q[i], "core_ai_units": int(d.core[i]), "generative_pct": round(gen[i], 2),
                         "agents_pct": round(ag[i], 2)})
    footer(fig, "Crossing = first quarter agent terms exceed generative terms and stay ahead. S&P 493 counts: "
                "meeting_figures.py --recount-topics (51,864 of 51,980 core-AI units). Mag 7: core-AI sentences in\n"
                "earnings_calls_canonical_extended (Amazon included, as in last meeting's Fig 4a). \"Agents\" can also "
                "match insurance or real-estate agents when the same sentence has a core-AI term.", y=0.014)
    save(fig, "05_vocabulary_relay")
    pd.DataFrame(rows).to_csv(DATA / "05_generative_vs_agents.csv", index=False)
    return cross_q


# ======================================================================================= FIG 6: who talks AI
def fig6_who():
    last4 = Q[-4:]
    d = CALLS[CALLS.q.isin(last4)].groupby(["ticker", "security", "gics_sector"]).core_pct.mean().reset_index()
    d["short"] = d.security.map(short_name)
    med = d.groupby("gics_sector").core_pct.median().sort_values(ascending=False)
    secs = med.index.tolist()
    m7 = np.mean([r["ai_core_share"] for r in BRIEF["by_quarter"] if r["group"] == "Mag 7" and r["quarter"] in last4])
    hi = 40.0 if MODE == "filter" else 60.0               # MODE: the model's top firm sits above 40%
    SUMMARY["who_median_pct"] = {s: float(v) for s, v in med.items()}
    SUMMARY["who_top_nontech"] = [(r.short, float(r.core_pct)) for _, r in
                                  d[d.gics_sector != TECH].nlargest(10, "core_pct").iterrows()]
    d.to_csv(DATA / "06_firm_share_last4q_all.csv", index=False)
    fig = new_fig(13.333, 8.6)
    yb = header(fig, "Fig 6 · Who is talking" + ("" if MODE == "filter" else ", by our model"),
                "Outside tech, the companies that talk most about AI sell data" if MODE == "filter" else
                "Outside tech, the same kinds of companies lead by the model's count",
                f"Each dot is one company: its core-AI share of call sentences, averaged over {qlabel(last4[0])} – "
                f"{qlabel(last4[-1])}. Black tick = sector median.")
    ax = fig.add_axes([0.19, 0.135, 0.5, yb - 0.17])
    ax.set_xscale("log")
    ax.set_xlim(0.012, hi)
    ax.set_ylim(len(secs) - 0.5, -0.6)
    ticks = [0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g}%" for t in ticks], fontsize=10)
    ax.minorticks_off()
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])
    ax.axvline(0.026, color=BASE, lw=0.8)
    ax.text(0.0175, -0.52, "none", ha="center", va="bottom", fontsize=9, color=MUTED)
    ax.set_xlabel("Core-AI sentences, % of the call (log scale)", fontsize=10.5)
    fig.canvas.draw()
    to_px = ax.transData.transform
    ypx = abs(to_px((1, 1))[1] - to_px((1, 0))[1])
    r_px = 3.4 * fig.dpi / 72
    max_off = 0.42 * ypx
    blend = mtrans.blended_transform_factory(ax.transAxes, ax.transData)
    pos = {}
    for yi, sec in enumerate(secs):
        g = d[d.gics_sector == sec].sort_values("core_pct")
        xv = np.where(g.core_pct.values > 0, np.clip(g.core_pct.values, 0.03, hi), 0.0175)
        placed, offs = [], []
        for xx in xv:
            px = to_px((xx, yi))[0]
            off = None
            for step in range(0, 80):
                cand = (step + 1) // 2 * (1 if step % 2 else -1) * r_px * 0.9
                if abs(cand) > max_off:
                    break
                if all((px - qx) ** 2 + (cand - qy) ** 2 >= (2 * r_px * 0.92) ** 2 for qx, qy in placed):
                    off = cand
                    break
            if off is None:                                   # no room left: deterministic jitter inside the band
                off = ((len(placed) * 37) % 100 / 100 - 0.5) * 2 * max_off
            placed.append((px, off))
            offs.append(off)
        ys = yi + np.array(offs) / ypx
        for (tk, xx, yy) in zip(g.ticker.values, xv, ys):
            pos[tk] = (xx, yy)
        col = C_TECH if sec == TECH else C_NON
        ax.scatter(xv, ys, s=26, color=col, alpha=0.88, edgecolor=SURFACE, lw=0.7, zorder=3)
        m = med[sec]
        ax.plot([m, m], [yi - 0.4, yi + 0.4], color=INK, lw=2.4, zorder=4, solid_capstyle="butt")
        ax.text(-0.015, yi - 0.1, sec, transform=blend, ha="right", va="center", fontsize=11, fontweight="semibold")
        ax.text(-0.015, yi + 0.2, f"{len(g)} firms · median {med[sec]:.2f}%", transform=blend, ha="right",
                va="center", fontsize=8.8, color=MUTED)
        top = g.sort_values("core_pct", ascending=False).head(3)
        for _, r in top.iterrows():
            xx, yy = pos[r.ticker]
            ax.scatter([xx], [yy], s=46, facecolor="none", edgecolor=INK, lw=1.1, zorder=5)
        names = "  ·  ".join(f"{r.short} {r.core_pct:.1f}%" for _, r in top.iterrows())
        ax.text(1.025, yi, names, transform=blend, ha="left", va="center", fontsize=9.6,
                color=INK if sec != TECH else INK2, fontweight="medium" if sec != TECH else "normal")
    ax.text(1.025, -0.62, "Top three in each sector (ringed)", transform=blend, ha="left", va="bottom", fontsize=10,
            color=INK2, fontweight="bold")
    for t in ("JPM",):                                       # from Jason's "Wall Street AI margin" list (Walmart is a top 3)
        r = d[d.ticker == t].iloc[0]
        xx, yy = pos[t]
        ax.scatter([xx], [yy], s=46, facecolor="none", edgecolor=INK2, lw=1.1, zorder=5)
        ax.annotate(f"{short_name(r.security)} {r.core_pct:.1f}%", (xx, yy), xytext=(-14, 13), textcoords="offset points",
                    ha="right", va="bottom", fontsize=9, color=INK2, zorder=6,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8, shrinkB=4),
                    bbox=dict(boxstyle="round,pad=0.15", fc=SURFACE, ec="none", alpha=0.9))
    if MODE == "filter":                                  # MODE: Mag 7 average is keyword-only, so model chart skips it
        ax.axvline(m7, color=C_MAG7, lw=1.4, zorder=2)
        ax.text(m7 * 0.93, len(secs) - 0.62, f"Mag 7\naverage\n{m7:.0f}%", fontsize=9.5, color=INK,
                fontweight="semibold", va="bottom", ha="right", linespacing=1.1)
        lead = ("Non-tech leaders: data and analytics (FactSet, Verisk, Moody's, S&P Global, MSCI, IQVIA), online travel "
                "(Booking, Airbnb, Expedia), data-center REITs (Equinix, Digital Realty). JPMorgan shown for reference.")
    else:
        top10 = ", ".join(n for n, _ in SUMMARY["who_top_nontech"][:8])
        lead = (f"Top non-tech firms by the model: {top10}. JPMorgan shown for reference. "
                "No Mag 7 line: the model was not run on the Mag 7 calls.")
    footer(fig, lead + "\nFirms with no core-AI sentence in the window sit in the 'none' column. "
                f"{len(d)} firms with a call in the window. Source: sp493/analysis_full/call_measures.csv.", y=0.014)
    save(fig, "06_who_talks_ai")
    d.sort_values("core_pct", ascending=False).to_csv(DATA / "06_firm_core_share_last4q.csv", index=False)


# ======================================================================================= FIG 7: sources
def fig7_sources(min_calls=10):
    c = CALLS[CALLS.src.isin(S_COL)]
    fig = new_fig()
    yb = header(fig, "Fig 7 · Is it the data?",
                "Same climb in every transcript source, so the rise is not a source switch",
                f"Mean core-AI share by quarter, computed separately for each transcript source (points with fewer than "
                f"{min_calls} calls hidden). Log scale.")
    ws = {r["subset"]: r for r in BRIEF["within_source"] if r["measure"] == "ai_core_share"}
    # MODE: recompute within-source before/after ratios from CALLS (filter mode: check against brief_numbers.json)
    mine = {}
    for tier in ("fool", "secondary", "official"):
        g = CALLS[CALLS.source_tier == tier].groupby("post_chatgpt").ai_core_share.mean()
        mine[tier] = {"ratio": float(g[1] / g[0])}
        if MODE == "filter":
            assert abs(mine[tier]["ratio"] - ws[tier]["ratio"]) < 0.01, (tier, mine[tier], ws[tier]["ratio"])
    ws = mine
    SUMMARY["within_source_ratio"] = {k: v["ratio"] for k, v in mine.items()}
    legend_row(fig, 0.06, yb - 0.025, list(S_COL.items()))
    fig.text(0.965, yb - 0.025, f"Before → after ChatGPT within one source: Fool ×{ws['fool']['ratio']:.0f}, "
             f"Quartr-based ×{ws['secondary']['ratio']:.0f}, official ×{ws['official']['ratio']:.0f}",
             color=INK2, fontsize=10.5, ha="right", va="center")
    rows = []
    top = yb - 0.135
    for k, (grp, ttl) in enumerate(((True, "S&P 493 tech"), (False, "S&P 493 non-tech"))):
        ax = fig.add_axes([0.065 + k * 0.475, 0.155, 0.42, top - 0.155])
        quarter_axis(ax, every=4, two_line=False, label_launch=(k == 0), fs=10)
        hgrid(ax)
        if MODE == "filter":
            if grp:
                log_pct_axis(ax, [0.2, 0.5, 1, 2, 5, 10], 0.15, 14)
            else:
                log_pct_axis(ax, [0.02, 0.05, 0.1, 0.2, 0.5, 1, 2], 0.012, 3)
        else:                                             # MODE: the model's shares run about 2-3x higher
            if grp:
                log_pct_axis(ax, [0.5, 1, 2, 5, 10, 20], 0.4, 30)
            else:
                log_pct_axis(ax, [0.05, 0.1, 0.2, 0.5, 1, 2, 5], 0.035, 6)
        d = c[c.tech == grp]
        for src, col in S_COL.items():
            g = d[d.src == src].groupby("qi").core_pct.agg(["mean", "size"])
            g = g[g["size"] >= min_calls].reindex(range(len(Q)))
            g.loc[g["mean"] <= 0, "mean"] = np.nan
            ax.plot(g.index, g["mean"], color=col, lw=2.3, zorder=4)
            ax.scatter(g.index, g["mean"], s=20, color=col, zorder=5, edgecolor=SURFACE, lw=1)
            for i, r in g.dropna(subset=["size"]).iterrows():
                rows.append({"group": ttl, "source": src, "quarter": Q[i], "calls": int(r["size"]),
                             "mean_core_pct": round(r["mean"], 4)})
        ax.text(0, 1.04, ttl, transform=ax.transAxes, fontsize=14, fontweight="bold", family=TITLE_FONT, va="bottom")
        if MODE != "filter":                              # MODE: the notes point at keyword values; skip them here
            continue
        if grp:
            ax.annotate("official tech transcripts reach\n10 calls a quarter only from 2025", (QI["2025Q2"], 7.0),
                        xytext=(QI["2024Q1"], 11.3), fontsize=9.5, color=INK2, ha="center", va="center",
                        linespacing=1.15, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8, shrinkB=4))
        else:
            ax.annotate("Fool coverage\nends in 2024", (QI["2024Q4"], 0.62), xytext=(QI["2023Q2"], 1.7),
                        fontsize=9.5, color=INK2, ha="center", linespacing=1.15,
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
            ax.annotate("the 2025 Q1 dip shows up\ninside one source too", (QI["2025Q1"], 0.37),
                        xytext=(QI["2024Q2"], 0.1), fontsize=9.5, color=INK2, ha="center", linespacing=1.15,
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    if MODE == "filter":
        footer(fig, "Quartr-based = MarketBeat, ROIC, stockanalysis.com and similar sites whose text traces back to Quartr. "
                    "The 45 machine transcripts of official audio are too few to plot. On 83 calls held by both Fool\nand a "
                    "Quartr site, core-AI share differs by 0.016 points on average (brief_numbers.json). Gaps = a quarter whose official "
                    "calls had no core-AI sentence (zero has no place on a log axis).", y=0.014)
    else:
        footer(fig, "Quartr-based = MarketBeat, ROIC, stockanalysis.com and similar sites whose text traces back to Quartr. "
                    "The 45 machine transcripts of official audio are too few to plot.\nSame calls and sources as the "
                    "keyword version; only the count of AI sentences changes. Source: " + CALL_SRC + ".",
               y=0.014)
    save(fig, "07_same_rise_every_source")
    pd.DataFrame(rows).to_csv(DATA / "07_core_share_by_source.csv", index=False)


if __name__ == "__main__":
    # MODE: Figs 4 (topic map) and 5 (vocabulary relay) need sentence-level model scores; not redrawn
    fig0_glance()
    print("buckets", fig1_waves().to_dict())
    print("lags (years)", fig2_ripple())
    fig3_sectors()
    fig6_who()
    fig7_sources()
    SUMMARY["n_calls"], SUMMARY["n_firms"] = int(N_CALLS), int(N_FIRMS)
    with open(DATA / "summary.json", "w") as f:
        json.dump(SUMMARY, f, indent=1)
