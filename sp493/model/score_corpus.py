"""Stage 3: score every sentence with the final model, roll up per call, and correct with the human sample (DSL).

Per sentence (local only)  P(about AI) and, for the content heads, P(each category), calibrated with final.pt's
                           temperatures: out/scores/probs.npy, float16, columns in config.HEADS order.
Per call (committed)       sentences, expected AI sentences (sum of P(about AI)), model AI share, keyword-filter core
                           share for comparison, and among AI sentences the expected tone / specificity / actuality mix
                           and the "washing" share = positive x vague x not yet realized (heads treated as independent).
Corrected estimates        before vs after ChatGPT, tech vs non-tech:
                           - AI share of sentences, with task-1 labels (DSL, dsl.py)
                           - among keyword-core AI sentences (task 2's population): positive, vague, realized and
                             washing shares, with task-2 labels
                           For coded sentences the model score is the out-of-fold prediction (cross-fitting), never
                           the final model's, which has seen them.
Reads   out/checkpoints/final.pt, out/windows/, out/human_labels/oof_predictions.csv, sp493/universe.csv
Writes  out/scores/probs.npy (+ progress.json, so a stopped run resumes); sp493/model/results/call_scores.csv, corrected_estimates.csv
Usage:  python sp493/model/score_corpus.py [--smoke]
"""
import argparse
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint as ck  # noqa: E402
import windows as W  # noqa: E402
from config import CHECKPOINTS, HEADS, OUT, ROOT, SCORES, ModelConfig  # noqa: E402
from dsl import dsl_ci  # noqa: E402
from finetune import make_model, predict_logits, sections  # noqa: E402
from pretrain import device  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"
COLS = [f"{h}:{c}" for h in HEADS for c in HEADS[h]]


def score_all(smoke):
    """Resumable: probabilities go straight into out/scores/probs.npy chunk by chunk, and progress.json records how
    far it got, so a rerun continues there (it starts over only if the final model changed)."""
    path = CHECKPOINTS / ("smoke_final.pt" if smoke else "final.pt")
    st = ck.load(path)
    if st is None:
        sys.exit(f"{path.name} not found: run finetune.py --stage human first")
    c = ModelConfig(**st["config"])
    dev = device()
    m = make_model(c, dev, path)
    temps = st.get("temperatures", {h: 1.0 for h in HEADS})
    model_id = st.get("labels_sha256", "") + str(sorted(temps.items()))
    ids_mm, info = W.load()
    sec = sections()
    n = 2000 if smoke else info["windows"]
    SCORES.mkdir(parents=True, exist_ok=True)
    out_path, prog_path = SCORES / f"{'smoke_' if smoke else ''}probs.npy", SCORES / f"{'smoke_' if smoke else ''}progress.json"
    prog = json.loads(prog_path.read_text()) if prog_path.exists() else {}
    resume = out_path.exists() and prog.get("model") == model_id and prog.get("rows") == n
    out = np.lib.format.open_memmap(out_path, mode="r+" if resume else "w+", dtype=np.float16, shape=(n, len(COLS)))
    done = prog.get("done", 0) if resume else 0
    if done:
        print(f"resuming scoring at row {done:,} of {n:,}")
    ck.run_info(CHECKPOINTS, "score_corpus.py", resumed_from=done, rows=n)
    step = 4096
    for i in range(done, n, step):
        rows = np.arange(i, min(n, i + step))
        lg = predict_logits(m, ids_mm, sec, rows, dev, bs=512)
        out[rows] = np.concatenate([torch.softmax(lg[h] / temps[h], -1).numpy() for h in HEADS], 1)
        if (i // step) % 25 == 0 or rows[-1] + 1 == n:
            out.flush()
            prog_path.write_text(json.dumps({"model": model_id, "rows": n, "done": int(rows[-1] + 1)}))
            print(f"  scored {rows[-1] + 1:,} / {n:,}", flush=True)
    out.flush()
    return np.asarray(out)


def call_rollup(probs, smoke):
    U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))}
    j = {cname: i for i, cname in enumerate(COLS)}
    agg = defaultdict(lambda: defaultdict(float))
    info = {}
    csv.field_size_limit(10 ** 8)
    with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i = int(r["row"])
            if i >= len(probs):
                break
            p = probs[i].astype(np.float64)
            key = r["unit_id"].rsplit("_", 1)[0]
            a = agg[key]
            pa = p[j["about_ai:1"]]
            a["sentences"] += 1
            a["ai_expected"] += pa
            a["keyword_core"] += r["kind"] == "ai" and r["uncertain"] == "0"
            for h in ("tone", "specificity", "actuality"):
                for cat in HEADS[h]:
                    a[f"{h}:{cat}"] += pa * p[j[f"{h}:{cat}"]]
            a["washing"] += pa * p[j["tone:positive"]] * p[j["specificity:vague"]] * (1 - p[j["actuality:realized"]])
            info[key] = (r["ticker"], r["calendar_year"], r["calendar_quarter"], r["post_chatgpt"])
    RESULTS.mkdir(exist_ok=True)
    out_path = RESULTS / ("smoke_call_scores.csv" if smoke else "call_scores.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "sector", "tech", "sentences",
                    "ai_sentences_expected", "model_ai_share", "keyword_core_share"]
                   + [f"{h}_{c}_share_of_ai" for h in ("tone", "specificity", "actuality") for c in HEADS[h]]
                   + ["washing_share_of_ai"])
        for key, a in agg.items():
            tk, y, q, post = info[key]
            sector = U.get(tk, {}).get("gics_sector", "")
            ai = a["ai_expected"]
            w.writerow([tk, y, q, post, sector, int(sector == "Information Technology"), int(a["sentences"]),
                        round(ai, 3), round(ai / a["sentences"], 6), round(a["keyword_core"] / a["sentences"], 6)]
                       + [round(a[f"{h}:{c}"] / ai, 4) if ai else "" for h in ("tone", "specificity", "actuality")
                          for c in HEADS[h]] + [round(a["washing"] / ai, 4) if ai else ""])
    print("wrote", out_path)


def corrected(probs):
    """DSL estimates by period x group. Needs oof_predictions.csv from finetune.py --stage human."""
    oof_path = OUT / "human_labels" / "oof_predictions.csv"
    if not oof_path.exists():
        print("no human labels yet: skipping the corrected estimates")
        return
    U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))}
    tech = lambda tk: U.get(tk, {}).get("gics_sector") == "Information Technology"  # noqa: E731
    j = {cname: i for i, cname in enumerate(COLS)}
    post = np.zeros(len(probs), dtype=bool)
    is_tech = np.zeros(len(probs), dtype=bool)
    core = np.zeros(len(probs), dtype=bool)
    with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i = int(r["row"])
            if i >= len(probs):
                break
            post[i], is_tech[i] = r["post_chatgpt"] == "1", tech(r["ticker"])
            core[i] = r["kind"] == "ai" and r["uncertain"] == "0"
    oof = list(csv.DictReader(open(oof_path, encoding="utf-8")))
    p = probs.astype(np.float64)
    pos, vague, real = p[:, j["tone:positive"]], p[:, j["specificity:vague"]], p[:, j["actuality:realized"]]
    fp = lambda r, k: float(r[k])  # noqa: E731
    # name: (task, needed labels, only keyword-core windows?, model score per window, gold, out-of-fold score)
    targets = {
        "ai_share": ("1", ["about_ai"], False, p[:, j["about_ai:1"]],
                     lambda r: r["about_ai_label"] == "1", lambda r: fp(r, "p_about_ai_1")),
        "positive_share_of_core_ai": ("2", ["tone"], True, pos,
                                      lambda r: r["tone_label"] == "positive", lambda r: fp(r, "p_tone_positive")),
        "vague_share_of_core_ai": ("2", ["specificity"], True, vague,
                                   lambda r: r["specificity_label"] == "vague", lambda r: fp(r, "p_specificity_vague")),
        "realized_share_of_core_ai": ("2", ["actuality"], True, real,
                                      lambda r: r["actuality_label"] == "realized",
                                      lambda r: fp(r, "p_actuality_realized")),
        "washing_share_of_core_ai": ("2", ["tone", "specificity", "actuality"], True, pos * vague * (1 - real),
                                     lambda r: (r["tone_label"] == "positive" and r["specificity_label"] == "vague"
                                                and r["actuality_label"] != "realized"),
                                     lambda r: fp(r, "p_tone_positive") * fp(r, "p_specificity_vague")
                                     * (1 - fp(r, "p_actuality_realized"))),
    }
    groups = {"all": None, "tech": True, "non-tech": False}
    out = []
    for name, (task, needed, core_only, score, gold, oof_score) in targets.items():
        for gname, want_tech in groups.items():
            for period, is_post in (("before ChatGPT", False), ("after ChatGPT", True)):
                mask = (post == is_post) & (core if core_only else True)
                if want_tech is not None:
                    mask &= is_tech == want_tech
                items = [r for r in oof if r["task"] == task and all(r[f"{h}_label"] for h in needed)
                         and post[int(r["row"])] == is_post and (want_tech is None or tech(r["ticker"]) == want_tech)]
                if not mask.any() or len(items) < 5:
                    continue
                est, lo, hi = dsl_ci(score[mask].sum(), mask.sum(), [gold(r) for r in items],
                                     [oof_score(r) for r in items], [float(r["weight"]) for r in items],
                                     [r["cell"] for r in items])
                out.append([name, gname, period, round(float(score[mask].mean()), 5), round(float(est), 5),
                            round(float(lo), 5), round(float(hi), 5), len(items), int(mask.sum())])
    with open(RESULTS / "corrected_estimates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["measure", "group", "period", "model_only", "corrected", "ci_lo", "ci_hi", "coded_sentences",
                    "population_sentences"])
        w.writerows(out)
    print(f"wrote {len(out)} corrected estimates")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    probs = score_all(a.smoke)
    call_rollup(probs, a.smoke)
    if not a.smoke:
        corrected(probs)


if __name__ == "__main__":
    main()
