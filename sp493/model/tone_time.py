"""Is positive AI talk about the future? The v2 model's last step (SP493_MODEL=v2), in three views.

1. The coders (no model). The tone sample's own codes: of AI sentences with each tone, how many describe something
   realized, planned or hypothetical. Each stratum of the sample is weighted by its population, so the shares are for
   the whole population the sample was drawn from (sentences both the keyword filter and run 1 call AI), with a 95%
   interval from resampling coded sentences within strata. 175 sentences, so the intervals are wide.
2. The model, every sentence. Among the sentences v2 calls AI (P >= 0.5), tone crossed with time and with actuality:
   each sentence counts P(tone) x P(time), so "future among positive" is the future share of positive AI talk.
   Next to it, the same time shares for all other sentences. By period.
3. Calls. Does a call with more positive AI talk also talk more about the future in the rest of the call?
   x = positive AI talk as a share of the call's sentences; y = mean P(future) over the call's non-AI sentences, so
   no sentence is in both. Correlations over calls: plain, within firm (each firm's averages taken out), and within
   firm and quarter (the market-wide path of each quarter taken out too), with 95% intervals from resampling firms.
   A correlation is a description: it does not show that one causes the other.
tone and actuality are validated against human codes (eval_report.md). time is trained from rules alone until the
time sheet is coded: until then its numbers are exploratory, and the report says so.

Reads   out/v2/human_labels/human_labels.csv; and when they exist out/v2/scores/probs.npy, out/windows/meta.csv.gz,
        sp493/universe.csv, results_v2/call_scores.csv, eval_metrics.json, corrected_estimates.csv. Views 2 and 3
        stop if the evaluated model was tested on a different number of time codes than the labels file holds.
Writes  results_v2/tone_time.md and tone_time.csv (numbers only, no text: safe to commit)
Usage:  SP493_MODEL=v2 python sp493/model/tone_time.py [--smoke]
        Before the model is trained it writes view 1 alone.
"""
import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows as W  # noqa: E402
from config import HEADS, HUMAN_LABELS, MODEL, RESULTS, ROOT, RUN_DIR, SCORES  # noqa: E402

TONES, ACTS = HEADS["tone"], HEADS["actuality"]
PERIODS = {"all": None, "before ChatGPT": "pre", "after ChatGPT": "post"}
pct = lambda x: "" if x is None or np.isnan(x) else f"{x:.0%}"  # noqa: E731


def stratified(cells, pop, num, den, reps=2000, seed=20261212):
    """sum(num) / sum(den) over the population, from a sample stratified by cells (pop = each item's stratum size),
    with a 95% bootstrap interval (items resampled within their stratum). (estimate, low, high)."""
    cells, num, den = np.asarray(cells), np.asarray(num, dtype=float), np.asarray(den, dtype=float)
    groups = [np.flatnonzero(cells == c) for c in np.unique(cells)]
    w = np.empty(len(cells))
    for g in groups:
        w[g] = float(pop[g[0]]) / len(g)

    def est(i):
        d = np.sum(w[i] * den[i])
        return np.sum(w[i] * num[i]) / d if d else np.nan
    rng = np.random.default_rng(seed)
    draws = [est(np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])) for _ in range(reps)]
    lo, hi = np.nanquantile(draws, [0.025, 0.975]) if not np.all(np.isnan(draws)) else (np.nan, np.nan)
    return float(est(np.arange(len(cells)))), float(lo), float(hi)


def effective_n(cells, pop, mask):
    """How many equally weighted sentences the weighted sentences in mask are worth: (sum w)^2 / sum w^2, with the
    weights stratified() uses. Strata differ in size, so two sentences can carry most of a share's weight."""
    cells, mask = np.asarray(cells), np.asarray(mask, dtype=bool)
    w = np.zeros(len(cells))
    for c in np.unique(cells):
        g = np.flatnonzero(cells == c)
        w[g] = float(pop[g[0]]) / len(g)
    w = w[mask]
    return float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else 0.0


def coders(folder):
    """View 1. (markdown lines, csv rows)."""
    rows = [r for r in csv.DictReader(open(folder / "human_labels.csv", encoding="utf-8")) if r["task"] == "tone"]
    used = [r for r in rows if r["about_ai"] == "0" or (r["about_ai"] == "1" and r["tone"] and r["actuality"])]
    if not used:
        return ["## 1. What the coders found", "", "No tone-sample codes in the labels file.", ""], []
    md = ["## 1. What the coders found (no model)", "",
          f"{len(used)} of the tone sample's {len(rows)} sentences carry an agreed tone and actuality (or are not about "
          "AI). Shares are weighted to the population the sample stands for; the interval is for the last column. "
          "The strata differ in size, so a few sentences can carry most of a row's weight: a row whose weighted "
          "sentences are worth fewer than 5 equally weighted ones says \"too few to say\".", "",
          "| period | tone of the AI sentence | coded | share of AI talk | realized | planned | hypothetical | "
          "planned or hypothetical (95% interval) |", "|---|---|---:|---:|---:|---:|---:|---|"]
    out = []
    for period, tag in PERIODS.items():
        it = [r for r in used if tag is None or r["cell"].split("|")[1] == tag]
        if len(it) < 5:
            continue
        cells, pop = [r["cell"] for r in it], [float(r["cell_population"]) for r in it]
        ai = np.array([r["about_ai"] == "1" for r in it])
        every = [r for r in rows if r["about_ai"] in ("0", "1") and (tag is None or r["cell"].split("|")[1] == tag)]
        ai_share = stratified([r["cell"] for r in every], [float(r["cell_population"]) for r in every],
                              np.array([r["about_ai"] == "1" for r in every]), np.ones(len(every)))
        out.append(["coders", period, "all", "about_ai_share_of_population", *ai_share, len(every)])  # needs about_ai only
        for t in TONES + ["any"]:
            is_t = ai & np.array([t == "any" or r["tone"] == t for r in it])
            share = stratified(cells, pop, is_t, ai)
            acts = {a: stratified(cells, pop, is_t & np.array([r["actuality"] == a for r in it]), is_t) for a in ACTS}
            unreal = stratified(cells, pop, is_t & np.array([r["actuality"] in ("planned", "hypothetical") for r in it]), is_t)
            n, n_eff = int(is_t.sum()), effective_n(cells, pop, is_t)
            out.append(["coders", period, t, "share_of_ai_talk", *share, n])
            out.append(["coders", period, t, "effective_n", n_eff, "", "", n])
            if n_eff < 5:                                        # too few sentences to split three ways
                md.append(f"| {period} | {t} | {n} | {pct(share[0])} | | | | too few to say |")
                continue
            out += [["coders", period, t, f"{a}_share", *acts[a], n] for a in ACTS]
            out.append(["coders", period, t, "planned_or_hypothetical_share", *unreal, n])
            md.append(f"| {period} | {t} | {n} | {pct(share[0])} | " + " | ".join(pct(acts[a][0]) for a in ACTS)
                      + f" | {pct(unreal[0])} ({pct(unreal[1])} to {pct(unreal[2])}) |")
    return md + [""], out


def window_flags(n):
    """(after ChatGPT?, tech firm?) per window, for the first n windows."""
    tech = {r["ticker"] for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))
            if r["gics_sector"] == "Information Technology"}
    post, is_tech = np.zeros(n, dtype=bool), np.zeros(n, dtype=bool)
    csv.field_size_limit(10 ** 8)
    with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if i >= n:
                break
            post[i], is_tech[i] = r["post_chatgpt"] == "1", r["ticker"] in tech
    return post, is_tech


def sentences(probs, validated):
    """View 2. (markdown lines, csv rows)."""
    cols = [f"{h}:{c}" for h in HEADS for c in HEADS[h]]
    j = {c: i for i, c in enumerate(cols)}
    p = np.asarray(probs, dtype=np.float32)
    post, _ = window_flags(len(p))
    ai = p[:, j["about_ai:1"]] >= 0.5
    time = p[:, [j[f"time:{c}"] for c in HEADS["time"]]].astype(np.float64)
    act = p[:, [j[f"actuality:{c}"] for c in ACTS]].astype(np.float64)
    tone = p[:, [j[f"tone:{c}"] for c in TONES]].astype(np.float64)
    md = ["## 2. What the model says about every sentence", "",
          "Among the sentences v2 calls AI, each counted by its tone probability. time: "
          + (f"tested against {validated:,} human codes (eval_report.md)." if validated
             else "**trained from rules only, not validated: exploratory.**"),
          "", "| period | sentences | count | future | present | past | realized | planned | hypothetical |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    out = []
    for period, tag in PERIODS.items():
        k = np.ones(len(p), dtype=bool) if tag is None else post == (tag == "post")
        groups = [(f"{t} AI talk", k & ai, tone[:, i]) for i, t in enumerate(TONES)]
        groups += [("all AI talk", k & ai, np.ones(len(p))), ("everything else", k & ~ai, np.ones(len(p)))]
        for name, m, wgt in groups:
            w = wgt[m]
            if not w.sum():
                continue
            tm = (time[m] * w[:, None]).sum(0) / w.sum()
            am = (act[m] * w[:, None]).sum(0) / w.sum() if name != "everything else" else [np.nan] * len(ACTS)
            out += [["model", period, name, f"time_{c}_share", float(v), "", "", int(round(w.sum()))]
                    for c, v in zip(HEADS["time"], tm)]
            out += [["model", period, name, f"{c}_share", float(v), "", "", int(round(w.sum()))]
                    for c, v in zip(ACTS, am) if not np.isnan(v)]
            md.append(f"| {period} | {name} | {int(round(w.sum())):,} | " + " | ".join(pct(v) for v in [*tm, *am]) + " |")
    return md + [""], out


def demean(v, *by):
    """v with each grouping's means taken out (alternating, so two groupings both end up at zero mean)."""
    v = v.astype(float).copy()
    for _ in range(25 if len(by) > 1 else 1):
        for g in by:
            _, inv = np.unique(g, return_inverse=True)
            v -= (np.bincount(inv, weights=v) / np.bincount(inv))[inv]
    return v


def pearson(x, y):
    x, y = x - x.mean(), y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d else np.nan


def ranks(v):
    order = np.argsort(v, kind="stable")
    r = np.empty(len(v))
    r[order] = np.arange(len(v))
    _, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
    return (np.bincount(inv, weights=r) / cnt)[inv]              # ties share their average rank


def by_firm_ci(firm, stat, reps=1000, seed=20261212):
    groups = [np.flatnonzero(firm == f) for f in np.unique(firm)]
    rng = np.random.default_rng(seed)
    draws = [stat(np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))])) for _ in range(reps)]
    return [float(v) for v in np.nanquantile(draws, [0.025, 0.975])]


def calls(path, validated):
    """View 3. (markdown lines, csv rows)."""
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["time_future_share_of_non_ai"] != ""]
    n = np.array([float(r["sentences"]) for r in rows])
    n_ai = np.array([float(r["ai_sentences"]) for r in rows])
    num = lambda c: np.array([float(r[c]) if r[c] != "" else np.nan for r in rows])  # noqa: E731
    pos_share = np.nan_to_num(num("tone_positive_share_of_ai"))
    x = n_ai * pos_share / n                                     # positive AI talk as a share of the call
    y = num("time_future_share_of_non_ai")
    firm = np.array([r["ticker"] for r in rows])
    quarter = np.array([r["calendar_year"] + "Q" + r["calendar_quarter"] for r in rows])
    post, tech = np.array([r["post_chatgpt"] == "1" for r in rows]), np.array([r["tech"] == "1" for r in rows])
    md = ["## 3. Calls: positive AI talk and talk about the future in the rest of the call", "",
          "x = positive AI talk as a share of the call's sentences; y = future share of the call's non-AI sentences. "
          + ("" if validated else "**y and every other future share in this section come from the time head, which is "
             "trained from rules only and not validated: exploratory.** ")
          + "A correlation does not show cause.", "",
          "| calls | calls | firms | correlation | within firm | within firm and quarter | rank correlation |",
          "|---|---:|---:|---|---|---|---:|"]
    out = []
    for name, k in (("all", np.ones(len(rows), dtype=bool)), ("before ChatGPT", ~post), ("after ChatGPT", post),
                    ("tech", tech), ("non-tech", ~tech)):
        if k.sum() < 30:
            continue
        xs, ys, f = x[k], y[k], firm[k]
        cell = []
        for label, a, b in (("pearson", xs, ys), ("within_firm", demean(xs, f), demean(ys, f)),
                            ("within_firm_and_quarter", demean(xs, f, quarter[k]), demean(ys, f, quarter[k]))):
            r, (lo, hi) = pearson(a, b), by_firm_ci(f, lambda i, a=a, b=b: pearson(a[i], b[i]))
            out.append(["calls", name, "positive AI talk vs future talk elsewhere", label, r, lo, hi, int(k.sum())])
            cell.append(f"{r:+.2f} ({lo:+.2f} to {hi:+.2f})")
        rho = pearson(ranks(xs), ranks(ys))
        out.append(["calls", name, "positive AI talk vs future talk elsewhere", "spearman", rho, "", "", int(k.sum())])
        md.append(f"| {name} | {int(k.sum()):,} | {len(np.unique(f)):,} | " + " | ".join(cell) + f" | {rho:+.2f} |")
    some = n_ai > 0
    edges = np.quantile(x[some], [0.25, 0.5, 0.75]) if some.sum() >= 8 else []
    bins = [("no AI talk", ~some)] + ([(f"AI talk, quarter {q + 1} of positive AI talk", some & (np.searchsorted(edges, x) == q))
                                       for q in range(4)] if len(edges) else [])
    fut_ai, unreal = num("time_future_share_of_ai"), (num("positive_unrealized_share_of_ai")
                                                       if "positive_unrealized_share_of_ai" in rows[0] else None)
    md += ["", "| calls | calls | positive AI talk (share of call) | future share, rest of call | "
           "future share, AI talk | of positive AI talk: not yet realized |", "|---|---:|---:|---:|---:|---:|"]
    for name, k in bins:
        if not k.sum():
            continue
        positive = np.sum(pos_share[k] * n_ai[k])               # positive AI sentences in these calls
        glaze = np.nansum(unreal[k] * n_ai[k]) / positive if unreal is not None and positive else np.nan
        vals = [float(x[k].mean()), float(np.nanmean(y[k])),
                float(np.nanmean(fut_ai[k])) if name != "no AI talk" else np.nan, float(glaze)]
        out += [["calls", name, "bin means", m, v, "", "", int(k.sum())]
                for m, v in zip(("positive_ai_talk_share", "future_share_rest_of_call", "future_share_ai_talk",
                                 "unrealized_share_of_positive_ai_talk"), vals) if not np.isnan(v)]
        md.append(f"| {name} | {int(k.sum()):,} | {vals[0]:.2%} | {pct(vals[1])} | {pct(vals[2])} | {pct(vals[3])} |")
    enough = n_ai >= 5                                           # calls with enough AI talk to have a tone mix
    if enough.sum() >= 30:
        a, b, f = pos_share[enough], fut_ai[enough], firm[enough]
        r, (lo, hi) = pearson(a, b), by_firm_ci(f, lambda i: pearson(a[i], b[i]))
        out.append(["calls", "calls with 5+ AI sentences", "positive share of AI talk vs future share of AI talk",
                    "pearson", r, lo, hi, int(enough.sum())])
        md += ["", f"Inside AI talk ({int(enough.sum()):,} calls with 5 or more AI sentences): the positive share of a "
               f"call's AI talk and its future share correlate {r:+.2f} ({lo:+.2f} to {hi:+.2f})."
               + ("" if validated else " Exploratory: the future share is the unvalidated time head's.")]
    return md + [""], out


def corrected_lines(path):
    """The tone sample's corrected estimates (score_corpus.py), and the ratio they imply."""
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["measure"].endswith("_of_tone_frame")]
    if not rows:
        return []
    md = ["## Corrected estimates for the tone sample's population (model + coders, DSL)", "",
          "Shares of all sentences both the keyword filter and run 1 call AI. From results_v2/corrected_estimates.csv.", "",
          "| measure | group | period | model only | corrected (95% interval) | coded |", "|---|---|---|---:|---|---:|"]
    get = {(r["measure"], r["group"], r["period"]): r for r in rows}
    for r in rows:
        md.append(f"| {r['measure'].replace('_share_of_tone_frame', '').replace('_', ' ')} | {r['group']} | {r['period']} | "
                  f"{float(r['model_only']):.1%} | {float(r['corrected']):.1%} ({float(r['ci_lo']):.1%} to "
                  f"{float(r['ci_hi']):.1%}) | {r['coded_sentences']} |")
    md.append("")
    for (m, g, per), r in get.items():
        base = get.get(("positive_ai_share_of_tone_frame", g, per))
        if m == "positive_unrealized_ai_share_of_tone_frame" and base and float(base["corrected"]) > 0:
            md.append(f"- {g}, {per}: {float(r['corrected']) / float(base['corrected']):.0%} of positive AI talk is about "
                      "something planned or hypothetical (corrected shares divided; no interval).")
    return md + [""]


def main():
    if MODEL != "v2":
        sys.exit("tone_time.py is the v2 model's report: run it with SP493_MODEL=v2")
    smoke = "--smoke" in sys.argv
    pre = "smoke_" if smoke else ""
    folder = RUN_DIR / "human_labels_smoke" if smoke else HUMAN_LABELS
    coded = Counter(h for r in csv.DictReader(open(folder / "human_labels.csv", encoding="utf-8")) for h in HEADS if r.get(h))
    validated = coded["time"]                                    # how many human time codes (0: rules only)
    md = ["# Is positive AI talk about the future? (v2 model)", "",
          "Human-coded sentences each head learns from: " + ", ".join(f"{h} {coded[h]:,}" for h in HEADS)
          + ". A head with 0 is trained from rules only and is not validated (eval_report.md).", ""]
    part, table = coders(folder)
    md += part
    probs_path, calls_path = SCORES / f"{pre}probs.npy", RESULTS / f"{pre}call_scores.csv"
    if probs_path.exists() and calls_path.exists():
        metrics = RESULTS / f"{pre}eval_metrics.json"            # what the scored model was tested on (evaluate.py)
        tested = json.loads(metrics.read_text()).get("time", {}).get("n", 0) if metrics.exists() else 0
        if tested != validated:
            sys.exit(f"the labels file has {validated} human time codes, but the evaluated model was tested on {tested}: "
                     "rerun finetune.py --stage human, evaluate.py and score_corpus.py first")
        for part, rows in (sentences(np.load(probs_path, mmap_mode="r"), validated), calls(calls_path, validated)):
            md += part
            table += rows
        if (RESULTS / "corrected_estimates.csv").exists() and not smoke:
            md += corrected_lines(RESULTS / "corrected_estimates.csv")
    else:
        md += ["Views 2 and 3 need the trained model's scores (score_corpus.py): not there yet.", ""]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{pre}tone_time.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(RESULTS / f"{pre}tone_time.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["view", "group", "subject", "measure", "value", "ci_lo", "ci_hi", "n"])
        w.writerows([[*r[:4], *(round(v, 5) if isinstance(v, float) and not np.isnan(v) else ("" if isinstance(v, float) else v)
                                 for v in r[4:7]), r[7]] for r in table])
    print("\n".join(md))


if __name__ == "__main__":
    main()
