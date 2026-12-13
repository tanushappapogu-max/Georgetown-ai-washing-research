"""Human labels for the v2 model (SP493_MODEL=v2; see config.py), and the time coding sheet.
("v2" here is the second model. labels.py, which links the "v2 coding sheet" for run 1, is a different script: its
output is this one's starting point.)

v2 trains on every human label there is:
  Prof. Schloetzer's 888 v2 sentences (about_ai, tone), as labels.py linked them for run 1
          (out/human_labels/human_labels.csv), kept as they are.
  The tone sample (sp493/validation/build_tone_sample.py): 175 sentences that both the keyword filter and run 1 call
          AI, 100 per coder with 25 coded by both. Each coder's returned sheet (.xlsx as downloaded from Google
          Sheets, or .csv) has tone (positive / neutral / negative, or not_ai) and actuality (realized / planned /
          hypothetical), and may have a time column (future / present / past). not_ai means about_ai 0. A sentence
          coded twice keeps a value only where the coders agree (a blank is no vote); disagreements are left out and
          listed. Items are linked to their windows through tone_key.csv's source_unit_id: the sample was drawn from
          the windows themselves.
  Optional --time SHEET [SHEET ...]: the time coding sheet (--make-time-sheet) for the 888 sentences, so the time
          head can be validated and corrected. Code it from the top: it is shuffled, so any first N rows are a random
          subsample. Rule: sp493/validation/TIME_CODING_GUIDE.md. Fewer than 300 time codes stop the script
          (--few-time-codes-ok overrides): a handful would switch the head from "rules only" to "tested".
cell_population is the size of each item's sampling stratum, so a measure that uses only some of the coded items
weights each by population / items used in its stratum.

The tone frame. The corrected estimates for the tone sample need the population it was drawn from: sentences with a
core AI term (not marked uncertain) that run 1 also calls AI, 6-80 words, S&P 493, not machine-transcribed, text that
occurs only once among run 1's AI sentences, not in an earlier sample. Rebuilt here from the windows and run 1's
scores (out/scores/probs.npy) exactly as build_tone_sample.py drew it: 48,711 of its 48,725 sentences come back (the
14 missing differ only by characters the tokenizer normalizes), and every sampled item is in it.

Reads   out/human_labels/human_labels.csv, out/windows/, out/scores/probs.npy (run 1), sp493/universe.csv,
        sp493/validation/tone_key.csv, tone_strata.csv, sample_key.csv, sample_v2_key.csv, ai_talk_key.csv
Writes  out/v2/human_labels/human_labels.csv, labels_info.json, tone_frame.npy                     local only
        --make-time-sheet: sp493/validation/time_coding_sheet.csv (transcript text: local only, gitignored)
Usage:  python sp493/model/v2_labels.py --tone "Tone coding sheet (Advik).xlsx" "Tone coding sheet (Tanush).xlsx"
                                        [--time sp493/validation/time_coding_sheet.csv ...]
        python sp493/model/v2_labels.py --make-time-sheet
"""
import argparse
import csv
import gzip
import json
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import windows as W  # noqa: E402
from config import MODELS, OUT, ROOT, FinetuneConfig  # noqa: E402
from labels import fold_of  # noqa: E402

VAL = ROOT / "sp493" / "validation"
BASE = OUT / "human_labels" / "human_labels.csv"                  # run 1's linked labels
DEST = OUT / "v2" / "human_labels"
TIME_SHEET = VAL / "time_coding_sheet.csv"
HEADS = MODELS["v2"]["heads"]
FIELDS = ["row", "task", "item", "ticker", "unit_id", "matched_by", "weight", "cell", "fold", "about_ai", "tone",
          "specificity", "actuality", "time", "cell_population", "coders"]
TONES = {"positive", "neutral", "negative", "not_ai"}
MIN_TIME_CODES = 300                                             # as TIME_CODING_GUIDE.md asks; fewer does not test a head
MIN_WORDS, MAX_WORDS = 6, 80                                     # as build_tone_sample.py (build_ai_talk_sample.py)
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’&.-]*")               # run_measure.py's word count
XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def read_xlsx(path):
    """{tab name: [rows as lists]} with the standard library only (an .xlsx file is a zip of XML)."""
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        shared = ["".join(t.text or "" for t in si.iter(f"{XML}t"))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(f"{XML}si")]
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(f"{PKG}Relationship")}
    tabs = {}
    for sh in ET.fromstring(z.read("xl/workbook.xml")).iter(f"{XML}sheet"):
        target = rels[sh.get(REL)].lstrip("/")
        rows = []
        for row in ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target)).iter(f"{XML}row"):
            cells = {}
            for c in row.iter(f"{XML}c"):
                col = 0
                for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                    col = col * 26 + ord(ch) - 64
                v, t = c.find(f"{XML}v"), c.get("t")
                if t == "s" and v is not None:
                    cells[col - 1] = shared[int(v.text)]
                elif t == "inlineStr":
                    cells[col - 1] = "".join(x.text or "" for x in c.iter(f"{XML}t"))
                elif v is not None:
                    cells[col - 1] = v.text
            if cells:
                rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
        tabs[sh.get("name")] = rows
    return tabs


def read_table(path, need):
    """Rows (dicts) of a returned sheet: the .xlsx tab whose header has the columns in need, or a .csv (UTF-8, or
    the cp1252 Excel writes on Windows)."""
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        for rows in read_xlsx(path).values():
            head = [str(c).strip() for c in rows[0]] if rows else []
            if set(need) <= set(head):
                return [dict(zip(head, [str(c).strip() for c in r] + [""] * (len(head) - len(r)))) for r in rows[1:]]
        sys.exit(f"{path}: no tab has the columns {', '.join(need)}")
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = list(csv.DictReader(text.splitlines()))
    missing = [c for c in need if not rows or c not in rows[0]]
    if missing:
        sys.exit(f"{path}: no column {', '.join(missing)} (it needs {', '.join(need)}, with the header row kept)")
    return rows


def combine(votes, report, field):
    """One value from several coders' values ("" = not coded): agreed, or "" when they disagree."""
    given = {v for v in votes if v}
    if len(given) > 1:
        report[f"{field}: coders disagree (left out)"] += 1
        return ""
    if len([v for v in votes if v]) > 1:
        report[f"{field}: coded twice, agree"] += 1
    return given.pop() if given else ""


def tone_items(sheets):
    """{item_id: {about_ai, tone, actuality, time, coders}} from the coders' tone sheets, and a report."""
    key = {r["item_id"]: r for r in csv.DictReader(open(VAL / "tone_key.csv", encoding="utf-8"))}
    coded, bad = {}, []
    for path in sheets:
        name = Path(path).stem.lower()
        coder = next((c for c in ("advik", "tanush") if c in name), Path(path).stem)
        for r in read_table(path, ["item_id", "tone", "actuality"]):
            iid = r["item_id"]
            if not iid:
                continue
            if iid not in key:
                sys.exit(f"{path}: item {iid} is not in tone_key.csv")
            if coder in ("advik", "tanush") and key[iid]["assigned"] not in (coder, "both"):
                sys.exit(f"{path}: item {iid} was not assigned to {coder}: is this the right sheet?")
            v = {h: (r.get(h) or "").strip().lower() for h in ("tone", "actuality", "time")}
            for h, ok in (("tone", TONES), ("actuality", set(HEADS["actuality"])), ("time", set(HEADS["time"]))):
                if v[h] and v[h] not in ok:
                    bad.append(f"{Path(path).name} {iid} {h}={v[h]!r}")
            coded.setdefault(iid, []).append((coder, v))
    if bad:
        sys.exit("values the labels do not know (fix them in the sheet):\n  " + "\n  ".join(bad))
    report, items, split = Counter(), {}, []
    for iid, votes in sorted(coded.items()):
        tones = [v["tone"] for _, v in votes]
        ai = combine(["" if not t else "0" if t == "not_ai" else "1" for t in tones], report, "about_ai")
        it = {"about_ai": ai, "coders": "+".join(c for c, _ in votes), "tone": "", "actuality": "", "time": ""}
        if ai == "1":
            it["tone"] = combine([t for t in tones if t != "not_ai"], report, "tone")
            it["actuality"] = combine([v["actuality"] for _, v in votes], report, "actuality")
        it["time"] = combine([v["time"] for _, v in votes], report, "time")
        if len(votes) > 1 and len({tuple(v.values()) for _, v in votes}) > 1:
            split.append(f"{iid}: " + "; ".join(f"{c} {v['tone']}/{v['actuality'] or '-'}" for c, v in votes))
        items[iid] = it
        report["items"] += 1
        report[f"tone {it['tone'] or ('not about AI' if ai == '0' else 'left out')}"] += 1
        report[f"actuality {it['actuality'] or 'blank'}"] += ai == "1"
    missing = sorted(set(key) - set(items))
    if missing:
        print(f"note: {len(missing)} items of tone_key.csv are in no sheet: {', '.join(missing[:10])}")
    return items, key, {"tone_sample": dict(report), "coded_twice_and_differ": split, "not_in_any_sheet": missing}


def time_codes(sheets):
    """{sample_id: future | present | past} from the time coding sheet(s); rows coded on two sheets count only if
    they agree."""
    read = [{r["sample_id"].strip(): (r.get("time") or "").strip().lower() for r in read_table(p, ["sample_id", "time"])}
            for p in sheets]
    bad = [f"{Path(p).name} {sid} time={v!r}" for p, sheet in zip(sheets, read) for sid, v in sheet.items()
           if v and v not in HEADS["time"]]
    if bad:                                                       # as for tone: a typo stops here, it is not dropped
        sys.exit("values the labels do not know (fix them in the sheet):\n  " + "\n  ".join(bad[:30]))
    out, rep = {}, Counter()
    for sid in dict.fromkeys(s for sheet in read for s in sheet):
        vals = [s[sid] for s in read if s.get(sid)]
        if not vals:
            continue
        v = combine(vals, rep, "time")
        if v:
            out[sid] = v
            rep[v] += 1
    return out, dict(rep)


def tone_frame(link_rows):
    """(bool per window: in the tone sample's population (see the top of this file), its size per sampling cell)."""
    probs = np.load(OUT / "scores" / "probs.npy", mmap_mode="r")
    n = W.load()[1]["windows"]
    if len(probs) != n:
        sys.exit(f"run 1's probs.npy has {len(probs):,} rows, the windows {n:,}")
    flagged = np.flatnonzero(np.asarray(probs[:, 1], dtype=np.float32) >= 0.5)
    texts = [t for _, part in W.target_texts(flagged) for t in part]
    norm = [" ".join(t.lower().split()) for t in texts]
    seen = Counter(norm)
    universe = {r["ticker"] for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))}
    earlier = {r["unit_id"] for r in csv.DictReader(open(BASE, encoding="utf-8"))}
    for name in ("sample_key.csv", "sample_v2_key.csv", "ai_talk_key.csv"):
        earlier |= {r["source_unit_id"] for r in csv.DictReader(open(VAL / name, encoding="utf-8"))}
    tone = np.asarray(probs[flagged, 2:5], dtype=np.float32).argmax(1)
    frame, cells = np.zeros(n, dtype=bool), Counter()
    for j, i in enumerate(flagged.tolist()):
        m = link_rows[i]
        if (m["kind"] == "ai" and m["uncertain"] == "0" and m["ticker"] in universe and seen[norm[j]] == 1
                and MIN_WORDS <= len(WORD.findall(texts[j])) <= MAX_WORDS and m["source_tier"] != "machine"
                and m["unit_id"] not in earlier):
            frame[i] = True
            cells[f"{'post' if m['post_chatgpt'] == '1' else 'pre'}|{HEADS['tone'][tone[j]]}"] += 1
    return frame, dict(sorted(cells.items()))


def make_time_sheet():
    if TIME_SHEET.exists():                                       # it may already hold someone's codes
        sys.exit(f"{TIME_SHEET.relative_to(ROOT)} is already there and may hold codes: move or rename it first")
    text = {r["sample_id"]: r for r in csv.DictReader(open(VAL / "validation_sample_v2_coding.csv", encoding="utf-8-sig"))}
    items = [r["item"] for r in csv.DictReader(open(BASE, encoding="utf-8")) if r["task"] == "1" and r["item"].startswith("S")]
    random.Random(20261212).shuffle(items)
    with open(TIME_SHEET, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["order", "sample_id", "preceding_sentence", "sentence", "following_sentence", "time", "coder", "notes"])
        for k, sid in enumerate(items, 1):
            t = text[sid]
            w.writerow([k, sid, t["preceding_sentence"], t["sentence"], t["following_sentence"], "", "", ""])
    print(f"wrote {TIME_SHEET.relative_to(ROOT)}: {len(items)} sentences, shuffled. Code from the top (at least 300), by "
          "hand, following sp493/validation/TIME_CODING_GUIDE.md: future, present or past.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tone", nargs="+", default=[], help="the coders' returned tone sheets (.xlsx or .csv)")
    ap.add_argument("--time", nargs="+", default=[], help="coded time sheet(s) for the 888 sentences")
    ap.add_argument("--make-time-sheet", action="store_true")
    ap.add_argument("--few-time-codes-ok", action="store_true", help=f"accept fewer than {MIN_TIME_CODES} time codes")
    a = ap.parse_args()
    if a.make_time_sheet:
        return make_time_sheet()
    if not a.tone:
        sys.exit("give the coders' tone sheets: --tone SHEET [SHEET ...]")
    if not BASE.exists():
        sys.exit(f"{BASE.relative_to(ROOT)} not found: it comes with run 1 (labels.py, or the Colab bundle)")
    base = list(csv.DictReader(open(BASE, encoding="utf-8")))
    items, key, info = tone_items(a.tone)
    times, info["time_sheet"] = time_codes(a.time) if a.time else ({}, {})
    unknown = sorted(set(times) - {r["item"] for r in base})
    if unknown:
        sys.exit(f"--time: {len(unknown)} sample ids are not among run 1's coded sentences: {', '.join(unknown[:10])}")
    v2key = {r["unit_id"]: r for r in csv.DictReader(open(VAL / "sample_v2_key.csv", encoding="utf-8"))}

    probs_path = OUT / "scores" / "probs.npy"                    # run 1's scores, for the tone frame
    flagged = set()
    if probs_path.exists():
        flagged = set(np.flatnonzero(np.asarray(np.load(probs_path, mmap_mode="r")[:, 1], dtype=np.float32) >= 0.5).tolist())
    else:
        print(f"{probs_path.relative_to(ROOT)} not found: no tone frame, so no corrected estimates for the tone sample")
    want = {key[i]["source_unit_id"]: i for i in items}
    unit_row, link_rows = {}, {}
    csv.field_size_limit(10 ** 8)
    with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["unit_id"] in want:
                unit_row[r["unit_id"]] = r
            if int(r["row"]) in flagged:
                link_rows[int(r["row"])] = r
    unlinked = [i for u, i in want.items() if u not in unit_row]
    if unlinked:
        sys.exit(f"tone items whose sentence is not in the windows: {', '.join(unlinked)}")

    k = FinetuneConfig().folds
    out = []
    for r in base:                                                # run 1's rows, unchanged
        sid = r["item"]
        out.append({**r, "time": times.get(sid, ""), "coders": "schloetzer",
                    "cell_population": v2key[sid]["cell_population"] if sid in v2key else ""})
    for iid, it in items.items():
        kk, m = key[iid], unit_row[key[iid]["source_unit_id"]]
        if m["ticker"] != kk["ticker"]:
            sys.exit(f"{iid}: tone_key says {kk['ticker']}, the window says {m['ticker']}")
        out.append({"row": m["row"], "task": "tone", "item": iid, "ticker": kk["ticker"], "unit_id": kk["source_unit_id"],
                    "matched_by": "unit id (tone_key)", "weight": kk["weight"],
                    "cell": f"tone|{kk['period']}|{kk['model_tone']}", "fold": fold_of(kk["ticker"], k),
                    "about_ai": it["about_ai"], "tone": it["tone"], "specificity": "", "actuality": it["actuality"],
                    "time": it["time"], "cell_population": kk["cell_population"], "coders": it["coders"]})
    rows = [int(r["row"]) for r in out]
    if len(rows) != len(set(rows)):
        sys.exit("a window is coded in two samples: the samples should not overlap")
    timed = sum(1 for r in out if r["time"])
    if 0 < timed < MIN_TIME_CODES and not a.few_time_codes_ok:
        if info["time_sheet"]:
            print("time codes kept, and rows the coders disagreed on:", json.dumps(info["time_sheet"]))
        sys.exit(f"only {timed} sentences carry a time code (a row two coders coded counts only where they agree). "
                 "With any at all, the time head stops training on its rule labels and is reported as tested against "
                 f"human codes, so code at least {MIN_TIME_CODES} (TIME_CODING_GUIDE.md)"
                 + (" or leave --time out" if a.time else "") + ". --few-time-codes-ok overrides.")
    DEST.mkdir(parents=True, exist_ok=True)
    with open(DEST / "human_labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    if flagged:
        frame, by_cell = tone_frame(link_rows)
        np.save(DEST / "tone_frame.npy", frame)
        strata = {f"{r['period']}|{r['model_tone']}": int(r["population"])
                  for r in csv.DictReader(open(VAL / "tone_strata.csv", encoding="utf-8"))}
        inside = sum(bool(frame[int(unit_row[key[i]["source_unit_id"]]["row"])]) for i in items)
        info["tone_frame"] = {"sentences": int(frame.sum()), "by_cell": by_cell, "tone_strata.csv": strata,
                              "sampled_items_inside": f"{inside} of {len(items)}"}
    labeled = {h: sum(1 for r in out if r.get(h)) for h in HEADS}
    info.update({"rows": len(out), "from_run1": len(base), "from_tone_sample": len(items), "labels_per_head": labeled})
    (DEST / "labels_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))
    print(f"wrote {(DEST / 'human_labels.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
