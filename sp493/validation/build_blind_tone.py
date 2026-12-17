"""Blind tone sheet: 50 of Prof. Schloetzer's AI sentences for Tanush and Advik to code without seeing his codes.

Why: the model's tone agrees with his codes at kappa 0.29 and with ours at 0.33, and nobody but him has coded his
sentences, so we don't know how well two people agree on them. If we agree with him at about 0.3 too, the problem is the
definition of tone, not the model. score_blind_tone.py gives the answer once the sheets come back.

Reads   sp493/validation/labels/jason_v3/validation_sample_v3_coding.csv   his 900 sentences and codes (local only)
Writes  sp493/validation/labels/blind_tone/   (git-ignored: transcript text)
          blind_tone_sheet_tanush.csv, blind_tone_sheet_advik.csv   what each coder sees: no codes, own order
          blind_tone_key.csv                                        item_id -> his sample_id (no text, no codes)

Sample: his AI sentences (about_AI = 1, 187 of them), split by his tone and drawn in proportion (largest remainder),
so the mix of positive / neutral / negative matches his. Within each group the order is fixed by SHA-256 of seed +
sample_id, so the same seed gives the same 50. Both coders get all 50 (that also gives Tanush-vs-Advik agreement),
each in a different shuffled order, with ids B01-B50 that say nothing about his codes.

Usage: python3 sp493/validation/build_blind_tone.py [--n 50] [--seed 20261217]
"""
import argparse
import csv
import hashlib
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
JASON = HERE / "labels" / "jason_v3" / "validation_sample_v3_coding.csv"
OUT = HERE / "labels" / "blind_tone"
CODERS = ("tanush", "advik")
SHEET_COLUMNS = ["item_id", "previous_unit", "text", "next_unit", "tone", "notes"]


def draw(rows, n, seed):
    by_tone = {}
    for r in rows:
        by_tone.setdefault(r["tone"].strip().lower(), []).append(r)
    quota = {t: n * len(g) / len(rows) for t, g in by_tone.items()}
    take = {t: int(q) for t, q in quota.items()}
    for t in sorted(quota, key=lambda t: quota[t] - take[t], reverse=True)[: n - sum(take.values())]:
        take[t] += 1
    key = lambda r: hashlib.sha256(f"{seed}|{r['sample_id']}".encode()).hexdigest()  # noqa: E731
    picked = [r for t, g in by_tone.items() for r in sorted(g, key=key)[: take[t]]]
    return picked, take


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=20261217)
    a = ap.parse_args()
    with open(JASON, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["about_AI"].strip() == "1"]
    picked, take = draw(rows, a.n, a.seed)
    rng = random.Random(a.seed)
    rng.shuffle(picked)                                     # ids carry no order from his codes
    ids = {r["sample_id"]: f"B{i + 1:02d}" for i, r in enumerate(picked)}
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "blind_tone_key.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "sample_id"])
        for r in sorted(picked, key=lambda r: ids[r["sample_id"]]):
            w.writerow([ids[r["sample_id"]], r["sample_id"]])
    for k, coder in enumerate(CODERS):
        order = picked[:]
        random.Random(f"{a.seed}|{coder}").shuffle(order)
        with open(OUT / f"blind_tone_sheet_{coder}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(SHEET_COLUMNS)
            for r in order:
                w.writerow([ids[r["sample_id"]], r["preceding_sentence"], r["sentence"], r["following_sentence"], "",
                            ""])
    print(f"{len(rows)} AI sentences of his; drew {len(picked)}: " + ", ".join(f"{t} {n}" for t, n in take.items()))
    print(f"wrote {OUT}/blind_tone_sheet_{{{','.join(CODERS)}}}.csv and blind_tone_key.csv")


if __name__ == "__main__":
    main()
