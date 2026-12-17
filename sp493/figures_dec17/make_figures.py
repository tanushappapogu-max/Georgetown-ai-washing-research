"""Charts for Prof. Schloetzer (Dec 17, 2026): what we found after pretraining and training our own model.

A short set in the same look as the Nov 18 and Dec 13 charts. Two are those charts redrawn; the rest are new.
  00_at_a_glance         the headline numbers
  01_our_model           pretraining (run 1's encoder, which v2 reuses) and how the v2 model checks against human codes
  02_two_waves           the Nov 18 heat map, redrawn with the v2 model (figures_dec12_compare/nov18_charts.py, MODE=v2)
  03_how_much_more       sentences per call, before vs after ChatGPT: all AI talk, upbeat about results, upbeat about plans
  04_proof_vs_promises   Dec 13 chart 06 (corrected for model errors)
  05_measures_agree      Dec 13 chart 08, now with the model's 95% ranges (more_findings.py) and tech / non-tech rows
Then all six in one PDF, SP493_figures_Dec17.pdf.

Inputs are numbers only, all in git (no transcript text):
  training_data_12.12/model_training/checkpoints/pretrain_log.csv   pretraining curve (Colab T4, Dec 11)
  sp493/model/results_v2/  call_scores.csv, eval_metrics.json, strict_tone.csv, corrected_estimates.csv,
                           tone_time.csv, more_findings.csv
  sp493/analysis_full/call_measures.csv, sp493/universe.csv          for the two-waves chart (as on Nov 18)

Usage (repo root):  python3 sp493/figures_dec17/make_figures.py
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data"
RES = ROOT / "sp493/model/results_v2"
PRETRAIN_LOG = ROOT / "training_data_12.12/model_training/checkpoints/pretrain_log.csv"
STAMP = "AI DIFFUSION PROJECT  ·  S&P 493  ·  OUR MODEL (V2)  ·  DEC 17, 2026"


def load(name, path, env=None):
    """Import one of the earlier chart scripts as a module (their main() does not run)."""
    os.environ.update(env or {})
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# The Dec 13 script brings the look (fonts, colors, header, footer) and charts 06 and 08's building blocks.
D13 = load("dec13", ROOT / "sp493/figures_dec13/make_figures.py")
D13.STAMP, D13.HERE, D13.DATA = STAMP, HERE, DATA
import matplotlib.pyplot as plt  # noqa: E402  (after D13 set the backend and style)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

INK, INK2, MUTED, GRID, BASE, SURFACE = D13.INK, D13.INK2, D13.MUTED, D13.GRID, D13.BASE, D13.SURFACE
C_AI, C_REAL, C_PLAN, C_TECH, C_NON, LAUNCH = D13.C_AI, D13.C_REAL, D13.C_PLAN, D13.C_TECH, D13.C_NON, D13.LAUNCH
C_AI_LIGHT = "#c5bdf0"                                      # the AI violet, lighter: "before" bars
header, footer, legend_row, hgrid, save = D13.header, D13.footer, D13.legend_row, D13.hgrid, D13.save
PERIODS = D13.PERIODS
NAMES = ["00_at_a_glance", "01_our_model", "02_two_waves", "03_how_much_more", "04_proof_vs_promises",
         "05_measures_agree"]


def mf():
    """more_findings.csv as {measure: (value, lo, hi)}."""
    t = pd.read_csv(RES / "more_findings.csv")
    return {r.measure: (r.value, r.ci_lo, r.ci_hi) for r in t.itertuples()}


def strict_row(period, measure="aspirational_of_positive"):
    s = pd.read_csv(RES / "strict_tone.csv")
    return s[(s.view == "human") & (s.period == period) & (s.firms == "all") & (s.measure == measure)].iloc[0]


# ---------------------------------------------------------------- 01 our model
def fig1_model():
    p = pd.read_csv(PRETRAIN_LOG)
    p.to_csv(DATA / "01_pretrain_curve.csv", index=False)
    m = json.load(open(RES / "eval_metrics.json"))
    s = pd.read_csv(RES / "strict_tone.csv")
    auc = {k: s[s.measure == f"AUC: {k}"].iloc[0] for k in
           ("P(planned or hypothetical), actuality head", "P(future), time head")}
    a = m["about_ai"]
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Our model  ·  pretrained, then trained on human codes",
               f"It picks out AI talk as well as the keyword filter (F1 {a['model']['f1']:.2f} vs "
               f"{a['keyword_core']['f1']:.2f}),\nand reads tone and plans-vs-results moderately well",
               "A 20.4M-parameter transformer with our own tokenizer, trained from scratch on S&P 493 calls, then "
               "taught on human-coded sentences.")
    # left: pretraining curve
    ax = fig.add_axes([0.065, 0.2, 0.36, y - 0.37])
    hgrid(ax)
    hours = p.seconds / 3600
    ax.plot(p.step / 1000, 100 * p.heldout_acc, color=C_AI, lw=2.4, zorder=3)
    ax.plot([p.step.iloc[-1] / 1000], [100 * p.heldout_acc.iloc[-1]], "o", color=C_AI, ms=8, mec=SURFACE, mew=2,
            zorder=4)
    ax.text(p.step.iloc[-1] / 1000, 100 * p.heldout_acc.iloc[-1] + 3, f"{100 * p.heldout_acc.iloc[-1]:.0f}%",
            ha="center", va="bottom", fontsize=12, fontweight="bold")
    ax.text(p.step.iloc[0] / 1000, 100 * p.heldout_acc.iloc[0] - 3, f"{100 * p.heldout_acc.iloc[0]:.0f}%",
            ha="center", va="top", fontsize=12, fontweight="bold", color=INK2)
    D13.pct_axis(ax, 0, 80, 20)
    ax.set_xlim(0, 42)
    ax.set_xlabel("Training steps (thousands)")
    fig.text(0.065, y - 0.04, "Step 1 · Pretraining", fontsize=13, fontweight="bold", va="top")
    fig.text(0.065, y - 0.085, "Share of hidden words it guesses exactly, on\ncall text it never trained on "
             "(16,000-word vocabulary)",
             fontsize=11, color=INK2, va="top", linespacing=1.35)
    # right: training stages and the scorecard
    x0 = 0.48
    fig.text(x0, y - 0.04, "Steps 2 and 3 · Training on labels", fontsize=13, fontweight="bold", va="top")
    fig.text(x0, y - 0.085, "First on sentences labeled by word rules, then on 1,063 coded by hand (your 888\n"
             "and our 175-sentence tone sample), in five folds, so every check below is on\nsentences the model "
             "did not train on.", fontsize=11, color=INK2, va="top", linespacing=1.35)
    fig.text(x0, y - 0.2, "How it checks against human codes", fontsize=13, fontweight="bold", va="top")
    f1lo, f1hi = a["model_f1_ci"]
    dlo, dhi = a["f1_difference_ci"]
    dlo_s = "just under 0" if -0.005 < dlo < 0 else f"{dlo:+.2f}"
    ah = auc["P(planned or hypothetical), actuality head"]
    rows = [("About AI or not", f"F1 {a['model']['f1']:.2f}",
             f"95% {f1lo:.2f} to {f1hi:.2f}, on your {a['n']} coded sentences. Keyword filter:\n"
             f"{a['keyword_core']['f1']:.2f}, no clear difference (+{a['f1_difference']:.2f}; 95% {dlo_s} to "
             f"+{dhi:.2f})."),
            ("Tone: upbeat, neutral or downbeat", f"kappa {m['tone']['kappa']:.2f}",
             f"Moderate agreement on {m['tone']['n']} sentences. Read changes more than\nlevels; charts 04 and 05 "
             "correct for its errors."),
            ("Already done, planned or possible", f"kappa {m['actuality']['kappa']:.2f}",
             f"Moderate agreement on {m['actuality']['n']} sentences. Same caution."),
            ("Your aims vs results", f"AUC {ah.value:.2f}",
             "On your upbeat AI sentences, it ranks the ones your strict rule\n"
             f"calls aims above the rest (95% {ah.ci_lo:.2f} to {ah.ci_hi:.2f}; 0.50 = chance).")]
    yy = y - 0.255
    for lab, val, note in rows:
        fig.add_artist(plt.Line2D([x0, 0.965], [yy + 0.016, yy + 0.016], color=GRID, lw=0.8))
        fig.text(x0, yy, val, fontsize=15, fontweight="bold", va="top")
        fig.text(x0 + 0.1, yy, lab, fontsize=11.5, fontweight="semibold", va="top")
        fig.text(x0 + 0.1, yy - 0.032, note, fontsize=10, color=INK2, va="top", linespacing=1.3)
        yy -= 0.064 + 0.024 * (note.count("\n") + 1)                 # rows fit their notes
    footer(fig, f"Pretraining: all 5.17M sentences of the S&P 493 calls, each with its neighbors, {int(p.step.iloc[-1]):,} steps, "
                f"{hours.iloc[-1]:.1f} hours on a Colab T4 (Dec 11). The v2 model (Dec 13) reuses this pretrained "
                "encoder and adds a future / present / past head\n(word rules only so far; AUC "
                f"{auc['P(future), time head'].value:.2f} on your aims vs results). Kappa = Cohen's kappa (0 = chance, 1 = "
                "perfect). Sources: training_data_12.12/model_training/checkpoints/pretrain_log.csv,\n"
                "sp493/model/results_v2/eval_metrics.json, strict_tone.csv.")
    save(fig, "01_our_model")


# ---------------------------------------------------------------- 02 two waves (the Nov 18 chart, v2 model)
def fig2_waves():
    n18 = load("nov18", ROOT / "sp493/figures_dec12_compare/nov18_charts.py", {"MODE": "v2", "OUT": str(HERE)})
    n18.MODEL_WORDS += [("FIG 1 · ", ""), ("(Fig 7)", "(Nov 18 Fig 7)")]
    orig = n18.save
    n18.save = lambda fig, name: orig(fig, "02_two_waves")
    nb = n18.fig1_waves()
    for a in ("01_firm_onsets.csv", "01_onsets_by_quarter.csv"):
        (DATA / a).replace(DATA / a.replace("01_", "02_"))
    return {k: int(v) for k, v in nb.items()}


# ---------------------------------------------------------------- 03 how much more
def fig3_counts():
    f = mf()
    rows = [("All AI talk", "AI sentences per call", C_AI),
            ("Upbeat AI talk about\nthings already done", "upbeat, about things done per call", C_REAL),
            ("Upbeat AI talk\nabout plans", "upbeat, about plans per call", C_PLAN)]
    vals = [(lab, f[f"{k}, before"][0], f[f"{k}, after"][0], col) for lab, k, col in rows]
    pd.DataFrame([(r[0].replace("\n", " "), r[1], r[2]) for r in vals],
                 columns=["measure", "per_call_before", "per_call_after"]).round(3).to_csv(
        DATA / "03_per_call.csv", index=False)
    firms = (f["firms with any call holding 1+ upbeat AI promise sentence, before"][0],
             f["firms with any call holding 1+ upbeat AI promise sentence, after"][0])
    top10 = f["share of upbeat AI promise sentences after ChatGPT from the top 10% of firms"][0]
    top20 = f["share from the top 20 firms"][0]
    ai, plan = vals[0], vals[2]
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "How much more  ·  sentences per call",
               f"After ChatGPT, the average call has {ai[2] / ai[1]:.0f}× the AI talk, and {plan[2] / plan[1]:.0f}× "
               "the upbeat AI promises",
               "Average sentences per call, before vs after ChatGPT. Shares can stay flat while the amount explodes.")
    legend_row(fig, 0.07, y - 0.03, [("Before ChatGPT", C_AI_LIGHT), ("After ChatGPT", C_AI)])
    ax = fig.add_axes([0.07, 0.17, 0.58, y - 0.27])
    hgrid(ax)
    w = 0.34
    top = 2 * np.ceil(max(v[2] for v in vals) / 2 + 0.6)
    for i, (lab, b, a, col) in enumerate(vals):
        ax.bar(i - w / 2 - 0.01, b, w, color=C_AI_LIGHT, zorder=3)
        ax.bar(i + w / 2 + 0.01, a, w, color=C_AI, zorder=3)
        ax.text(i - w / 2 - 0.01, b + 0.15, f"{b:.1f}", ha="center", va="bottom", fontsize=12, color=INK2,
                fontweight="semibold")
        ax.text(i + w / 2 + 0.01, a + 0.15, f"{a:.1f}", ha="center", va="bottom", fontsize=12,
                fontweight="semibold")
        ax.text(i, a + 1.1, f"{a / b:.1f}×", ha="center", va="bottom", fontsize=16, fontweight="bold")
    ax.set_ylim(0, top)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels([v[0] for v in vals], fontsize=12)
    ax.set_xlim(-0.6, len(vals) - 0.4)
    ax.set_ylabel("Sentences per call")
    fig.text(0.70, y - 0.12, "More firms, too", fontsize=13, fontweight="bold", va="top")
    fig.text(0.70, y - 0.17, f"{firms[0]:.0f} firms made an upbeat AI\npromise on some call before ChatGPT;"
             f"\n{firms[1]:.0f} after.", fontsize=12, color=INK2, va="top", linespacing=1.4)
    fig.text(0.70, y - 0.34, "But a few firms carry it", fontsize=13, fontweight="bold", va="top")
    fig.text(0.70, y - 0.39, f"After ChatGPT, the top 10% of firms make\n{100 * top10:.0f}% of the upbeat AI "
             f"promises; the\ntop 20 firms alone make {100 * top20:.0f}%.", fontsize=12, color=INK2, va="top",
             linespacing=1.4)
    footer(fig, "Raw model counts on all 10,490 calls (not corrected for model errors): AI = the model's P(about AI) "
                "≥ 0.5; each AI sentence counts P(upbeat) × P(done) or P(upbeat) × P(planned or\nhypothetical). "
                "Before = 2021 to 2022Q3 calls, after = 2022Q4 to 2026Q2. Source: sp493/model/results_v2/"
                "more_findings.csv (more_findings.py, sections 5 and 6).")
    save(fig, "03_how_much_more")


# ---------------------------------------------------------------- 05 three measures agree, now with ranges
def fig5_measures(E):
    f = mf()
    tt = pd.read_csv(RES / "tone_time.csv")
    co = {p: tt[(tt.view == "coders") & (tt.group == p) & (tt.subject == "positive")
                & (tt.measure == "planned_or_hypothetical_share")].iloc[0] for p in PERIODS}
    js = {p: strict_row(p) for p in PERIODS}
    early = strict_row("after, early (to 2024Q3)")
    pc = lambda r: (100 * r.ci_lo, 100 * r.ci_hi)                          # noqa: E731

    def model(g):
        b, a = f[f"promise share of upbeat AI talk, {g}, before ChatGPT"], f[
            f"promise share of upbeat AI talk, {g}, after ChatGPT"]
        return 100 * b[0], 100 * a[0], (100 * b[1], 100 * b[2]), (100 * a[1], 100 * a[2])
    n_co, n_js = sum(int(co[p].n) for p in PERIODS), sum(int(js[p].n_positive) for p in PERIODS)
    rows = [(f"Our hand codes\nno model, {n_co} upbeat AI sentences", 100 * co[PERIODS[0]].value,
             100 * co[PERIODS[1]].value, pc(co[PERIODS[0]]), pc(co[PERIODS[1]])),
            ("The model, corrected\nall firms, every call", *model("all")),
            ("The model, corrected\ntech firms", *model("tech")),
            ("The model, corrected\nnon-tech firms", *model("non-tech")),
            (f"Your strict codes\nno model, {n_js} upbeat AI sentences", 100 * js[PERIODS[0]].value,
             100 * js[PERIODS[1]].value, pc(js[PERIODS[0]]), pc(js[PERIODS[1]]))]
    pd.DataFrame([(r[0].replace("\n", ", "), r[1], r[2], *r[3], *r[4]) for r in rows],
                 columns=["measure", "before_pct", "after_pct", "before_lo", "before_hi", "after_lo",
                          "after_hi"]).round(2).to_csv(DATA / "05_measures_agree.csv", index=False)
    rose = f["share of draws where it rose, all"][0]
    ch = f["change after ChatGPT, all"]
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Every measure  ·  same direction",
               "Every measure points the same way: after ChatGPT, more of the\nupbeat AI talk is about promises",
               "Share of upbeat AI talk about plans or aims rather than results. Dots: estimate; thin lines: 95% range. "
               "None is significant yet.")
    legend_row(fig, 0.27, y - 0.03, [("Before ChatGPT", MUTED), ("After ChatGPT", C_PLAN)])
    ax = fig.add_axes([0.27, 0.2, 0.62, y - 0.29])
    D13.dumbbell(ax, rows, xmax=100)
    footer(fig, f"All firms, corrected: +{100 * ch[0]:.0f} pts (95% {100 * ch[1]:.0f} to +{100 * ch[2]:.0f}); it "
                f"rose in {100 * rose:.0f}% of 2,000 bootstrap draws. Your right-after period alone (2022Q4 to 2024Q3): "
                f"{100 * early.value:.0f}%. Levels differ because the rules differ:\nyour strict rule counts any aim "
                "as not a result; ours counts only planned or hypothetical. The model is corrected with our hand "
                "codes, so those rows share data; your codes are a\nseparate sample. Sources: sp493/model/results_v2/"
                "more_findings.csv, tone_time.csv, strict_tone.csv.")
    save(fig, "05_measures_agree")


# ---------------------------------------------------------------- 00 at a glance
def fig0_glance(E, nb):
    f = mf()
    m = json.load(open(RES / "eval_metrics.json"))["about_ai"]
    ai_b, ai_a = f["AI sentences per call, before"][0], f["AI sentences per call, after"][0]
    pb, pa = (f[f"promise share of upbeat AI talk, all, {p}"][0] for p in ("before ChatGPT", "after ChatGPT"))
    ch = f["change after ChatGPT, all"]
    js = [strict_row(p).value for p in ("before ChatGPT", "after, early (to 2024Q3)", "after, late (2024Q4 on)")]
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "What we found  ·  at a glance",
               f"After ChatGPT, AI talk grew {ai_a / ai_b:.0f}-fold, and more of the upbeat part\nwas promises "
               "rather than results",
               "Our own model on all 10,490 S&P 493 calls (2021 to 2026), checked against your codes and ours.")
    tiles = [(f"{ai_a / ai_b:.1f}×", "AI sentences per call\nafter ChatGPT",
              f"{ai_b:.1f} before, {ai_a:.1f} after. Wave 2\n(2025–26) brought in {nb.get('w2', 0)} firms,\n"
              f"more than wave 1 ({nb.get('w1', 0)})"),
             (f"{m['model']['f1']:.2f}", "F1 of our model on your\nabout-AI codes",
              f"keyword filter {m['keyword_core']['f1']:.2f}: as good,\nno clear difference. Tone and\n"
              "plans-vs-results: moderate"),
             (f"{100 * pb:.0f}% to {100 * pa:.0f}%", "of upbeat AI talk was\nabout plans (corrected)",
              f"+{100 * ch[0]:.0f} pts, 95% {100 * ch[1]:.0f} to +{100 * ch[2]:.0f}.\nSame direction in our hand "
              "codes;\nnot significant yet"),
             (f"{100 * js[1]:.0f}%", "of your upbeat AI codes were\naims right after ChatGPT",
              f"{100 * js[0]:.0f}% before, {100 * js[2]:.0f}% from 2024Q4 on.\nFew sentences, wide ranges")]
    w, gap, top = 0.215, 0.025, y - 0.05
    bottom = top - 0.52
    for k, (big, mid, small) in enumerate(tiles):
        x = 0.035 + k * (w + gap)
        fig.patches.append(D13.Rectangle((x, bottom), w, top - bottom, transform=fig.transFigure, fc="#f3f2ee",
                                         ec="none"))
        fig.text(x + 0.016, top - 0.035, big, fontsize=30 if len(big) > 6 else 40, fontweight="bold", va="top")
        fig.text(x + 0.016, top - 0.19, mid, fontsize=12.5, fontweight="semibold", va="top", linespacing=1.3)
        fig.text(x + 0.016, top - 0.335, small, fontsize=10.5, color=INK2, va="top", linespacing=1.35)
    footer(fig, "Charts: 01 the model and its checks, 02 who started talking about AI and when, 03 how much more, "
                "04 results vs promises, 05 every measure side by side. Corrected = the model's shares\nadjusted for "
                "its errors with our hand codes (design-based, Egami et al. 2023). Raw counts (tile 1) are not "
                "corrected. Sources: sp493/model/results_v2/.")
    save(fig, "00_at_a_glance")


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    E = D13.corrected()
    nb = fig2_waves()
    fig1_model()
    fig3_counts()
    orig = D13.save
    D13.save = lambda fig, name: orig(fig, "04_proof_vs_promises")
    D13.fig6_proof_vs_promises(E)
    D13.save = orig
    (DATA / "06_proof_vs_promises.csv").replace(DATA / "04_proof_vs_promises.csv")
    fig5_measures(E)
    fig0_glance(E, nb)
    with PdfPages(HERE / "SP493_figures_Dec17.pdf") as pdf:
        for n in NAMES:
            img = plt.imread(HERE / f"{n}.png")
            h, w = img.shape[:2]
            fig = plt.figure(figsize=(w / 200, h / 200))
            fig.add_axes([0, 0, 1, 1]).imshow(img)
            fig.axes[0].set_axis_off()
            pdf.savefig(fig, dpi=200)
            plt.close(fig)
    print("wrote SP493_figures_Dec17.pdf")


if __name__ == "__main__":
    sys.exit(main())
