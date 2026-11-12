"""Five figures for the Nov 13 meeting (Obsidian vault at sp493/obsidian_meeting/).

Reads   sp493/analysis_full/call_measures.csv   one row per measured call (from run_measure.py)
        sp493/universe.csv                      ticker -> GICS sector ("tech" = Information Technology)
Writes  sp493/obsidian_meeting/assets/
          fig_a_core_share_by_quarter.png   core AI share by quarter, tech vs non-tech, log scale
          fig_b_firms_with_core_ai.png      share of firms with >=1 core AI sentence, tech vs non-tech
          fig_c_generative_vs_agents.png    generative vs agent vocabulary, % of core AI sentences
          fig_d_core_share_by_sector.png    core share by GICS sector, pre vs post, firm-bootstrap 95% CIs
          fig_e_source_mix.png              number of calls by transcript source per quarter (stacked)
          fig_*.csv                         the exact numbers each figure plots
          sector_topic.csv                  topic counts among core AI sentences by sector (for the sector notes)

Figures a, b, d and e are computed here from call_measures.csv. Figure c needs sentence text, which is not in
call_measures.csv and not committed (sentences.csv.gz is local-only and absent). Its counts are therefore stored
in this file (TOPIC_BY_QUARTER, SECTOR_TOPIC below). They were produced by `--recount-topics`, which re-reads
every transcript through run_measure.measure() (the unchanged filter), keeps core AI units (kind "ai", not
weak-only) and applies the topic patterns of analysis_calls/04_network.py, case-insensitive. It writes nothing
to the repo; it prints the two tables and checks them against the stored ones. Transcripts that are not on this
machine are skipped and listed, so the stored counts can cover fewer calls than call_measures.csv; the figure
footer and fig_c csv state how many core AI units are covered.

Usage: python sp493/analysis_full/meeting_figures.py [--recount-topics]
"""
import argparse
import collections
import csv
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = ROOT / "sp493" / "obsidian_meeting" / "assets"
SEED, REPS = 20261107, 1000                 # same as summarize.py / brief_numbers.py
CHATGPT = "2022-11-30"
TECH = "Information Technology"

# Topic patterns copied verbatim from analysis_calls/04_network.py (TOPICS); matched case-insensitively there.
TOPICS = [
    ("generative AI", "concept", r"generative|gen[- ]?AI|genai"),
    ("AI agents", "concept", r"agentic|AI agents?|\bagents\b"),
    ("LLMs / foundation models", "concept", r"large language model|\bLLMs?\b|language models?|foundation models?|frontier models?"),
    ("machine learning", "concept", r"machine learning|deep learning|neural net"),
    ("AGI / superintelligence", "concept", r"\bAGI\b|superintelligence|general intelligence"),
    ("training & inference compute", "concept", r"\binference\b|AI training|training (?:and|&) inference|training clusters?|compute"),
    ("AI chatbots / assistants", "concept", r"chatbots?|AI assistants?|virtual assistants?"),
    ("Copilot", "product", r"copilot"),
    ("Gemini", "product", r"gemini"),
    ("OpenAI / ChatGPT", "product", r"open ?AI|chat ?GPT|\bGPT[- ]?\d"),
    ("Llama / Meta AI", "product", r"llama|meta AI"),
    ("Apple Intelligence / Siri", "product", r"apple intelligence|siri"),
    ("AWS AI stack (Bedrock, Trainium, Nova...)", "product", r"bedrock|trainium|inferentia|sagemaker|\bnova\b|amazon q\b|alexa"),
    ("NVIDIA stack (Blackwell, Hopper, CUDA...)", "product", r"blackwell|hopper|\bH100|\bH200|\bCUDA|nvlink|\bGPUs?\b|\bRubin"),
    ("Tesla autonomy (FSD, Optimus, robotaxi...)", "product", r"\bFSD\b|full self[- ]driving|optimus|robotaxi|\bdojo\b|cybercab|autopilot"),
    ("xAI / Grok", "product", r"\bxAI\b|grok"),
    ("Anthropic / Claude", "product", r"anthropic|\bclaude\b"),
    ("DeepSeek", "product", r"deepseek"),
    ("Google AI Overviews / AI Mode", "product", r"AI overviews?|AI mode\b"),
]
TOPIC_NAMES = [t[0] for t in TOPICS]

# ---- stored counts (output of --recount-topics; see the docstring) -------------------------------------------
# quarter -> {"tech": [core AI units, with a generative term, with an agent term], "nontech": [...]}
TOPIC_BY_QUARTER = {
    "2021Q1": {"tech": [189, 12, 1], "nontech": [219, 8, 0]},
    "2021Q2": {"tech": [168, 10, 1], "nontech": [150, 7, 0]},
    "2021Q3": {"tech": [154, 4, 0], "nontech": [131, 0, 0]},
    "2021Q4": {"tech": [173, 4, 0], "nontech": [201, 20, 0]},
    "2022Q1": {"tech": [176, 7, 0], "nontech": [151, 3, 0]},
    "2022Q2": {"tech": [178, 4, 0], "nontech": [131, 2, 0]},
    "2022Q3": {"tech": [123, 1, 1], "nontech": [183, 4, 1]},
    "2022Q4": {"tech": [448, 44, 0], "nontech": [262, 14, 0]},
    "2023Q1": {"tech": [1161, 204, 2], "nontech": [569, 66, 3]},
    "2023Q2": {"tech": [1843, 373, 3], "nontech": [899, 172, 3]},
    "2023Q3": {"tech": [1432, 285, 4], "nontech": [668, 160, 4]},
    "2023Q4": {"tech": [1490, 249, 3], "nontech": [904, 191, 3]},
    "2024Q1": {"tech": [1877, 253, 4], "nontech": [1007, 162, 2]},
    "2024Q2": {"tech": [1802, 256, 6], "nontech": [957, 160, 5]},
    "2024Q3": {"tech": [1665, 198, 50], "nontech": [911, 140, 7]},
    "2024Q4": {"tech": [1798, 150, 152], "nontech": [1205, 167, 31]},
    "2025Q1": {"tech": [1759, 118, 185], "nontech": [848, 84, 51]},
    "2025Q2": {"tech": [2227, 97, 291], "nontech": [1487, 146, 110]},
    "2025Q3": {"tech": [2631, 91, 261], "nontech": [2139, 131, 198]},
    "2025Q4": {"tech": [2652, 97, 329], "nontech": [2808, 108, 287]},
    "2026Q1": {"tech": [2969, 54, 410], "nontech": [3244, 53, 321]},
    "2026Q2": {"tech": [2923, 27, 362], "nontech": [2952, 42, 271]},
}
# sector -> {"pre": [core AI units, then one count per TOPICS entry in order], "post": [...]}
SECTOR_TOPIC = {
    "Communication Services": {"pre": [53, 2, 0, 0, 46, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "post": [1478, 207, 67, 76, 62, 1, 34, 10, 0, 4, 94, 0, 0, 0, 0, 0, 4, 10, 5, 8]},
    "Consumer Discretionary": {"pre": [104, 7, 0, 0, 30, 0, 4, 1, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0],
        "post": [2494, 285, 183, 103, 72, 0, 50, 56, 30, 13, 121, 6, 4, 18, 14, 1, 0, 12, 1, 8]},
    "Consumer Staples": {"pre": [29, 4, 0, 0, 7, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "post": [654, 89, 50, 15, 14, 0, 10, 2, 0, 1, 13, 1, 0, 0, 2, 0, 0, 0, 0, 0]},
    "Energy": {"pre": [18, 1, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
        "post": [487, 22, 7, 2, 25, 8, 7, 1, 0, 0, 2, 0, 0, 14, 0, 0, 0, 0, 6, 0]},
    "Financials": {"pre": [480, 6, 0, 0, 45, 0, 2, 2, 2, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "post": [7103, 647, 617, 224, 136, 6, 30, 61, 93, 14, 74, 1, 1, 11, 5, 1, 5, 99, 16, 0]},
    "Health Care": {"pre": [206, 14, 1, 0, 40, 0, 2, 0, 1, 1, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0],
        "post": [2375, 106, 113, 47, 68, 0, 17, 13, 28, 5, 27, 0, 0, 55, 2, 0, 0, 20, 1, 0]},
    "Industrials": {"pre": [202, 5, 0, 0, 41, 0, 2, 7, 0, 1, 1, 0, 0, 0, 0, 0, 0, 15, 0, 0],
        "post": [3904, 352, 209, 67, 105, 0, 50, 19, 30, 3, 25, 0, 0, 1, 19, 2, 0, 31, 13, 0]},
    "Information Technology": {"pre": [1152, 42, 3, 0, 146, 0, 73, 5, 0, 1, 1, 1, 0, 3, 33, 2, 0, 0, 0, 0],
        "post": [28686, 2496, 2062, 1198, 268, 17, 1175, 254, 219, 58, 398, 40, 3, 38, 569, 3, 31, 279, 77, 6]},
    "Materials": {"pre": [14, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "post": [292, 21, 12, 0, 8, 0, 2, 0, 0, 0, 1, 0, 0, 12, 1, 0, 0, 0, 1, 0]},
    "Real Estate": {"pre": [45, 0, 0, 0, 17, 0, 2, 2, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
        "post": [1662, 42, 36, 41, 37, 1, 123, 2, 3, 2, 45, 0, 1, 5, 24, 0, 7, 8, 20, 1]},
    "Utilities": {"pre": [13, 0, 0, 0, 6, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0],
        "post": [413, 25, 2, 0, 8, 1, 9, 0, 0, 0, 14, 1, 0, 0, 0, 0, 0, 0, 11, 0]},
}
# ---- end stored counts ---------------------------------------------------------------------------------------

META = {}                                   # counts filled in by main() for figure footers

INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
C_TECH, C_NONTECH = "#2a78d6", "#eb6834"
C_GEN, C_AGENT = "#6250d6", "#1baf7a"
SOURCES = [("Motley Fool", "#2a78d6"), ("ROIC", "#eb6834"), ("MarketBeat", "#1baf7a"),
           ("Other secondary", "#eda100"), ("Official company text", "#e87ba4"), ("Machine (official audio)", "#008300")]


def qkey(y, q):
    return f"{int(y)}Q{int(q)}"


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def load():
    sector = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
    rows = []
    for r in csv.DictReader(open(HERE / "call_measures.csv", encoding="utf-8")):
        if r["ai_share"] == "":
            continue                                     # 18 calls that parse to zero units
        sec = sector[r["ticker"]]
        site = r["secondary_site"]
        src = {"fool": "Motley Fool", "official": "Official company text", "machine": "Machine (official audio)"}.get(
            r["source_tier"]) or {"roic": "ROIC", "marketbeat": "MarketBeat"}.get(site, "Other secondary")
        rows.append({"ticker": r["ticker"], "sector": sec, "group": "tech" if sec == TECH else "nontech",
                     "q": qkey(r["calendar_year"], r["calendar_quarter"]), "post": int(r["post_chatgpt"]),
                     "core_share": float(r["ai_core_share"]), "ai_core": int(r["ai_core"]), "source": src})
    return rows


def boot_levels(rows, measure="core_share"):
    """Firm bootstrap (resample firms with replacement; a firm brings all its calls), percentile 95% CIs.
    Same draws as brief_numbers.boot(), so the CI of the difference reproduces brief_numbers.json exactly;
    the CIs of the pre mean and the post mean come from the same 1,000 resamples."""
    by = collections.defaultdict(lambda: ([], []))
    for r in rows:
        by[r["ticker"]][r["post"]].append(r[measure])
    firms = list(by)
    rng = random.Random(SEED)
    pres, posts, diffs = [], [], []
    for _ in range(REPS):
        pre, post = [], []
        for k in (rng.choice(firms) for _ in firms):
            pre += by[k][0]
            post += by[k][1]
        if pre and post:
            pres.append(mean(pre)); posts.append(mean(post)); diffs.append(mean(post) - mean(pre))

    def ci(d):
        d = sorted(d)
        return d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]
    return ci(pres), ci(posts), ci(diffs)


# ---------------------------------------------------------------- numbers
def numbers(rows):
    quarters = sorted({r["q"] for r in rows})
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["q"], r["group"])].append(r)
        by[(r["q"], "all")].append(r)
    a, b, e = [], [], []
    for q in quarters:
        ra, rb = {"quarter": q}, {"quarter": q}
        for g in ("all", "tech", "nontech"):
            rs = by[(q, g)]
            ra[f"{g}_calls"] = len(rs)
            ra[f"{g}_core_share_pct"] = round(100 * mean([r["core_share"] for r in rs]), 4)
            rb[f"{g}_firms"] = len(rs)
            rb[f"{g}_firms_with_core"] = sum(r["ai_core"] > 0 for r in rs)
            rb[f"{g}_pct_with_core"] = round(100 * rb[f"{g}_firms_with_core"] / len(rs), 2)
        a.append(ra); b.append(rb)
        cnt = collections.Counter(r["source"] for r in by[(q, "all")])
        e.append({"quarter": q, "calls": len(by[(q, "all")]), **{s: cnt[s] for s, _ in SOURCES},
                  "calls_before_2022-11-30": sum(not r["post"] for r in by[(q, "all")])})
    d = []
    groups = [("S&P 493 all", rows), ("S&P 493 non-tech", [r for r in rows if r["group"] == "nontech"])]
    groups += [(s, [r for r in rows if r["sector"] == s]) for s in sorted({r["sector"] for r in rows})]
    for name, rs in groups:
        pre = mean([r["core_share"] for r in rs if not r["post"]])
        post = mean([r["core_share"] for r in rs if r["post"]])
        (plo, phi), (qlo, qhi), (dlo, dhi) = boot_levels(rs)
        p = lambda x: round(100 * x, 6)
        d.append({"group": name, "firms": len({r["ticker"] for r in rs}),
                  "calls_pre": sum(not r["post"] for r in rs), "calls_post": sum(r["post"] for r in rs),
                  "pre_pct": p(pre), "pre_ci_lo": p(plo), "pre_ci_hi": p(phi),
                  "post_pct": p(post), "post_ci_lo": p(qlo), "post_ci_hi": p(qhi),
                  "diff_pp": p(post - pre), "diff_ci_lo": p(dlo), "diff_ci_hi": p(dhi), "ratio": round(post / pre, 2)})
    c = []
    for q in sorted(TOPIC_BY_QUARTER):
        t, n = TOPIC_BY_QUARTER[q]["tech"], TOPIC_BY_QUARTER[q]["nontech"]
        row = {"quarter": q}
        for g, (core, gen, ag) in (("all", [x + y for x, y in zip(t, n)]), ("tech", t), ("nontech", n)):
            row.update({f"{g}_core_units": core, f"{g}_generative": gen, f"{g}_agents": ag,
                        f"{g}_generative_pct": round(100 * gen / core, 2), f"{g}_agents_pct": round(100 * ag / core, 2)})
        c.append(row)
    core_q = collections.Counter()
    for r in rows:
        core_q[r["q"]] += r["ai_core"]
    for row in c:
        row["all_core_units_in_call_measures"] = core_q[row["quarter"]]
    st = []
    for sec in sorted(SECTOR_TOPIC):
        pre, post = SECTOR_TOPIC[sec]["pre"], SECTOR_TOPIC[sec]["post"]
        for i, name in enumerate(TOPIC_NAMES, 1):
            st.append({"sector": sec, "topic": name, "kind": TOPICS[i - 1][1], "core_units_pre": pre[0], "topic_units_pre": pre[i],
                       "core_units_post": post[0], "topic_units_post": post[i],
                       "pct_of_core_pre": round(100 * pre[i] / pre[0], 2) if pre[0] else "",
                       "pct_of_core_post": round(100 * post[i] / post[0], 2) if post[0] else "",
                       "pct_of_core_all": round(100 * (pre[i] + post[i]) / (pre[0] + post[0]), 2)})
    return {"fig_a_core_share_by_quarter": a, "fig_b_firms_with_core_ai": b, "fig_c_generative_vs_agents": c,
            "fig_d_core_share_by_sector": d, "fig_e_source_mix": e, "sector_topic": st}


# ---------------------------------------------------------------- figures
def style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10.5, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE, "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#b9b8b2", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "legend.frameon": False, "savefig.dpi": 150,
    })
    return plt


def titles(fig, ax, title, sub, foot):
    ax.grid(axis="x", visible=False)
    fig.suptitle(title, x=0.012, y=0.985, ha="left", fontsize=14.5, fontweight="bold")
    fig.text(0.012, 0.925, sub, ha="left", va="top", fontsize=10, color=MUTED)
    fig.text(0.012, 0.012, foot, ha="left", va="bottom", fontsize=8, color=MUTED)


def quarter_axis(ax, quarters, launch=True):
    x = list(range(len(quarters)))
    ax.set_xticks(x[::2])
    ax.set_xticklabels([f"{q[:4]} Q{q[-1]}" for q in quarters[::2]], fontsize=9)
    ax.set_xlim(-0.6, len(quarters) - 0.4)
    ax.set_xlabel("Calendar quarter the call reports on")
    if launch:
        lx = quarters.index("2022Q4") - 0.5              # calls for 2022 Q3 are held Oct-Nov 2022, for 2022 Q4 in early 2023
        ax.axvline(lx, color=INK, lw=1.2, ls=(0, (4, 3)), zorder=2)
        ax.annotate("ChatGPT released\n2022-11-30", (lx, 1.0), xycoords=("data", "axes fraction"), xytext=(-5, -2),
                    textcoords="offset points", ha="right", va="top", fontsize=9, color=INK)
    return x


def end_label(ax, x, y, text, dy=0):
    ax.annotate(text, (x, y), xytext=(8, dy), textcoords="offset points", va="center", fontsize=10, color=INK)


def two_lines(ax, x, tech, nontech):
    ax.plot(x, tech, color=C_TECH, lw=2, marker="o", ms=4.5, label="Tech (GICS Information Technology)")
    ax.plot(x, nontech, color=C_NONTECH, lw=2, marker="o", ms=4.5, label="Non-tech (the other 10 sectors)")
    ax.set_xlim(-0.6, len(x) + 2.6)


def fig_a(plt, rows):
    qs = [r["quarter"] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    x = quarter_axis(ax, qs)
    t, n = [r["tech_core_share_pct"] for r in rows], [r["nontech_core_share_pct"] for r in rows]
    two_lines(ax, x, t, n)
    ax.set_yscale("log")
    ax.set_ylim(0.04, 14)
    ax.set_yticks([0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10])
    ax.set_yticklabels(["0.05%", "0.1%", "0.2%", "0.5%", "1%", "2%", "5%", "10%"])
    ax.minorticks_off()
    ax.set_ylabel("Core AI sentences, % of all sentences (log scale)")
    end_label(ax, x[-1], t[-1], f"Tech {t[-1]:.2f}%")
    end_label(ax, x[-1], n[-1], f"Non-tech {n[-1]:.2f}%")
    ax.annotate(f"{t[0]:.2f}%", (0, t[0]), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=MUTED)
    ax.annotate(f"{n[0]:.2f}%", (0, n[0]), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=MUTED)
    ax.legend(loc="lower right", bbox_to_anchor=(0.9, 0.02), fontsize=9.5)
    titles(fig, ax, "Core AI talk rose about tenfold in both tech and non-tech firms",
           "Mean over calls of the share of sentences with a core AI term. S&P 493, calendar 2021 Q1 to 2026 Q2.",
           f"Source: sp493/analysis_full/call_measures.csv ({META['calls']:,} calls, {META['firms']} firms). Unweighted mean of call-level ai_core_share.")
    fig.tight_layout(rect=(0, 0.035, 1, 0.915))
    fig.savefig(ASSETS / "fig_a_core_share_by_quarter.png")
    plt.close(fig)


def fig_b(plt, rows):
    qs = [r["quarter"] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    x = quarter_axis(ax, qs)
    t, n = [r["tech_pct_with_core"] for r in rows], [r["nontech_pct_with_core"] for r in rows]
    two_lines(ax, x, t, n)
    ax.set_ylim(0, 105)
    ax.set_yticks(range(0, 101, 20))
    ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)])
    ax.set_ylabel("Firms with at least one core AI sentence")
    end_label(ax, x[-1], t[-1], f"Tech {t[-1]:.0f}%")
    end_label(ax, x[-1], n[-1], f"Non-tech {n[-1]:.0f}%")
    ax.annotate(f"{t[0]:.0f}%", (0, t[0]), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=MUTED)
    ax.annotate(f"{n[0]:.0f}%", (0, n[0]), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=MUTED)
    ax.legend(loc="lower right", bbox_to_anchor=(0.9, 0.02), fontsize=9.5)
    titles(fig, ax, "Two in three non-tech firms now say a core AI term on the call",
           "Share of firms whose call that quarter has at least one core AI sentence (one call per firm per quarter).",
           f"Source: sp493/analysis_full/call_measures.csv, ai_core > 0. Firms with a measured call that quarter: {META['firms_lo']} to {META['firms_hi']}.")
    fig.tight_layout(rect=(0, 0.035, 1, 0.915))
    fig.savefig(ASSETS / "fig_b_firms_with_core_ai.png")
    plt.close(fig)


def fig_c(plt, rows):
    qs = [r["quarter"] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    x = quarter_axis(ax, qs)
    g, a = [r["all_generative_pct"] for r in rows], [r["all_agents_pct"] for r in rows]
    ax.plot(x, g, color=C_GEN, lw=2, marker="o", ms=4.5, label="Generative AI vocabulary")
    ax.plot(x, a, color=C_AGENT, lw=2, marker="o", ms=4.5, label="Agent vocabulary")
    ax.set_xlim(-0.6, len(x) + 2.8)
    ax.set_ylim(0, max(g + a) * 1.15)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_ylabel("% of that quarter's core AI sentences")
    end_label(ax, x[-1], g[-1], f"Generative {g[-1]:.1f}%", dy=-3)
    end_label(ax, x[-1], a[-1], f"Agents {a[-1]:.1f}%")
    ig = max(range(len(g)), key=lambda i: g[i])
    ax.annotate(f"peak {g[ig]:.1f}%", (ig, g[ig]), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=MUTED)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.9), fontsize=9.5)
    titles(fig, ax, "Generative-AI wording peaked in 2023; agent wording passed it in 2025",
           "Share of core AI sentences that contain a generative term (generative, gen AI) or an agent term (agentic, AI agents, agents).",
           f"Source: {META['topic_core']:,} of {META['core']:,} core AI units (transcripts on this machine), read with run_measure.measure(); "
           "patterns from analysis_calls/04_network.py.")
    fig.tight_layout(rect=(0, 0.035, 1, 0.915))
    fig.savefig(ASSETS / "fig_c_generative_vs_agents.png")
    plt.close(fig)


def fig_d(plt, rows):
    secs = sorted([r for r in rows if not r["group"].startswith("S&P")], key=lambda r: r["post_pct"])
    fig, ax = plt.subplots(figsize=(10, 6.2))
    for i, r in enumerate(secs):
        ax.plot([r["pre_pct"], r["post_pct"]], [i, i], color="#cfcec8", lw=1.5, zorder=1)
        for k, color in (("pre", "#8a8983"), ("post", C_TECH)):
            ax.plot([r[f"{k}_ci_lo"], r[f"{k}_ci_hi"]], [i, i], color=color, lw=2.2, alpha=0.55, solid_capstyle="butt", zorder=2)
            ax.scatter([r[f"{k}_pct"]], [i], s=58, color=color, edgecolors=SURFACE, linewidths=1.5, zorder=3)
        ax.annotate(f"{r['pre_pct']:.2f}% → {r['post_pct']:.2f}%", (r["post_ci_hi"], i), xytext=(8, 0),
                    textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(secs)))
    ax.set_yticklabels([f"{r['group']} ({r['firms']})" for r in secs], color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.002, 30)
    ax.set_xticks([0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5])
    ax.set_xticklabels(["0.01%", "0.02%", "0.05%", "0.1%", "0.2%", "0.5%", "1%", "2%", "5%"])
    ax.minorticks_off()
    ax.set_xlabel("Core AI sentences, % of all sentences (log scale); bar = firm-bootstrap 95% CI")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.scatter([], [], s=58, color="#8a8983", label="Before ChatGPT (calls before 2022-11-30)")
    ax.scatter([], [], s=58, color=C_TECH, label="After")
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=2, fontsize=9.5)
    fig.suptitle("Core AI share rose in every sector; before and after intervals never overlap", x=0.012, y=0.985, ha="left",
                 fontsize=14.5, fontweight="bold")
    fig.text(0.012, 0.925, "Mean core AI sentence share by GICS sector, before vs after ChatGPT. Firms in parentheses.",
             ha="left", va="top", fontsize=10, color=MUTED)
    fig.text(0.012, 0.012, f"Source: call_measures.csv. CIs: firms resampled with replacement, {REPS:,} draws, seed {SEED}, "
             "percentile interval.", ha="left", va="bottom", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.035, 1, 0.915))
    fig.savefig(ASSETS / "fig_d_core_share_by_sector.png")
    plt.close(fig)


def fig_e(plt, rows):
    qs = [r["quarter"] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    x = quarter_axis(ax, qs, launch=False)
    bottom = [0] * len(rows)
    for name, color in SOURCES:
        v = [r[name] for r in rows]
        ax.bar(x, v, bottom=bottom, width=0.8, color=color, edgecolor=SURFACE, linewidth=1.2, label=name)
        bottom = [b + y for b, y in zip(bottom, v)]
    lx = qs.index("2022Q4") - 0.5
    ax.axvline(lx, color=INK, lw=1.2, ls=(0, (4, 3)))
    ax.annotate("ChatGPT released 2022-11-30", (lx, 1.0), xycoords=("data", "axes fraction"), xytext=(5, 3),
                textcoords="offset points", ha="left", va="bottom", fontsize=9, color=INK)
    ax.set_ylim(0, 520)
    ax.set_ylabel("Measured calls")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=9.5, reverse=True)
    titles(fig, ax, "The transcript source changes over the period",
           "Motley Fool supplies most early calls and stops in 2025 Q1; ROIC and MarketBeat supply most later calls.",
           f"Source: call_measures.csv, source_tier and secondary_site. {META['calls']:,} measured calls. "
           "Other secondary = stockanalysis.com and other open sites.")
    fig.tight_layout(rect=(0, 0.035, 1, 0.915))
    fig.savefig(ASSETS / "fig_e_source_mix.png")
    plt.close(fig)


# ---------------------------------------------------------------- recount (reads transcripts; writes nothing)
def _count_call(job):
    use, folder = job
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
    import run_measure as rm
    _, units = rm.measure(ROOT / use, folder)
    rx = _count_call.rx = getattr(_count_call, "rx", None) or [re.compile(p, re.I) for _, _, p in TOPICS]
    out = [0] * (len(TOPICS) + 1)
    for u in units:
        if u["kind"] == "ai" and not u["uncertain"]:
            out[0] += 1
            for i, r in enumerate(rx, 1):
                out[i] += bool(r.search(u["text"]))
    return out


def recount():
    from concurrent.futures import ProcessPoolExecutor
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
    import run_measure as rm
    rm.check_filter_hash()
    sector = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(ROOT / "sp493" / "universe.csv", encoding="utf-8"))}
    committed = {(r["ticker"], qkey(r["calendar_year"], r["calendar_quarter"])): r
                 for r in csv.DictReader(open(HERE / "call_measures.csv", encoding="utf-8"))}
    jobs, keys, skipped = [], [], []
    for r in csv.DictReader(open(rm.LEDGER, encoding="utf-8")):
        if r["eligibility_status"] != "eligible" or r["coverage_status"] not in rm.COMPLETE:
            continue
        canon = r["canonical_file"].replace("\\", "/")
        use = (r.get("encoding_repaired_file") or "").replace("\\", "/") or canon
        if not (ROOT / use).exists():
            use = canon
        if not (ROOT / use).exists():
            skipped.append(f"{r['ticker']} {qkey(r['calendar_year'], r['calendar_quarter'])}")
            continue
        jobs.append((use, Path(canon).parent.name))
        keys.append((r["ticker"], qkey(r["calendar_year"], r["calendar_quarter"])))
    with ProcessPoolExecutor() as ex:
        counts = list(ex.map(_count_call, jobs, chunksize=40))
    byq = collections.defaultdict(lambda: {"tech": [0, 0, 0], "nontech": [0, 0, 0]})
    bys = collections.defaultdict(lambda: {"pre": [0] * (len(TOPICS) + 1), "post": [0] * (len(TOPICS) + 1)})
    bad = 0
    for (ticker, q), c in zip(keys, counts):
        row = committed[(ticker, q)]
        bad += c[0] != int(row["ai_core"])
        sec = sector[ticker]
        t = byq[q]["tech" if sec == TECH else "nontech"]
        for i in range(3):
            t[i] += c[i]
        s = bys[sec]["post" if row["post_chatgpt"] == "1" else "pre"]
        for i, v in enumerate(c):
            s[i] += v
    print(f"# {len(jobs)} calls re-read; {bad} differ from call_measures.csv on ai_core", file=sys.stderr)
    print(f"# {len(skipped)} complete calls skipped, transcript not on this machine: {', '.join(skipped)}", file=sys.stderr)
    byq, bys = {k: byq[k] for k in sorted(byq)}, {k: bys[k] for k in sorted(bys)}
    print("TOPIC_BY_QUARTER = {")
    for k, v in byq.items():
        print(f"    {json.dumps(k)}: {json.dumps(v)},")
    print("}\nSECTOR_TOPIC = {")
    for k, v in bys.items():
        print(f"    {json.dumps(k)}: {{\"pre\": {json.dumps(v['pre'])},\n        \"post\": {json.dumps(v['post'])}}},")
    print("}")
    same = byq == TOPIC_BY_QUARTER and bys == SECTOR_TOPIC
    print("# stored counts in this file:", "identical" if same else "DIFFERENT (paste the tables above)", file=sys.stderr)
    return 0 if same and not bad else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recount-topics", action="store_true")
    if ap.parse_args().recount_topics:
        sys.exit(recount())
    rows = load()
    # the stored topic counts must describe the same data as call_measures.csv
    core_q = collections.Counter()
    for r in rows:
        core_q[(r["q"], r["group"])] += r["ai_core"]
    for q, v in TOPIC_BY_QUARTER.items():
        for g in ("tech", "nontech"):
            if v[g][0] > core_q[(q, g)]:
                sys.exit(f"stored topic counts are stale: {q} {g} has {v[g][0]} core units, call_measures.csv has "
                         f"{core_q[(q, g)]}. Run --recount-topics and paste its output into this file.")
    firms_q = collections.Counter(r["q"] for r in rows)
    META.update(calls=len(rows), firms=len({r["ticker"] for r in rows}), core=sum(core_q.values()),
                topic_core=sum(v[g][0] for v in TOPIC_BY_QUARTER.values() for g in v),
                firms_lo=min(firms_q.values()), firms_hi=max(firms_q.values()))
    if META["topic_core"] < META["core"]:
        print(f"note: stored topic counts cover {META['topic_core']:,} of {META['core']:,} core AI units "
              "(some transcripts were not on the machine that ran --recount-topics)")
    ASSETS.mkdir(parents=True, exist_ok=True)
    num = numbers(rows)
    for name, table in num.items():
        with open(ASSETS / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(table[0]))
            w.writeheader()
            w.writerows(table)
    plt = style()
    fig_a(plt, num["fig_a_core_share_by_quarter"])
    fig_b(plt, num["fig_b_firms_with_core_ai"])
    fig_c(plt, num["fig_c_generative_vs_agents"])
    fig_d(plt, num["fig_d_core_share_by_sector"])
    fig_e(plt, num["fig_e_source_mix"])
    print(f"wrote 5 figures and {len(num)} tables to {ASSETS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
