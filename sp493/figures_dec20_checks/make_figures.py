"""Checks charts (Dec 20, 2026): evidence that the AI washing result is in the data, not something we steered.
Companion to sp493/figures_dec20/HOW_WE_AVOIDED_BIAS.md. Same look as the Dec 13, 17 and 20 charts.
  01_locked_before_results   what was fixed, and time-stamped in git, before the first result
  02_timed_to_chatgpt        promise share quarter by quarter: flat for seven quarters, then a step at ChatGPT
  03_every_sector            the change in promise share in every sector, none left out
  04_blind_check             Advik, coding blind, agrees with Prof. Schloetzer about as well as the model does
Then all four in one PDF, SP493_checks_Dec20.pdf.

Inputs: git history (chart 01, dates and commit ids written below); sp493/model/results_v2/call_scores.csv (02, 03);
local only (git-ignored) for 04: the blind tone sheets, Prof. Schloetzer's coded file and the model's out-of-fold
predictions. Outputs are numbers only: no sentence text, no per-sentence codes.

Usage (repo root):  python3 sp493/figures_dec20_checks/make_figures.py
"""
import csv
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data"
VAL = ROOT / "sp493/validation/labels"
STAMP = "AI DIFFUSION PROJECT  ·  S&P 493  ·  CHECKS  ·  DEC 20, 2026"
TONES = ["positive", "neutral", "negative"]
SEED, REPS = 20261217, 2000

spec = importlib.util.spec_from_file_location("dec20", ROOT / "sp493/figures_dec20/make_figures.py")
D20 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D20)
D13, MF = D20.D13, D20.MF
D13.STAMP, D13.HERE, D13.DATA = STAMP, HERE, DATA
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from sklearn.metrics import cohen_kappa_score  # noqa: E402

INK, INK2, MUTED, GRID, BASE, SURFACE = D13.INK, D13.INK2, D13.MUTED, D13.GRID, D13.BASE, D13.SURFACE
C_AI, C_PLAN, LAUNCH = D13.C_AI, D13.C_PLAN, D13.LAUNCH
C_HUMAN = "#3b3a37"
header, footer, legend_row, save, sgn = D13.header, D13.footer, D13.legend_row, D13.save, D13.sgn
NAMES = ["01_locked_before_results", "02_timed_to_chatgpt", "03_every_sector", "04_blind_check"]

# (date, what, why it matters, commit). Dates and ids from `git log`; the split is the first results commit.
BEFORE = [("Oct 28", "Firm list locked", "S&P 493: the S&P 500 minus the seven largest tech firms. Every call is used.",
           "0feef69"),
          ("Nov 21", "Hand-coding sample drawn by a fixed rule",
           "A third from each era, fixed seed. Coders see the sentence and its neighbors: no firm, no date, "
           "no keyword flag.",
           "74772d5, 876626e"),
          ("Nov 22 to Dec 3", "Model code written", "Pretraining on unlabeled text, then training with five-fold "
           "testing split by firm.", "cf23771, 34b5fce"),
          ("Dec 10", "Prof. Schloetzer's 900 codes in; plan committed",
           "Main test, baseline and the rule for calling a winner, written down before training.", "bf560e0")]
AFTER = [("Dec 11", "First results (run 1)", "Reported as planned, including \"no clear difference\" from the "
          "keyword filter.", "cb38130"),
         ("Dec 12 to 13", "Second model (v2), our tone sample and the promise measure",
          "Not in the Dec 10 plan. Disclosed as a second run, next to run 1. Our coders also saw no firm or date.",
          "8bf9a6a, 4e5a41c"),
         ("Dec 20", "Blind tone check", "Advik codes 50 of Prof. Schloetzer's sentences without seeing his codes.",
          "001c7c1")]


# ---------------------------------------------------------------- 01 timeline
def fig1_timeline():
    pd.DataFrame([(d, w, why, c, "before first model results") for d, w, why, c in BEFORE]
                 + [(d, w, why, c, "after first model results") for d, w, why, c in AFTER],
                 columns=["date_2026", "event", "why_it_matters", "commit", "when"]).to_csv(
        DATA / "01_locked_before_results.csv", index=False)
    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Check 1  ·  the order things happened in",
               "The firms, the hand codes and the test plan were locked, and\ntime-stamped in git, before we saw any model result",
               "Each step below is a commit anyone can look up in the repo's history.")
    xd, xl, xt = 0.035, 0.155, 0.175
    step = 0.068
    yy = y - 0.075
    fig.text(xd, yy, "LOCKED BEFORE ANY MODEL RESULTS", fontsize=10, fontweight="semibold", color=MUTED, va="center")
    yy -= 0.05
    top = yy
    for d, w, why, c in BEFORE:
        fig.text(xd, yy, d, fontsize=12, color=INK2, va="center", fontweight="medium")
        fig.lines.append(plt.Line2D([xl], [yy], marker="o", ms=10, transform=fig.transFigure, color=C_HUMAN, zorder=3))
        fig.text(xt, yy + 0.012, w, fontsize=13, fontweight="bold", color=INK, va="center")
        fig.text(xt, yy - 0.016, f"{why}  ({c})", fontsize=10.5, color=INK2, va="center")
        yy -= step
    fig.lines.append(plt.Line2D([xl, xl], [yy + step, top], transform=fig.transFigure, color=BASE, lw=1.5,
                                zorder=1))
    split = yy + step / 2 - 0.004
    fig.lines.append(plt.Line2D([xd, 0.965], [split, split], transform=fig.transFigure, color=LAUNCH, lw=2))
    fig.text(0.965, split + 0.008, "FIRST MODEL RESULTS  ·  DEC 11", fontsize=10, fontweight="bold", color=LAUNCH,
             ha="right", va="bottom")
    yy -= 0.02
    fig.text(xd, yy, "ADDED AFTER THE FIRST RESULTS, EACH ONE DISCLOSED", fontsize=10, fontweight="semibold", color=MUTED,
             va="center")
    yy -= 0.05
    top = yy
    for d, w, why, c in AFTER:
        fig.text(xd, yy, d, fontsize=12, color=INK2, va="center", fontweight="medium")
        fig.lines.append(plt.Line2D([xl], [yy], marker="o", ms=10, transform=fig.transFigure, color=C_AI, zorder=3))
        fig.text(xt, yy + 0.012, w, fontsize=13, fontweight="bold", color=INK, va="center")
        fig.text(xt, yy - 0.016, f"{why}  ({c})", fontsize=10.5, color=INK2, va="center")
        yy -= step
    fig.lines.append(plt.Line2D([xl, xl], [yy + step, top], transform=fig.transFigure, color=BASE, lw=1.5,
                                zorder=1))
    footer(fig, "Dates are 2026 commit dates in this repo (git log). Keyword counts of AI talk came earlier, from "
                "Nov 7, so we already knew AI talk rose after ChatGPT when the sample was drawn. The promise share "
                "in the AI washing\ncharts comes from the second model (v2) and was not in the Dec 10 plan: treat it "
                "as exploratory. Details: sp493/figures_dec20/HOW_WE_AVOIDED_BIAS.md.")
    save(fig, "01_locked_before_results")


# ---------------------------------------------------------------- 02 timed to ChatGPT
def fig2_timing():
    c = MF.calls()
    c["qq"] = c.calendar_year.astype(str) + "Q" + c.calendar_quarter.astype(str)
    qs = sorted(c.qq.unique())
    f = c.groupby(["ticker", "qq"])[["promise", "upbeat"]].sum()
    P = f.promise.unstack().reindex(columns=qs).fillna(0).values
    U = f.upbeat.unstack().reindex(columns=qs).fillna(0).values
    est = 100 * P.sum(0) / U.sum(0)
    rng = np.random.default_rng(SEED)
    B = []
    for _ in range(REPS):
        i = rng.integers(0, len(P), len(P))
        B.append(100 * P[i].sum(0) / U[i].sum(0))
    lo, hi = np.percentile(B, [2.5, 97.5], axis=0)
    k = qs.index("2022Q4")
    pre, post = 100 * P[:, :k].sum() / U[:, :k].sum(), 100 * P[:, k:].sum() / U[:, k:].sum()
    pd.DataFrame({"quarter": qs, "promise_share_pct": est.round(2), "lo": lo.round(2), "hi": hi.round(2),
                  "upbeat_ai_sentences": U.sum(0).round(1)}).to_csv(DATA / "02_timed_to_chatgpt.csv", index=False)

    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Check 2  ·  timing",
               f"The shift lines up with ChatGPT: the promise share was flat\nfor {k} quarters, then stepped up and "
               "stayed up",
               "Share of upbeat AI talk about plans rather than results, every quarter, all firms (our model). "
               "Band: 95% range, firms resampled.")
    ax = fig.add_axes([0.07, 0.2, 0.86, y - 0.28])
    x = np.arange(len(qs))
    ax.fill_between(x, lo, hi, color=C_PLAN, alpha=0.18, lw=0, zorder=1)
    ax.plot(x, est, color=C_PLAN, lw=2.4, zorder=3)
    ax.plot(x, est, "o", ms=6, color=C_PLAN, mec=SURFACE, mew=1.5, zorder=4)
    ax.axvline(k - 0.5, color=LAUNCH, lw=2, zorder=2)
    ax.text(k - 0.4, 57.3, "ChatGPT", color=LAUNCH, fontsize=11.5, fontweight="bold", va="top")
    for a, b, v, lab in ((0, k - 1, pre, "before"), (k, len(qs) - 1, post, "after")):
        ax.plot([a - 0.3, b + 0.3], [v, v], color=INK2, lw=1.2, ls=(0, (4, 3)), zorder=2)
        ax.text((a + b) / 2, min(lo[a:b + 1]) - 0.7, f"{lab}: {v:.0f}%", ha="center", va="top", fontsize=12.5,
                fontweight="semibold", color=INK)
    yrs = [i for i, q in enumerate(qs) if q.endswith("Q1")]
    ax.set_xticks(yrs)
    ax.set_xticklabels([qs[i][:4] for i in yrs])
    ax.set_xlim(-0.6, len(qs) - 0.4)
    D13.pct_axis(ax, 36, 58, 4)
    D13.hgrid(ax)
    footer(fig, "Quarter = the quarter a call reports on (the call comes a month or two later), so 2022Q4 is the "
                "first quarter whose calls all came after ChatGPT. Raw model, all 10,490 calls;\ncorrected for model "
                "error the share is 28% before and 38% after (Dec 20 chart 03). A model that just leans toward "
                "\"plans\" would shift every quarter alike, not step up on one\ndate, unless it reads post-ChatGPT "
                "wording differently; that is why the hand codes matter: with no model at all, they show the same "
                "rise. Source: sp493/model/results_v2/call_scores.csv.")
    save(fig, "02_timed_to_chatgpt")


# ---------------------------------------------------------------- 03 every sector
def fig3_sectors():
    c = MF.calls()
    rng = np.random.default_rng(SEED)

    def change(d):
        f = d.groupby(["ticker", "post_chatgpt"])[["promise", "upbeat"]].sum().unstack().fillna(0)
        P, U = f["promise"].values, f["upbeat"].values
        est = P[:, 1].sum() / U[:, 1].sum() - P[:, 0].sum() / U[:, 0].sum()
        bs = []
        for _ in range(REPS):
            i = rng.integers(0, len(f), len(f))
            bs.append(P[i, 1].sum() / U[i, 1].sum() - P[i, 0].sum() / U[i, 0].sum())
        lo, hi = np.percentile(bs, [2.5, 97.5])
        return 100 * est, 100 * lo, 100 * hi, d.ticker.nunique()
    rows = [("All S&P 493",) + change(c)]
    sec = sorted(((s,) + change(c[c.sector == s]) for s in c.sector.unique()), key=lambda r: -r[1])
    rows += sec
    pd.DataFrame(rows, columns=["sector", "change_pts", "lo", "hi", "firms"]).round(2).to_csv(
        DATA / "03_every_sector.csv", index=False)
    n_up = sum(r[1] > 0 for r in sec)
    n_clear = sum(r[2] > 0 for r in sec)

    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Check 3  ·  every sector, none left out",
               f"It's not one sector: all {len(sec)} moved toward promises after\nChatGPT, {n_clear} of them clearly"
               if n_up == len(sec) else f"{n_up} of {len(sec)} sectors moved toward promises after ChatGPT",
               "Change in the share of upbeat AI talk about plans, before vs after ChatGPT (our model). Thin lines: "
               "95% range, firms resampled.")
    legend_row(fig, 0.25, y - 0.03, [("Range clears zero", C_PLAN), ("Range touches zero",
                                                                       "#f1bcd1")])
    ax = fig.add_axes([0.25, 0.2, 0.54, y - 0.29])
    n = len(rows)
    for i, (lab, v, lo, hi, nf) in enumerate(rows):
        yy = n - 1 - i - (0.4 if i else 0)
        col = C_PLAN if lo > 0 else "#f1bcd1"
        ax.plot([lo, hi], [yy, yy], color=col, lw=2.2, solid_capstyle="butt", zorder=2)
        ax.plot(v, yy, "o", ms=11 if i else 14, color=col, mec=SURFACE, mew=1.8, zorder=3)
        ax.text(hi + 0.6, yy, f"{v:+.1f} pts", va="center", fontsize=11.5,
                fontweight="bold" if i == 0 else "semibold", color=INK)
    ax.set_yticks([n - 1] + [n - 1 - i - 0.4 for i in range(1, n)])
    ax.set_yticklabels([f"{r[0]} ({r[4]} firms)" for r in rows], fontsize=11.5)
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.axvline(0, color=INK, lw=1.3, zorder=1)
    ax.text(0.3, -1.05, "no change", fontsize=10, color=INK2, va="center")
    ax.set_xlim(-10, 40)
    ax.set_ylim(-1.3, n - 0.4)
    ax.set_xticks(np.arange(-10, 41, 10))
    ax.set_xticklabels([f"{v:+d}" if v else "0" for v in range(-10, 41, 10)])
    ax.set_xlabel("Change in promise share after ChatGPT (percentage points)", fontsize=11.5, labelpad=8)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    gx = 0.835
    fig.text(gx, y - 0.12, f"{n_up} of {len(sec)}", fontsize=30, fontweight="bold", color=C_PLAN, va="top")
    fig.text(gx, y - 0.205, "sectors rose", fontsize=13, color=INK, va="top")
    fig.text(gx, y - 0.29, f"{n_clear} of {len(sec)}", fontsize=24, fontweight="bold", color=INK, va="top")
    fig.text(gx, y - 0.36, "clearly, with the\nrange above zero", fontsize=12, color=INK2, va="top",
             linespacing=1.3)
    footer(fig, "Raw model scores on all 10,490 calls, every GICS sector shown (sp493/universe.csv). Promise share = "
                "share of upbeat AI talk about plans (planned or hypothetical) rather than results. Sectors with "
                "little upbeat AI\ntalk before ChatGPT have wide ranges. Ranges resample firms and leave model error "
                "out; corrected for model error, non-tech firms together rise only about 3 points (Dec 20 chart 03).\n"
                "Source: sp493/model/results_v2/call_scores.csv.")
    save(fig, "03_every_sector")


# ---------------------------------------------------------------- 04 blind check
def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def k(a, b):
    return cohen_kappa_score(a, b, labels=TONES)


def fig4_blind():
    key = {r["item_id"]: r["sample_id"] for r in read(VAL / "blind_tone/blind_tone_key.csv")}
    jas = {r["sample_id"]: r for r in read(VAL / "jason_v3/validation_sample_v3_coding.csv")}
    his = {i: jas[s]["tone"].strip().lower() for i, s in key.items()}
    adv = {r["item_id"].strip(): r["tone"].strip().lower()
           for r in read(VAL / "blind_tone/coded/blind_tone_sheet_advik_coded.csv")}
    s2i = {s: i for i, s in key.items()}
    model = {}
    for r in read(D20.OUT / "human_labels/oof_predictions.csv"):
        if r["tone_label"] and r["item"] in s2i:
            model[s2i[r["item"]]] = TONES[int(np.argmax([float(r[f"p_tone_{t}"]) for t in TONES]))]
    ids = [i for i in adv if adv[i] in TONES and model.get(i) in TONES and his.get(i) in TONES]
    a, m, h = (np.array([X[i] for i in ids]) for X in (adv, model, his))
    rng = np.random.default_rng(SEED)
    ka, km, d = [], [], []
    for _ in range(REPS):
        j = rng.integers(0, len(ids), len(ids))
        if len(set(h[j])) > 1:
            ka.append(k(a[j], h[j]))
            km.append(k(m[j], h[j]))
            d.append(ka[-1] - km[-1])
    rows = [("Advik\ncoding blind", k(a, h), *np.percentile(ka, [2.5, 97.5]), (a == h).mean(), C_HUMAN),
            ("Our model\nnever trained on these", k(m, h), *np.percentile(km, [2.5, 97.5]), (m == h).mean(), C_AI)]
    diff = (k(a, h) - k(m, h), *np.percentile(d, [2.5, 97.5]))
    pd.DataFrame([(r[0].replace("\n", ", "), len(ids), r[1], r[2], r[3], 100 * r[4]) for r in rows]
                 + [("difference, Advik minus model", len(ids), *diff, None)],
                 columns=["who vs Prof. Schloetzer", "sentences", "kappa", "lo", "hi", "same_code_pct"]).round(
        3).to_csv(DATA / "04_blind_check.csv", index=False)

    fig = plt.figure(figsize=(13.333, 7.5))
    y = header(fig, "Check 4  ·  an independent coder",
               "Coding blind, Advik agrees with Prof. Schloetzer on tone about\nas well as our model does: the model "
               "isn't reading tone its own way",
               f"The same {len(ids)} of his AI sentences. Advik never saw his codes; the model never trained on these "
               "sentences. Dots: agreement; thin lines: 95% range.")
    ax = fig.add_axes([0.2, 0.25, 0.52, y - 0.35])
    for nrow, (lab, v, lo, hi, same, col) in enumerate(rows):
        yy = 1 - nrow
        ax.plot([lo, hi], [yy, yy], color=col, lw=2, solid_capstyle="butt", zorder=2, alpha=0.55)
        for xx in (lo, hi):
            ax.plot([xx, xx], [yy - 0.06, yy + 0.06], color=col, lw=2, zorder=2, alpha=0.55)
        ax.plot(v, yy, "o", ms=17, color=col, mec=SURFACE, mew=2.2, zorder=3)
        ax.text(v, yy + 0.2, f"{v:.2f}", ha="center", va="bottom", fontsize=17, fontweight="bold", color=INK)
        ax.text(1.03, yy, f"{100 * same:.0f}%", transform=ax.get_yaxis_transform(), ha="left", va="center",
                fontsize=17, fontweight="bold", color=INK)
    ax.text(1.03, 1.5, "SAME CODE", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=9.5,
            fontweight="semibold", color=MUTED)
    ax.set_yticks([1, 0])
    ax.set_yticklabels([r[0] for r in rows], fontsize=13, linespacing=1.3)
    ax.set_ylim(-0.55, 1.65)
    ax.set_xlim(0, 1)
    ax.set_xticks(np.arange(0, 1.01, 0.2))
    ax.set_xticklabels(["0\nchance", "0.2", "0.4", "0.6", "0.8", "1\nperfect"], fontsize=11)
    ax.set_xlabel("Agreement with Prof. Schloetzer beyond chance (Cohen's kappa)", fontsize=11.5, labelpad=8)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    gx = 0.83
    fig.text(gx, y - 0.075, "THE GAP", fontsize=10, fontweight="semibold", color=LAUNCH, va="top")
    fig.text(gx, y - 0.11, sgn(diff[0]), fontsize=34, fontweight="bold", color=INK, va="top")
    fig.text(gx, y - 0.215, f"95% range\n{sgn(diff[1])} to {sgn(diff[2])}:\nno real difference",
             fontsize=12, color=INK2, va="top", linespacing=1.35)
    footer(fig, "Advik coded 50 sentences drawn in proportion to Prof. Schloetzer's tone codes. He marked "
                f"{sum(t == 'not_ai' for t in adv.values())} as not really about AI and the model has no "
                f"out-of-fold tone score for {50 - sum(i in model for i in adv)}; without those, {len(ids)} remain."
                "\nWhere they part from him, both Advik and the model read some of his \"neutral\" "
                "sentences as upbeat: he draws that line stricter, a matter for one written rule. One coder on "
                f"{len(ids)} sentences: a lean, not proof.\nRanges from 2,000 resamples. Source: "
                "sp493/validation/score_blind_tone.py, blind_tone_results.md (the coded sheets stay out of git).")
    save(fig, "04_blind_check")


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    fig1_timeline()
    fig2_timing()
    fig3_sectors()
    fig4_blind()
    with PdfPages(HERE / "SP493_checks_Dec20.pdf") as pdf:
        for n in NAMES:
            img = plt.imread(HERE / f"{n}.png")
            h, w = img.shape[:2]
            fig = plt.figure(figsize=(w / 200, h / 200))
            fig.add_axes([0, 0, 1, 1]).imshow(img)
            fig.axes[0].set_axis_off()
            pdf.savefig(fig, dpi=200)
            plt.close(fig)
    print("wrote SP493_checks_Dec20.pdf")


if __name__ == "__main__":
    main()
