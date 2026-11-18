"""Fig 1b: the companies behind Fig 1's waves, one page per wave, by sector (asked for by Prof. Schloetzer on
2026-11-18: "who are the first 62 ... the 166 that aren't talking about it").

Reads   sp493/figures_nov13/data/01_firm_onsets.csv (written by make_figures.py: each firm's onset quarter and bucket)
        sp493/analysis_full/sentences.csv.gz when present (local only), to find the banks whose group comes from the
        "NIM" false positive; otherwise data/nim_group_moves.csv
Writes  sp493/figures_nov13/11_1_pre.png ... 11_5_never.png (figures() returns the same pages as vector figures)
        sp493/figures_nov13/data/firms_by_wave.csv   every firm: group, sector, name, ticker, onset quarter, post-ChatGPT
                                                    core-AI share, group without the NIM false positive
        sp493/figures_nov13/data/nim_group_moves.csv the 16 banks that change group without "NIM"
Groups are Fig 1's buckets: onset = first quarter from which the firm says >= 3 core-AI sentences on at least half of its
calls; before ChatGPT = onset by 2022 Q3; wave 1 = 2022 Q4 - 2023 Q2; steady joiners = 2023 Q3 - 2024 Q3;
wave 2 = 2024 Q4 - 2026 Q2; not yet = no onset.
Usage: python sp493/figures_nov13/make_wave_table.py
"""
import csv
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e6e5df"
LAUNCH = "#d23f3f"
FONT = "Helvetica Neue"
plt.rcParams.update({"font.family": FONT, "text.color": INK})

GROUPS = {"pre": ("Talking AI before ChatGPT", "regular by 2022 Q3"),
          "w1": ("Wave 1: the ChatGPT moment", "2022 Q4 – 2023 Q2"),
          "mid": ("Steady joiners", "2023 Q3 – 2024 Q3"),
          "w2": ("Wave 2: the agents era", "2024 Q4 – 2026 Q2"),
          "never": ("Not a regular topic yet", "no onset through 2026 Q2")}
SECTORS = ["Information Technology", "Communication Services", "Financials", "Consumer Discretionary", "Health Care",
           "Industrials", "Real Estate", "Consumer Staples", "Energy", "Utilities", "Materials"]
def nim_moves(rows):
    """Firms whose Fig 1 group changes once sentences flagged only by 'NIM' (net interest margin) are dropped.
    Recomputed from sentences.csv.gz (local only) when present, with Fig 1's exact onset rule; else read from the
    committed data/nim_group_moves.csv."""
    import gzip
    import re
    out_csv = DATA / "nim_group_moves.csv"
    sent = HERE.parent / "analysis_full" / "sentences.csv.gz"
    if not sent.exists():
        return {r["ticker"]: r["group_without_nim"] for r in csv.DictReader(open(out_csv, encoding="utf-8"))}
    csv.field_size_limit(10 ** 8)
    Q = [f"{y}Q{q}" for y in range(2021, 2027) for q in range(1, 5)][:22]
    QI = {q: i for i, q in enumerate(Q)}
    nim = re.compile(r"\bNIMs?\b")
    other = re.compile(r"\bAI\b|artificial intelligence|machine learning|generative", re.I)
    clean, quarters = {}, {}
    with gzip.open(sent, "rt", encoding="utf-8") as f:
        for u in csv.DictReader(f):
            k = (u["ticker"], QI[f'{u["calendar_year"]}Q{u["calendar_quarter"]}'])
            quarters.setdefault(u["ticker"], set()).add(k[1])
            if u["kind"] != "ai" or u["uncertain"] == "1":
                continue
            terms = [t for t in u["terms"].split(";") if t]
            if not (nim.search(u["text"]) and len(terms) == 1 and not other.search(u["text"])):
                clean[k] = clean.get(k, 0) + 1

    def bucket(t):
        qs = sorted(quarters.get(t, ()))
        hit = [clean.get((t, q), 0) >= 3 for q in qs]
        for i in range(len(hit)):
            if hit[i] and sum(hit[i:]) / len(hit[i:]) >= 0.5:
                o = qs[i]
                return "pre" if o <= QI["2022Q3"] else "w1" if o <= QI["2023Q2"] else "mid" if o <= QI["2024Q3"] else "w2"
        return "never"
    moves = {r["ticker"]: bucket(r["ticker"]) for r in rows}
    moves = {t: b for t, b in moves.items() if b != next(r["bucket"] for r in rows if r["ticker"] == t)}
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "group_in_fig1", "group_without_nim"])
        for t, b in sorted(moves.items()):
            w.writerow([t, next(r["bucket"] for r in rows if r["ticker"] == t), b])
    return moves


def load():
    rows = list(csv.DictReader(open(DATA / "01_firm_onsets.csv", encoding="utf-8")))
    for r in rows:
        r["post_mean"] = float(r["post_mean"]) if r["post_mean"] not in ("", "nan") else 0.0
        r["name"] = " ".join(r["name"].replace(" .", "").split())      # e.g. 'Vistra Corp .' in the universe file
    return rows


def write_csv(rows):
    order = list(GROUPS)
    out = sorted(rows, key=lambda r: (order.index(r["bucket"]), SECTORS.index(r["sector"]), -r["post_mean"]))
    with open(DATA / "firms_by_wave.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "group_window", "sector", "company", "ticker", "tech_sector", "onset_quarter",
                    "post_chatgpt_core_ai_share_pct", "group_without_NIM_false_positives"])
        for r in out:
            label, window = GROUPS[r["bucket"]]
            w.writerow([label, window, r["sector"], r["name"], r["ticker"], r["tech"], r["onset_quarter"],
                        round(r["post_mean"], 3), GROUPS[r.get("nim_bucket", r["bucket"])][0]])


# ---------------------------------------------------------------- short, recognizable company names for the chips
_SUF = [r" \(The\)$", r" \(Class [A-C]\)$", r",? Inc\.?$", r" Incorporated$", r" Corporation$", r" Corp\.?$",
        r" Companies$", r" Company$", r" plc$", r",? Ltd\.?$", r" Limited$", r" & Co\.?$", r" Co\.$", r" Holdings$",
        r" Group$", r" Technologies$", r" N\.V\.$"]
SHORT = {   # where cutting to the first words would be ambiguous or wrong
    "AIG": "AIG", "FIS": "FIS", "ICE": "ICE", "IFF": "IFF", "ADP": "ADP", "AMD": "AMD", "UPS": "UPS", "WTW": "WTW",
    "PEG": "PSEG", "HPE": "HP Enterprise", "HBAN": "Huntington Bank", "HII": "Huntington Ingalls",
    "HON": "Honeywell Tech", "HONA": "Honeywell Aero", "CEG": "Constellation Energy", "STZ": "Constellation Brands",
    "CFG": "Citizens Financial", "NWSA": "News Corp", "IBKR": "Interactive Brokers", "ISRG": "Intuitive Surgical",
    "PFG": "Principal Financial", "SO": "Southern Co.", "CINF": "Cincinnati Financial", "WST": "West Pharma",
    "MAA": "Mid-America Apt.", "EW": "Edwards Lifesciences", "IP": "International Paper", "PKG": "Packaging Corp.",
    "COO": "Cooper Cos.", "ARE": "Alexandria RE", "AJG": "Gallagher", "SWK": "Stanley B&D", "LLY": "Eli Lilly",
    "ITW": "Illinois Tool Works", "CMG": "Chipotle", "EIX": "Edison Intl", "AEP": "AEP", "LYV": "Live Nation",
}


def short_name(r):
    import re
    if r["ticker"] in SHORT:
        return SHORT[r["ticker"]]
    n = r["name"]
    for _ in range(3):
        for p in _SUF:
            n = re.sub(p, "", n)
    w = n.split()
    while len(" ".join(w)) > 17 and len(w) > 1:
        w.pop()
    while len(w) > 1 and w[-1] in ("&", "of", "and"):
        w.pop()
    return " ".join(w)


G_COL = {"pre": "#6f1d55", "w1": "#b02f4a", "mid": "#dc5a35", "w2": "#f2913e", "never": "#d9d8d1"}   # deck HEAT ramp
# ---------------------------------------------------------------- one readable page per wave (names at slide size)
WAVE_TEXT = {
    "pre": ("Already talking about AI before ChatGPT", "AI was a regular topic on their calls by 2022 Q3."),
    "w1": ("Wave 1: the ChatGPT moment", "AI became a regular topic on calls held from late 2022 to mid-2023."),
    "mid": ("Steady joiners", "AI became a regular topic between 2023 Q3 and 2024 Q3."),
    "w2": ("Wave 2: the agents era", "AI became a regular topic between 2024 Q4 and 2026 Q2."),
    "never": ("Not a regular topic yet", "Through 2026 Q2, AI has not become a regular topic on their calls."),
}


def wave_page(rows, k, idx, total):
    from matplotlib.patches import FancyBboxPatch
    from matplotlib.colors import to_rgba
    W, left, right, label_w = 16.0, 0.5, 0.5, 2.35
    per, gx, gy, chh = 9, 0.08, 0.09, 0.34
    cw = (W - left - right - label_w - (per - 1) * gx) / per
    members = [r for r in rows if r["bucket"] == k]
    secs = [s for s in SECTORS if any(r["sector"] == s for r in members)]
    none = [s for s in SECTORS if s not in secs]
    lines = {s: -(-sum(r["sector"] == s for r in members) // per) for s in secs}
    row_h = {s: max(0.62, lines[s] * (chh + gy) - gy + 0.3) for s in secs}
    top = 1.95
    H = top + sum(row_h.values()) + (0.4 if none else 0) + 0.95
    fig = plt.figure(figsize=(W, H), facecolor=SURFACE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    t = lambda x, y, txt, **kw: ax.text(x, y, txt, va=kw.pop("va", "top"), **kw)
    t(left, 0.34, f"FIG 1B · WHO IS IN EACH WAVE ({idx} OF {total})", fontsize=10, fontweight="bold", color=LAUNCH)
    t(W - right, 0.34, "AI-WASHING PROJECT  ·  S&P 493 EXPANSION  ·  NOV 18, 2026", fontsize=9, color=MUTED, ha="right")
    ax.add_patch(FancyBboxPatch((left, 0.68), 0.3, 0.3, boxstyle="round,pad=0,rounding_size=0.05", fc=G_COL[k], ec="none"))
    head, sub = WAVE_TEXT[k]
    t(left + 0.45, 0.62, f"{head}: {len(members)} companies", fontsize=24, fontweight="bold")
    order_note = ("Most AI talk after ChatGPT first; stronger color = more AI talk." if k != "never"
                  else "Ordered from most to least AI talk, so the first names are closest to joining.")
    t(left, 1.2, f"{sub} {order_note}", fontsize=13, color=INK2)
    y = top
    ax.plot([left, W - right], [y - 0.1, y - 0.1], color=GRID, lw=0.9)
    for s in secs:
        cell = sorted((r for r in members if r["sector"] == s), key=lambda r: -r["post_mean"])
        total_s = sum(1 for r in rows if r["sector"] == s)
        t(left, y + 0.1, s, fontsize=11.5, fontweight="bold")
        t(left, y + 0.36, f"{len(cell)} of {total_s} firms", fontsize=9.5, color=MUTED)
        for i, r in enumerate(cell):
            cx = left + label_w + (i % per) * (cw + gx)
            cy = y + 0.08 + (i // per) * (chh + gy)
            if k == "never":
                fc, tc = G_COL[k], INK
            else:
                a = 0.3 + 0.7 * min(1.0, r["post_mean"] / 4.0)
                fc = to_rgba(G_COL[k], a)
                tc = "white" if (a > 0.6 and k in ("pre", "w1", "mid")) else INK
            nim = "nim_bucket" in r
            ax.add_patch(FancyBboxPatch((cx, cy), cw, chh, boxstyle="round,pad=0,rounding_size=0.06", fc=fc,
                                        ec=INK if nim else "none", lw=1.0, ls=(0, (3, 2)) if nim else "solid"))
            ax.text(cx + cw / 2, cy + chh / 2 + 0.008, short_name(r) + (" †" if nim else ""), fontsize=9.6,
                    fontweight="bold", color=tc, ha="center", va="center")
        y += row_h[s]
        ax.plot([left, W - right], [y - 0.08, y - 0.08], color=GRID, lw=0.7)
    if none:
        t(left, y + 0.02, "None in this group from: " + ", ".join(none) + ".", fontsize=10, color=MUTED)
    foot = ("\"Regular topic\": ≥3 core-AI sentences on a call, and on at least half of the firm's calls after that "
            "(Fig 1's definition). Onsets in the last two quarters rest on one or two calls. The Mag 7 are studied "
            "separately and not shown. Tickers: data/firms_by_wave.csv.")
    if any("nim_bucket" in r for r in members):
        foot += ("\n† Dashed: banks whose group comes from \"NIM\" (net interest margin), which our dictionary also "
                 "matches as NVIDIA's NIM. Without it they move to a later group. Corrected figures to follow.")
    t(left, H - 0.72, foot, fontsize=9, color=MUTED, linespacing=1.5)
    return fig


def with_nim(rows):
    for t, b in nim_moves(rows).items():
        next(r for r in rows if r["ticker"] == t)["nim_bucket"] = b
    return rows


def figures():
    rows = with_nim(load())
    keys = list(GROUPS)
    return [(f"11_{i + 1}_{k}", wave_page(rows, k, i + 1, len(keys))) for i, k in enumerate(keys)]


def main():
    rows = with_nim(load())
    assert len(rows) == 487 and {r["sector"] for r in rows} == set(SECTORS)
    write_csv(rows)
    out = []
    for tag, fig in figures():
        fig.savefig(HERE / f"{tag}.png", dpi=170, facecolor=SURFACE)
        plt.close(fig)
        out.append(f"{tag}.png")
    print("wrote", ", ".join(out), "and data/firms_by_wave.csv")


if __name__ == "__main__":
    main()
