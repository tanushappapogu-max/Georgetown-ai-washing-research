"""Quick tone and timing coding: a short list of AI sentences for two coders (Tanush, Advik) to mark tone
(positive / neutral / negative) and actuality (realized / planned / hypothetical, the codebook's categories) in
about 40 minutes each. Companion to build_ai_talk_sample.py (task 2, which adds specificity).

Reads   training_data_12.12/model_training/scores/probs.npy (Dec 12 model, one row per window; Git LFS)
        sp493/model/out/windows/meta.csv.gz (window row -> unit id), sp493/analysis_full/sentences.csv.gz (text)
        sp493/universe.csv, and every earlier sample key (excluded): sample_key, sample_v2_key, ai_talk_key, and
        training_data_12.12/model_training/labels/human_labels.csv
Writes  sp493/validation/
          tone_sheet_tanush.csv, tone_sheet_advik.csv   what each coder sees. LOCAL ONLY (git-excluded): transcript text
          tone_key.csv                                  hidden cell, model scores, coder assignment and weight per item
          tone_strata.csv                               population and sample of every cell

Population: sentences that both the keyword filter (a core AI term, not marked uncertain) and the model
(P(about_ai) >= 0.5) call AI. Either alone lets in too much: about 45% of the model's AI sentences have no AI term
at all (jets, vaccines, margin guidance), and the filter's core terms catch insurance agents and business models.
Also MIN_WORDS-MAX_WORDS words, S&P 493 only, not from machine transcripts, prepared remarks or Q&A, not in any earlier sample, and whose text occurs only once in the
population (repeated text is boilerplate).
Cells: period (pre-ChatGPT / post) x the model's tone guess (argmax of the tone head) = 6 cells, spread evenly so
the rare negative sentences get enough items, at most CELL_FIRM_CAP from one firm in a cell. Weights (population /
sample) scale results back to the whole population. Selection is deterministic (SHA-256 of seed + unit id).

Double coding: items run through a cycle of 7, one shared and three to each coder, so --total 175 gives 25 shared
and 100 per coder. Each sheet is shuffled on its own and carries opaque ids, so a coder cannot tell which items are
shared. The tone column takes positive / neutral / negative, or not_ai when the sentence is not really about AI
(actuality is then left blank). The coders work in Google Sheets copies (Drive > Georgetown Research > Tone coding).
Usage: python sp493/validation/build_tone_sample.py [--total 175] [--seed 20261212]
"""
import argparse
import collections
import csv
import gzip
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_ai_talk_sample import CELL_FIRM_CAP, MAX_WORDS, MIN_WORDS, allocate_even, order_key  # noqa: E402

ROOT = HERE.parents[1]
PROBS = ROOT / "training_data_12.12" / "model_training" / "scores" / "probs.npy"
WINDOWS = ROOT / "sp493" / "model" / "out" / "windows"
SENT = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"
UNIVERSE = ROOT / "sp493" / "universe.csv"
HUMAN = ROOT / "training_data_12.12" / "model_training" / "labels" / "human_labels.csv"
OUT = HERE
TONES = ["positive", "neutral", "negative"]       # probs.npy columns 2-4 (config.HEADS order)
CODERS = ["tanush", "advik"]
SHEET_COLUMNS = ["item_id", "previous_unit", "text", "next_unit", "tone", "actuality", "notes"]
csv.field_size_limit(10 ** 7)


def earlier_samples():
    ids = set()
    for name in ["sample_key.csv", "sample_v2_key.csv", "ai_talk_key.csv"]:
        ids |= {r["source_unit_id"] for r in csv.DictReader(open(OUT / name, encoding="utf-8"))}
    ids |= {r["unit_id"] for r in csv.DictReader(open(HUMAN, encoding="utf-8"))}
    return ids


def neighbours(uid):
    call, k = uid.rsplit("_", 1)
    return f"{call}_{int(k) - 1}", f"{call}_{int(k) + 1}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--total", type=int, default=175)
    ap.add_argument("--seed", type=int, default=20261212)
    args = ap.parse_args()

    info = json.load(open(WINDOWS / "info.json"))
    if hashlib.sha256(SENT.read_bytes()).hexdigest() != info["sentences_sha256"]:
        print("WARNING: sentences.csv.gz changed since the windows were built; matching by unit id anyway")
    probs = np.load(PROBS, mmap_mode="r")
    if probs.shape[0] != info["windows"]:
        sys.exit(f"probs.npy has {probs.shape[0]} rows, windows {info['windows']}: is the LFS file pulled?")
    p_ai = np.asarray(probs[:, 1], dtype=np.float32)
    flagged = np.flatnonzero(p_ai >= 0.5)
    tone_p = np.asarray(probs[flagged, 2:5], dtype=np.float32)
    meta = pd.read_csv(WINDOWS / "meta.csv.gz", usecols=["row", "unit_id"], dtype={"unit_id": str})
    cand = pd.DataFrame({"unit_id": meta.unit_id.values[flagged], "p_ai": p_ai[flagged].round(4),
                         "p_positive": tone_p[:, 0].round(4), "p_neutral": tone_p[:, 1].round(4),
                         "p_negative": tone_p[:, 2].round(4),
                         "model_tone": np.array(TONES)[tone_p.argmax(1)]})
    print(f"{len(meta):,} sentences scored, {len(cand):,} with P(about_ai) >= 0.5")

    want = set(cand.unit_id)
    need = want | {n for u in want for n in neighbours(u)}
    cols = ["unit_id", "ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "source_tier", "section",
            "kind", "uncertain", "words", "text"]
    parts = []
    for ch in pd.read_csv(SENT, usecols=cols, dtype=str, keep_default_na=False, chunksize=500_000):
        parts.append(ch[ch.unit_id.isin(need)])
    sent = pd.concat(parts, ignore_index=True).set_index("unit_id")
    pop = cand.join(sent, on="unit_id", how="inner")

    sector_of = {r["ticker"]: r["gics_sector"] for r in csv.DictReader(open(UNIVERSE, encoding="utf-8"))}
    norm = pop.text.str.lower().str.split().str.join(" ")
    words = pop.words.astype(int)
    reasons, drop = collections.Counter(), pd.Series(False, index=pop.index)
    for name, mask in [("no core AI term, or marked uncertain (keyword filter)", ~(pop.kind.eq("ai") & pop.uncertain.eq("0"))),
                       ("outside the S&P 493", ~pop.ticker.isin(sector_of)),
                       ("repeated text (boilerplate)", norm.duplicated(keep=False)),
                       (f"under {MIN_WORDS} or over {MAX_WORDS} words", ~words.between(MIN_WORDS, MAX_WORDS)),
                       ("machine transcript", pop.source_tier.eq("machine")),
                       ("section not prepared/qa", ~pop.section.isin(["prepared", "qa"])),
                       ("already in an earlier sample", pop.unit_id.isin(earlier_samples()))]:
        reasons[name] = int((mask & ~drop).sum())
        drop |= mask
    pop = pop[~drop].copy()
    pop["period"] = np.where(pop.post_chatgpt == "1", "post", "pre")
    pop["group"] = ["tech" if sector_of.get(t) == "Information Technology" else "non-tech" for t in pop.ticker]
    pop["key"] = [order_key(args.seed, u) for u in pop.unit_id]
    for name, n in reasons.items():
        print(f"  dropped {n:>7,}  {name}")
    print(f"population {len(pop):,}")

    cells = {c: d.sort_values("key") for c, d in pop.groupby(["period", "model_tone"])}
    capacity = {c: int(d.ticker.value_counts().clip(upper=CELL_FIRM_CAP).sum()) for c, d in cells.items()}
    alloc = allocate_even(args.total, capacity)
    picked = []
    for c in sorted(alloc):
        firms = collections.Counter()
        for _, r in cells[c].iterrows():
            if sum(1 for p in picked if p[0] == c) == alloc[c]:
                break
            if firms[r.ticker] < CELL_FIRM_CAP:
                firms[r.ticker] += 1
                picked.append((c, r))
    cycle = ["both", "tanush", "advik", "tanush", "advik", "tanush", "advik"]
    assigned = [cycle[i % len(cycle)] for i in range(len(picked))]

    ids = [f"N{i:03d}" for i in random.Random(args.seed).sample(range(1, len(picked) + 1), len(picked))]
    text_of = sent.text.to_dict()
    key_rows, sheets = [], {c: [] for c in CODERS}
    for (c, r), a, iid in zip(picked, assigned, ids):
        prev_u, next_u = neighbours(r.unit_id)
        row = [iid, text_of.get(prev_u, ""), r.text, text_of.get(next_u, ""), "", "", ""]
        for coder in CODERS:
            if a in ("both", coder):
                sheets[coder].append(row)
        key_rows.append([iid, r.unit_id, r.ticker, r.calendar_year, r.calendar_quarter, r.period, r.group,
                         r.section, r.source_tier, r.p_ai, r.model_tone, r.p_positive, r.p_neutral, r.p_negative, a,
                         len(cells[c]), alloc[c], round(len(cells[c]) / alloc[c], 3)])

    for k, coder in enumerate(CODERS):
        rows = sheets[coder]
        random.Random(args.seed + k + 1).shuffle(rows)
        with open(OUT / f"tone_sheet_{coder}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(SHEET_COLUMNS)
            w.writerows(rows)
    with open(OUT / "tone_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "source_unit_id", "ticker", "calendar_year", "calendar_quarter", "period", "group",
                    "section", "source_tier", "p_about_ai", "model_tone", "p_positive", "p_neutral", "p_negative",
                    "assigned", "cell_population", "cell_sample", "weight"])
        w.writerows(sorted(key_rows))
    with open(OUT / "tone_strata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period", "model_tone", "population", "sample", "weight"])
        for c in sorted(cells):
            w.writerow([*c, len(cells[c]), alloc.get(c, 0), round(len(cells[c]) / alloc[c], 3) if alloc.get(c) else ""])

    print(f"picked {len(picked)}: " + ", ".join(f"{c[0]}/{c[1]} {alloc[c]}" for c in sorted(alloc)))
    print(f"shared {assigned.count('both')}; " + ", ".join(f"{c} {len(sheets[c])}" for c in CODERS))


if __name__ == "__main__":
    main()
