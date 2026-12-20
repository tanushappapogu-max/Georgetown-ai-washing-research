"""Charts for Prof. Schloetzer (Dec 20, 2026): the AI washing evidence, how AI talk spread across sectors, and how
our trained model does against the rule-based review it replaced.

Same look as the Dec 13 and Dec 17 charts.
  01_talk_vs_substance   AI talk per call before vs after ChatGPT; promises grew faster than results (Dec 17 chart 03)
  02_same_firms_shift    the same 200 firms, before vs after: 3 in 4 moved their upbeat AI talk toward promises
  03_every_measure       every measure shows the shift toward promises (Dec 17 chart 05)
  04_sector_diffusion    share of each sector's calls where AI is a talking point, quarter by quarter
  05_rules_vs_trained    rule-based review (keyword filter, word rules) vs our model after training, against hand codes
Then all five in one PDF, SP493_figures_Dec20.pdf.

Inputs are numbers only (no transcript text):
  in git      sp493/model/results_v2/  call_scores.csv, more_findings.csv, eval_metrics.json, tone_time.csv,
              strict_tone.csv, corrected_estimates.csv
  local only  sp493/model/out/v2/human_labels/oof_predictions.csv and out/v2/weak_labels/{tone,actuality}.npy,
              for chart 05's rules-vs-model scores on tone and done-vs-planned (git-ignored model outputs)

Usage (repo root):  python3 sp493/figures_dec20/make_figures.py
"""
import csv
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data"
RES = ROOT / "sp493/model/results_v2"
OUT = ROOT / "sp493/model/out/v2"
STAMP = "AI DIFFUSION PROJECT  ·  S&P 493  ·  OUR MODEL (V2)  ·  DEC 20, 2026"
TALKING_POINT = 5            # AI sentences in a call for AI to count as a talking point (as in Dec 17 chart 02)
SEED, REPS = 20261217, 2000


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Dec 17 brings the Dec 13 look (fonts, colors, header, footer) and two of its charts; more_findings.py the per-firm
# promise shares, computed exactly as in more_findings.md section 3.
D17 = load("dec17", ROOT / "sp493/figures_dec17/make_figures.py")
D13 = D17.D13
D13.STAMP, D13.HERE, D13.DATA = STAMP, HERE, DATA
D17.DATA = DATA
MF = load("more_findings", ROOT / "sp493/model/more_findings.py")
import matplotlib.pyplot as plt  # noqa: E402  (after D13 set the backend and style)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402

INK, INK2, MUTED, GRID, BASE, SURFACE = D13.INK, D13.INK2, D13.MUTED, D13.GRID, D13.BASE, D13.SURFACE
C_AI, C_PLAN, LAUNCH = D13.C_AI, D13.C_PLAN, D13.LAUNCH
C_RULES = "#a9a7a0"                                         # rule-based review: warm gray; trained model: AI violet
header, footer, legend_row, save, sgn = D13.header, D13.footer, D13.legend_row, D13.save, D13.sgn
NAMES = ["01_talk_vs_substance", "02_same_firms_shift", "03_every_measure", "04_sector_diffusion",
         "05_rules_vs_trained"]


def rename(old, new):
    (HERE / f"{old}.png").replace(HERE / f"{new}.png")


def rng_txt(lo, hi):
    """95% range for a difference, never "-0.00"."""
    lo_s = "just under 0" if lo < 0 and round(lo, 2) == 0 else sgn(lo)
    return f"{lo_s} to {sgn(hi)}"


# ---------------------------------------------------------------- 02 same firms
def fig2_same_firms():
    pre, post, w = MF.within_firm(MF.calls())
    d = 100 * (post - pre)
    avg = float(np.average(d, weights=w))
    rng = np.random.default_rng(MF.SEED)
    boots = [np.average(d.values[i], weights=w.values[i]) for i in
             (rng.integers(0, len(d), len(d)) for _ in range(MF.DRAWS))]
    lo, hi = np.quantile(boots, [0.025, 0.975])
    rose = float((d > 0).mean())
    edges = np.arange(-35, 56, 5)
    counts, _ = np.histogram(d.clip(edges[0], edges[-1] - 1e-9), bins=edges)
    pd.DataFrame({"change_from_pts": edges[:-1], "change_to_pts": edges[1:], "firms": counts}).to_csv(
        DATA / "02_same_firms_shift.csv", index=False)
    pd.DataFrame([("firms", len(d)), ("share whose promise share rose", round(rose, 4)),
                  ("weighted average change, pts", round(avg, 2)), ("95% lo", round(lo, 2)), ("95% hi", round(hi, 2))],
                 columns=["measure", "value"]).to_csv(DATA / "02_same_firms_summary.csv", index=False)

    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "AI washing  ·  the same firms, before vs after",
               f"The same firms tilted toward promises: {round(4 * rose)} in 4 now spend more\nof their upbeat AI talk "
               "on plans than they did before ChatGPT",
               f"{len(d)} firms with upbeat AI talk both before and after ChatGPT. Each bar: how many firms moved their "
               "promise share by that much.")
    legend_row(fig, 0.08, y - 0.03, [("Shifted toward results", C_RULES), ("Shifted toward promises", C_PLAN)])
    ax = fig.add_axes([0.08, 0.2, 0.62, y - 0.3])
    mids = (edges[:-1] + edges[1:]) / 2
    ax.bar(mids, counts, width=4.4, color=[C_PLAN if m > 0 else C_RULES for m in mids], zorder=2)
    for m, n in zip(mids, counts):
        if n:
            ax.text(m, n + 0.6, str(n), ha="center", va="bottom", fontsize=10.5, color=INK2)
    ax.axvline(0, color=INK, lw=1.4, zorder=3)
    ax.text(-0.8, counts.max() * 1.12, "no change", fontsize=10.5, color=INK2, va="top", ha="right")
    ax.set_xticks(np.arange(-30, 51, 10))
    ax.set_xticklabels([f"{v:+d}" if v else "0" for v in range(-30, 51, 10)])
    ax.set_xlabel("Change in the firm's promise share after ChatGPT (percentage points)", fontsize=11.5, labelpad=8)
    ax.set_ylabel("Firms", fontsize=11.5)
    ax.set_ylim(0, counts.max() * 1.15)
    D13.hgrid(ax)
    x0 = 0.76
    fig.text(x0, y - 0.07, f"{100 * rose:.0f}%", fontsize=46, fontweight="bold", color=C_PLAN, va="top")
    fig.text(x0, y - 0.2, f"of these {len(d)} firms shifted\ntoward promises", fontsize=13.5, color=INK, va="top",
             linespacing=1.35)
    fig.text(x0, y - 0.34, f"{avg:+.1f} pts", fontsize=34, fontweight="bold", color=INK, va="top")
    fig.text(x0, y - 0.44, f"average shift, weighted by how\nmuch upbeat AI talk each firm has\n(95% range {lo:+.1f} to "
                           f"{hi:+.1f} pts)", fontsize=12.5, color=INK2, va="top", linespacing=1.35)
    footer(fig, "Promise share = share of a firm's upbeat AI talk about plans (planned or hypothetical) rather than "
                "results. Firms with 3+ upbeat AI sentences both before and after ChatGPT. Raw model scores, not "
                "corrected\nfor model errors; the range resamples firms and leaves model error out, so it is narrower "
                "than a full range would be. Because each firm is compared with itself, a model that over- or "
                "under-calls\npromises the same way in both periods cancels out. Bars at the edges include firms "
                "beyond them. Source: sp493/model/more_findings.py (section 3), results_v2/call_scores.csv.")
    save(fig, "02_same_firms_shift")


# ---------------------------------------------------------------- 04 sector diffusion
def fig4_sectors():
    c = pd.read_csv(RES / "call_scores.csv")
    c["tp"] = c.ai_sentences >= TALKING_POINT
    c["q"] = c.calendar_year.astype(str) + "Q" + c.calendar_quarter.astype(str)
    qs = sorted(c.q.unique())
    by = c.groupby(["sector", "q"]).tp.mean().unstack()[qs]
    pp = c.groupby(["sector", "post_chatgpt"]).tp.mean().unstack()
    firms = c.groupby("sector").ticker.nunique()
    order = pp[1].sort_values(ascending=False).index.tolist()
    allq = c.groupby("q").tp.mean()[qs]
    allpp = c.groupby("post_chatgpt").tp.mean()
    grid = np.vstack([allq.values] + [by.loc[s].values for s in order])
    labels = [f"All S&P 493 ({c.ticker.nunique()} firms)"] + [f"{s} ({firms[s]})" for s in order]
    before = [allpp[0]] + [pp.loc[s, 0] for s in order]
    after = [allpp[1]] + [pp.loc[s, 1] for s in order]
    out = pd.DataFrame(100 * grid, index=[lab.rsplit(" (", 1)[0] for lab in labels], columns=qs).round(1)
    out.insert(0, "after_pct", np.round(100 * np.array(after), 1))
    out.insert(0, "before_pct", np.round(100 * np.array(before), 1))
    out.to_csv(DATA / "04_sector_diffusion.csv")

    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "AI diffusion  ·  by sector",
               "Before ChatGPT, AI was a talking point mainly in tech;\nafter, it spread into every sector",
               f"Share of each sector's calls in which AI is a talking point ({TALKING_POINT}+ AI sentences), quarter by "
               "quarter. Darker = more of the sector's calls.")
    ax = fig.add_axes([0.25, 0.2, 0.56, y - 0.3])
    cmap = LinearSegmentedColormap.from_list("ai", ["#f4f2fd", "#c5bdf0", C_AI, "#2b1f86"])
    n = len(labels)
    ax.pcolormesh(np.arange(len(qs) + 1), np.arange(n + 1), grid[::-1], cmap=cmap, vmin=0, vmax=1,
                  edgecolors=SURFACE, linewidth=1.6)
    ax.set_yticks(np.arange(n) + 0.5)
    ax.set_yticklabels(labels[::-1], fontsize=11)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.axhline(n - 1, color=SURFACE, lw=5)
    yrs = [i for i, q in enumerate(qs) if q.endswith("Q1")]
    ax.set_xticks([i + 0.5 for i in yrs])
    ax.set_xticklabels([qs[i][:4] for i in yrs], fontsize=11)
    ax.tick_params(axis="x", length=0)
    k = qs.index("2022Q4")
    ax.axvline(k, color=LAUNCH, lw=2.2, zorder=3)
    ax.text(k, n + 0.15, "ChatGPT", color=LAUNCH, fontsize=11, fontweight="bold", ha="center", va="bottom")
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_xlim(0, len(qs))
    ax.set_ylim(0, n)
    # before / after columns
    bx, axx = 0.845, 0.915
    for x, t in ((bx, "BEFORE"), (axx, "AFTER")):
        fig.text(x, ax.get_position().y1 + 0.012, t, fontsize=9.5, fontweight="semibold", color=MUTED, ha="center")
    pos = ax.get_position()
    for i in range(n):
        yy = pos.y1 - (i + 0.5) * pos.height / n
        w = "bold" if i == 0 else "normal"
        fig.text(bx, yy, f"{100 * before[i]:.0f}%", fontsize=12, color=INK2, ha="center", va="center", fontweight=w)
        fig.text(axx, yy, f"{100 * after[i]:.0f}%", fontsize=12, color=INK, ha="center", va="center",
                 fontweight="bold")
    # color key
    kx, ky, kw = 0.25, 0.125, 0.16
    key = fig.add_axes([kx, ky, kw, 0.018])
    key.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=cmap, extent=(0, 1, 0, 1))
    key.set_yticks([])
    key.set_xticks([0, 0.5, 1])
    key.set_xticklabels(["0%", "50%", "100%"], fontsize=9.5)
    fig.text(kx + kw + 0.012, ky + 0.009, "of the sector's calls with AI as a talking point", fontsize=9.5, color=INK2, va="center")
    for s in key.spines.values():
        s.set_visible(False)
    footer(fig, f"Our model's AI sentence counts on all {len(c):,} calls, 2021Q1 to 2026Q2 (raw, not corrected); the "
                f"{TALKING_POINT}+ bar is the one the Dec 17 two-waves chart uses. Before = 2021Q1 to 2022Q3, after = "
                "2022Q4 on; sectors\nare GICS (sp493/universe.csv), with each sector's firm count, sorted by the after "
                "share. Source: sp493/model/results_v2/call_scores.csv.", y=0.015)
    save(fig, "04_sector_diffusion")


# ---------------------------------------------------------------- 05 rules vs trained
def rules_vs_model(head, cats):
    """Rules and model against the hand codes, on the sentences the rules can label (paired)."""
    weak = np.load(OUT / f"weak_labels/{head}.npy", mmap_mode="r")
    with open(OUT / "human_labels/oof_predictions.csv", encoding="utf-8", newline="") as f:
        lab = [r for r in csv.DictReader(f) if r[f"{head}_label"] in cats]
    y = np.array([cats.index(r[f"{head}_label"]) for r in lab])
    p = np.array([np.argmax([float(r[f"p_{head}_{c}"]) for c in cats]) for r in lab])
    wl = np.array([int(weak[int(r["row"])]) for r in lab])
    has = wl >= 0
    f1 = lambda a, b: f1_score(a, b, average="macro", labels=[0, 1, 2], zero_division=0)   # noqa: E731
    yc, pc, wc = y[has], p[has], wl[has]
    rng = np.random.default_rng(SEED)
    d = [f1(yc[i], pc[i]) - f1(yc[i], wc[i]) for i in (rng.integers(0, len(yc), len(yc)) for _ in range(REPS))]
    return dict(n=len(y), covered=int(has.sum()), rules=f1(yc, wc), model=f1(yc, pc), model_all=f1(y, p),
                diff=f1(yc, pc) - f1(yc, wc), lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5))


def fig5_rules():
    m = json.load(open(RES / "eval_metrics.json"))["about_ai"]
    a = dict(n=m["n"], covered=m["n"], rules=m["keyword_core"]["f1"], model=m["model"]["f1"],
             diff=m["f1_difference"], lo=m["f1_difference_ci"][0], hi=m["f1_difference_ci"][1])
    t = rules_vs_model("tone", ["positive", "neutral", "negative"])
    r = rules_vs_model("actuality", ["realized", "planned", "hypothetical"])
    rows = [("Is the sentence\nabout AI?", "keyword filter", a), ("Tone: upbeat,\nneutral or negative", "word rules", t),
            ("Done, planned or\nhypothetical?", "word rules", r)]
    pd.DataFrame([(lab.replace("\n", " "), who, x["n"], x["covered"], x["rules"], x["model"], x["diff"], x["lo"],
                   x["hi"]) for lab, who, x in rows],
                 columns=["question", "rules", "hand_coded", "rules_can_label", "rules_f1", "model_f1",
                          "difference", "lo", "hi"]).round(3).to_csv(DATA / "05_rules_vs_trained.csv", index=False)

    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Rule-based review vs our model after training",
               "After training, our model beats the rule-based review on tone\nand ties it elsewhere, without "
               "skipping any sentence",
               "Agreement with hand codes (F1: 1 = perfect), scored on the sentences the rules can label. The model is "
               "scored out-of-fold: never on a sentence it trained on.")
    legend_row(fig, 0.08, y - 0.03, [("Rule-based review", C_RULES), ("Our model, after training", C_AI)])
    ax = fig.add_axes([0.08, 0.3, 0.86, y - 0.39])
    w = 0.3
    for i, (lab, who, x) in enumerate(rows):
        for dx, v, col in ((-w / 2 - 0.01, x["rules"], C_RULES), (w / 2 + 0.01, x["model"], C_AI)):
            ax.bar(i + dx, v, width=w, color=col, zorder=2)
            ax.text(i + dx, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=16, fontweight="bold", color=INK)
        better = x["lo"] > 0
        ax.text(i, 1.12, ("model better: " if better else "no clear difference: ") + f"{sgn(x['diff'])}",
                ha="center", va="bottom", fontsize=12.5, fontweight="bold", color=C_AI if better else INK2)
        ax.text(i, 1.065, f"95% range {rng_txt(x['lo'], x['hi'])}", ha="center", va="bottom", fontsize=10.5,
                color=MUTED)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([r[0] for r in rows], fontsize=13, linespacing=1.25)
    ax.set_ylim(0, 1.22)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    D13.hgrid(ax)
    ax.set_xlim(-0.55, len(rows) - 0.45)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", labelsize=10.5)
    for i, (lab, who, x) in enumerate(rows):
        cov = x["covered"] / x["n"]
        txt = (f"Rules: {who}. Both label all {x['n']}." if x["covered"] == x["n"] else
               f"Rules: {who}. They can label only\n{x['covered']} of {x['n']} ({100 * cov:.0f}%); the model labels all.")
        fig.text(ax.get_position().x0 + (i + 0.55) / len(rows) * ax.get_position().width, 0.195, txt,
                 ha="center", va="top", fontsize=11, color=C_AI if cov < 0.5 else INK2,
                 fontweight="semibold" if cov < 0.5 else "normal", linespacing=1.3)
    footer(fig, f"Is it about AI: your {a['n']} coded sentences; keyword filter = core AI terms. Tone: {t['n']} hand-coded "
                f"AI sentences (yours and ours); done vs planned: {r['n']} (ours). F1 for tone and done vs planned "
                "averages the three\ncategories. Difference = model minus rules on the same sentences; ranges from "
                f"2,000 resamples. On all {r['n']} done-vs-planned sentences the model's F1 is {r['model_all']:.2f}. "
                "Sources: sp493/model/results_v2/eval_metrics.json,\nout/v2/human_labels/oof_predictions.csv, "
                "out/v2/weak_labels/.", y=0.02)
    save(fig, "05_rules_vs_trained")


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    D17.fig3_counts()
    rename("03_how_much_more", "01_talk_vs_substance")
    (DATA / "03_per_call.csv").replace(DATA / "01_talk_vs_substance.csv")
    fig2_same_firms()
    D17.fig5_measures(D13.corrected())
    rename("05_measures_agree", "03_every_measure")
    (DATA / "05_measures_agree.csv").replace(DATA / "03_every_measure.csv")
    fig4_sectors()
    fig5_rules()
    with PdfPages(HERE / "SP493_figures_Dec20.pdf") as pdf:
        for n in NAMES:
            img = plt.imread(HERE / f"{n}.png")
            h, w = img.shape[:2]
            fig = plt.figure(figsize=(w / 200, h / 200))
            fig.add_axes([0, 0, 1, 1]).imshow(img)
            fig.axes[0].set_axis_off()
            pdf.savefig(fig, dpi=200)
            plt.close(fig)
    print("wrote SP493_figures_Dec20.pdf")


if __name__ == "__main__":
    main()
