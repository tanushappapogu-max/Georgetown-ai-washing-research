"""Human labels -> one training row per coded sentence, linked to its window. Run when the coded sheets come back.

Task 1 (900 sentences, about AI or not): the two coders' copies of sample.csv (sample_labels_*.csv), and an
          adjudicated file if there is one. The gold label is decided exactly as sp493/validation/score.py does
          (adjudicated value, else the coders' agreed value; disagreements and "unclear" are left out).
Task 1, v2 (--v2): the 900-sentence sheet the coders actually got on 2026-11-21 (validation_sample_v2_coding.csv),
          which is not sample.csv. Columns sample_id, sentence, about_AI, tone, coder. One coder (Prof. Schloetzer), so
          that coder's label is the gold label; if a second independent sheet ever comes, pass both and only the labels
          they agree on are used. Tone on AI sentences trains the tone head too. The hidden key is sample_v2_key.csv,
          rebuilt by sp493/validation/build_v2_key.py; sentences outside the S&P 493 (12, Mag 7) are left out.
Task 2 (400 AI sentences: tone, specificity, actuality, plus about_ai): coder A's and B's sheets and an optional
          adjudicated sheet, gold labels exactly as sp493/validation/score_ai_talk.py decides them.

Linking to windows. The keys name each item's source sentence (source_unit_id), but 118 task-1 ids point to shifted
text since the 2026-11-11 page-footer fix in run_measure.py. So every item is matched by the text the coders saw:
first the same text inside the same call, then the key's unit id, then the closest text in the call (>= 0.9
similarity). The report says how many items each way matched; anything unmatched is listed and left out.

Reads   sp493/validation/sample_key.csv, sample.csv, ai_talk_key.csv, ai_talk_sheet_A/B.csv (for the texts)
        the returned sheets named on the command line, out/windows/ (windows.py) and sentences.csv.gz
Writes  out/human_labels/human_labels.csv   row, task, item, ticker, matched unit, how matched, weight, cell, fold,
                                            about_ai, tone, specificity, actuality (blank = not labeled)   local only
Usage:  python sp493/model/labels.py --v2 sp493/validation/labels/jason_v2_original.csv
        python sp493/model/labels.py --task1 sample_labels_C1.csv sample_labels_C2.csv [--task1-adjudicated F]
                                     [--task2 ai_talk_labels_A.csv ai_talk_labels_B.csv] [--task2-adjudicated F]
"""
import argparse
import csv
import difflib
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "validation"))
import windows as W  # noqa: E402
from config import HEADS, FinetuneConfig, OUT, ROOT, SENTENCES  # noqa: E402

VAL = ROOT / "sp493" / "validation"
OUTDIR = OUT / "human_labels"
FIELDS = ["row", "task", "item", "ticker", "unit_id", "matched_by", "weight", "cell", "fold",
          "about_ai", "tone", "specificity", "actuality"]


def norm(text):
    return " ".join(W.clean(text or "").split()).lower()


def fold_of(ticker, k):
    """Stable fold per firm, so a firm's sentences are never split between training and test."""
    return int(hashlib.sha256(ticker.encode()).hexdigest(), 16) % k


def task1_items(label_files, adjudicated):
    import score as S
    gold, unresolved, unclear = S.gold_labels(S.load_labels(list(label_files) + ([adjudicated] if adjudicated else [])))
    key = {r["unit_id"]: r for r in csv.DictReader(open(VAL / "sample_key.csv", encoding="utf-8"))}
    text = {r["unit_id"]: r["text"] for r in csv.DictReader(open(VAL / "sample.csv", encoding="utf-8"))}
    items = []
    for vid, y in gold.items():
        k = key[vid]
        items.append({"task": 1, "item": vid, "ticker": k["ticker"], "source_unit_id": k["source_unit_id"],
                      "text": text.get(vid, ""), "weight": k["weight"],
                      "cell": f"{k['period']}|{k['source_tier']}|{k['filter_tier']}", "about_ai": str(y)})
    return items, {"task1_gold": len(gold), "task1_unresolved": unresolved, "task1_unclear": unclear}


def v2_items(sheets, key_path=VAL / "sample_v2_key.csv"):
    """The v2 sheet(s) as task-1 items. One sheet: its labels are gold. Several: only the labels all of them agree on."""
    import score as S
    key = {r["unit_id"]: r for r in csv.DictReader(open(key_path, encoding="utf-8"))}
    read = [{r["sample_id"].strip(): r for r in csv.DictReader(open(p, encoding="utf-8-sig", newline=""))} for p in sheets]
    if not all(set(sheet) == set(key) for sheet in read):
        sys.exit("the sheet's sample_ids are not the key's: run sp493/validation/build_v2_key.py on this sheet first")
    items, rep = [], Counter()
    for sid, k in key.items():
        ai = {S.norm(sheet[sid]["about_AI"]) for sheet in read}
        tone = {sheet[sid]["tone"].strip().lower() for sheet in read}
        if None in ai:
            rep["blank"] += 1
        elif len(ai) > 1:
            rep["coders disagree"] += 1
        elif ai == {S.UNCLEAR}:
            rep["unclear"] += 1
        elif not k["source_unit_id"]:
            rep["not in the S&P 493"] += 1
        else:
            y = ai.pop()
            tone = tone.pop() if y == S.YES and len(tone) == 1 else ""
            if tone not in HEADS["tone"]:
                rep["AI sentence with no usable tone"] += y == S.YES
                tone = ""
            rep["used"] += 1
            rep[f"about_ai {y}"] += 1
            items.append({"task": 1, "item": sid, "ticker": k["ticker"], "source_unit_id": k["source_unit_id"], "text": "",
                          "weight": k["weight"], "cell": f"{k['period']}|{k['source_tier']}|{k['filter_tier']}",
                          "about_ai": y, "tone": tone})
    return items, {"v2": dict(rep)}


def task2_items(sheets, adjudicated):
    import score_ai_talk as T
    a, _ = T.read_sheet(sheets[0])
    b, _ = T.read_sheet(sheets[1])
    adj = T.read_sheet(adjudicated, prefix="adjudicated_")[0] if adjudicated else {}
    key = {r["item_id"]: r for r in csv.DictReader(open(VAL / "ai_talk_key.csv", encoding="utf-8"))}
    gold, unresolved = T.gold_labels(a, b, adj, {i: r["assigned"] for i, r in key.items()})
    text = {}
    for name in ("ai_talk_sheet_A.csv", "ai_talk_sheet_B.csv"):
        for r in csv.DictReader(open(VAL / name, encoding="utf-8-sig")):
            text[r["item_id"]] = r["text"]
    items = []
    for iid, g in gold.items():
        if not g:
            continue
        k = key[iid]
        items.append({"task": 2, "item": iid, "ticker": k["ticker"], "source_unit_id": k["source_unit_id"],
                      "text": text.get(iid, ""), "weight": k["weight"],
                      "cell": f"{k['period']}|{k['group']}|{k['section']}", **{h: g.get(h, "") for h in
                                                                               ("about_ai", "tone", "specificity", "actuality")}})
    return items, {"task2_gold": len(items), "task2_unresolved": dict(unresolved)}


def window_rows_for(calls_needed):
    """{call key: [(window row, unit_id, normalized text)]} for the needed calls, in windows.py's row order."""
    out, row = defaultdict(list), 0
    for key, rows in W.calls(SENTENCES):
        for r in rows:
            t = W.clean(r["text"])
            if not W.keep(t):
                continue
            if key in calls_needed:
                out[key].append((row, r["unit_id"], norm(t)))
            row += 1
    return out


def link(items, by_call):
    stats = Counter()
    for it in items:
        cands = by_call.get(it["source_unit_id"].rsplit("_", 1)[0], [])
        want = norm(it["text"])
        hit = next((c for c in cands if want and c[2] == want), None)
        how = "text"
        if hit is None:
            hit = next((c for c in cands if c[1] == it["source_unit_id"]), None)
            how = "unit id"
        if hit is None and want and cands:
            best = max(cands, key=lambda c: difflib.SequenceMatcher(None, want, c[2]).ratio())
            if difflib.SequenceMatcher(None, want, best[2]).ratio() >= 0.9:
                hit, how = best, "closest text"
        if hit is None:
            it["row"], how = None, "unmatched"
        else:
            it["row"], it["unit_id"] = hit[0], hit[1]
            if how == "text" and hit[1] != it["source_unit_id"]:
                how = "text (id had shifted)"
        it["matched_by"] = how
        stats[(it["task"], how)] += 1
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v2", nargs="+", default=[], help="the returned v2 sheet (one coder) or sheets (several)")
    ap.add_argument("--task1", nargs="*", default=[])
    ap.add_argument("--task1-adjudicated")
    ap.add_argument("--task2", nargs=2)
    ap.add_argument("--task2-adjudicated")
    a = ap.parse_args()
    if not (a.v2 or a.task1 or a.task2):
        sys.exit("give the returned sheets: --v2 FILE, --task1 FILE [FILE] and/or --task2 SHEET_A SHEET_B")
    items, report = [], {}
    if a.v2:
        it, rep = v2_items(a.v2)
        items += it
        report.update(rep)
    if a.task1:
        it, rep = task1_items(a.task1, a.task1_adjudicated)
        items += it
        report.update(rep)
    if a.task2:
        it, rep = task2_items(a.task2, a.task2_adjudicated)
        items += it
        report.update(rep)
    stats = link(items, window_rows_for({i["source_unit_id"].rsplit("_", 1)[0] for i in items}))
    k = FinetuneConfig().folds
    OUTDIR.mkdir(parents=True, exist_ok=True)
    with open(OUTDIR / "human_labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for it in items:
            if it["row"] is not None:
                w.writerow({**it, "fold": fold_of(it["ticker"], k)})
    print(report)
    print({f"task {t}: {how}": n for (t, how), n in sorted(stats.items())})
    for it in items:
        if it["row"] is None:
            print("unmatched:", it["task"], it["item"], it["source_unit_id"])


if __name__ == "__main__":
    main()
