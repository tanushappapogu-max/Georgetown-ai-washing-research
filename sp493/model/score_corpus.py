"""Stage 3: score every sentence, roll up per call, and correct with the human sample (DSL).

Cross-fitting  Each firm is scored by the fold model that never trained on that firm's coded sentences (finetune.py
               --stage human keeps all five). The human-vs-model gap that DSL corrects for is measured with those same
               models, so it is the right gap. final.pt (trained on everything) supplies the temperatures and is for
               new text.
Per sentence (local only)  P(each category) for every head, calibrated: out/scores/probs.npy, float16, columns in
               config.HEADS order.
Per call (committed)       sentences, AI sentences (model says P >= 0.5), model AI share, and the keyword filter's core
               share for comparison. Counting calls at 0.5, rather than adding up probabilities, matters: the model
               learned from a sample that is 21% AI, and even a 1% average probability on 5 million ordinary sentences
               would add as many phantom AI sentences as there are real ones.
               tone / specificity / actuality mixes, and the "washing" share (positive x vague x not realized), are
               written only for heads that have human labels. Weak-label-only heads are not results.
Corrected estimates        before vs after ChatGPT, tech vs non-tech:
               ai_share                        all sentences, corrected with every coded sentence. Unbiased but noisy: one
                                               AI sentence among the unflagged ("none") ones stands for thousands.
               ai_share_unflagged_uncorrected  the same, but the unflagged sentences are taken at the model's word.
                                               Steadier; assumes the model is right about them.
               positive_ai_share_of_core       of sentences the filter's core terms flag: about AI and positive
               *_of_core_ai                    task 2's measures, if task 2 is ever coded
Reads   out/checkpoints/human_fold*.pt and final.pt, out/windows/, out/human_labels/oof_predictions.csv, sp493/universe.csv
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
from config import CHECKPOINTS, CONTENT_HEADS, HEADS, OUT, ROOT, SCORES, FinetuneConfig, ModelConfig  # noqa: E402
from dsl import dsl_ci  # noqa: E402
from finetune import fingerprint, make_model, predict_logits, sections  # noqa: E402
from labels import fold_of  # noqa: E402
from pretrain import device  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"
COLS = [f"{h}:{c}" for h in HEADS for c in HEADS[h]]


def meta_rows(n):
    """The first n rows of the windows' metadata."""
    csv.field_size_limit(10 ** 8)
    with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if i >= n:
                return
            yield i, r


def score_all(smoke):
    """Resumable: probabilities go straight into out/scores/probs.npy chunk by chunk, and progress.json records how
    far it got, so a rerun continues there (it starts over only if a model changed). Returns (probs, human labels
    per head)."""
    pre, k_folds = "smoke_" if smoke else "", FinetuneConfig().folds
    path = CHECKPOINTS / f"{pre}final.pt"
    fold_paths = [CHECKPOINTS / f"{pre}human_fold{k}.pt" for k in range(k_folds)]
    gone = [x.name for x in [path] + fold_paths if not x.exists()]
    if gone:
        sys.exit(f"{', '.join(gone)} not found: run finetune.py --stage human first")
    st = ck.load(path)
    c, temps = ModelConfig(**st["config"]), st["temperatures"]
    if any(ck.load(x)["inputs_sha256"] != st["inputs_sha256"] for x in fold_paths):
        sys.exit("the fold models and final.pt come from different runs: rerun finetune.py --stage human")
    model_id = fingerprint(path, *fold_paths)
    dev = device()
    ids_mm, info = W.load()
    sec = sections()
    n = 2000 if smoke else info["windows"]
    cache = {}
    fold = np.empty(n, dtype=np.int8)
    for i, r in meta_rows(n):
        tk = r["ticker"]
        fold[i] = cache[tk] if tk in cache else cache.setdefault(tk, fold_of(tk, k_folds))
    SCORES.mkdir(parents=True, exist_ok=True)
    out_path, prog_path = SCORES / f"{pre}probs.npy", SCORES / f"{pre}progress.json"
    prog = json.loads(prog_path.read_text()) if prog_path.exists() else {}
    resume = out_path.exists() and prog.get("model") == model_id and prog.get("rows") == n
    out = np.lib.format.open_memmap(out_path, mode="r+" if resume else "w+", dtype=np.float16, shape=(n, len(COLS)))
    done = prog.get("done", 0) if resume else 0
    if done:
        print(f"resuming scoring at row {done:,} of {n:,}")
    ck.run_info(CHECKPOINTS, "score_corpus.py", resumed_from=done, rows=n)
    step, before = 4096, 0                                   # before = rows belonging to the folds already passed
    for k in range(k_folds):
        mine = np.flatnonzero(fold == k)
        if before + len(mine) > done:
            m = make_model(c, dev, fold_paths[k])
            for j, i in enumerate(range(max(0, done - before), len(mine), step)):
                rows = mine[i:i + step]
                lg = predict_logits(m, ids_mm, sec, rows, dev, bs=512)
                out[rows] = np.concatenate([torch.softmax(lg[h] / temps[h], -1).numpy() for h in HEADS], 1)
                if j % 25 == 0 or i + step >= len(mine):
                    out.flush()
                    so_far = before + i + len(rows)
                    prog_path.write_text(json.dumps({"model": model_id, "rows": n, "done": so_far}))
                    print(f"  scored {so_far:,} / {n:,}", flush=True)
        before += len(mine)
    out.flush()
    return np.asarray(out), st["human_labels_per_head"]


def call_rollup(probs, human, smoke):
    """human: how many human labels each head had. Heads with none are left out of the table."""
    heads = [h for h in CONTENT_HEADS if human.get(h)]
    left_out = [h for h in CONTENT_HEADS if h not in heads]
    washing = not left_out
    if left_out:
        print("not written (no human labels, so not validated):", ", ".join(left_out + ["washing"]))
    U = {r["ticker"]: r for r in csv.DictReader(open(ROOT / "sp493/universe.csv", encoding="utf-8"))}
    j = {cname: i for i, cname in enumerate(COLS)}
    agg = defaultdict(lambda: defaultdict(float))
    info = {}
    for i, r in meta_rows(len(probs)):
        p = probs[i].astype(np.float64)
        key = r["unit_id"].rsplit("_", 1)[0]
        a = agg[key]
        a["sentences"] += 1
        a["keyword_core"] += r["kind"] == "ai" and r["uncertain"] == "0"
        info[key] = (r["ticker"], r["calendar_year"], r["calendar_quarter"], r["post_chatgpt"])
        if p[j["about_ai:1"]] < 0.5:
            continue
        a["ai"] += 1
        for h in heads:
            for cat in HEADS[h]:
                a[f"{h}:{cat}"] += p[j[f"{h}:{cat}"]]
        a["washing"] += p[j["tone:positive"]] * p[j["specificity:vague"]] * (1 - p[j["actuality:realized"]])
    RESULTS.mkdir(exist_ok=True)
    out_path = RESULTS / ("smoke_call_scores.csv" if smoke else "call_scores.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "sector", "tech", "sentences",
                    "ai_sentences", "model_ai_share", "keyword_core_share"]
                   + [f"{h}_{c}_share_of_ai" for h in heads for c in HEADS[h]]
                   + (["washing_share_of_ai"] if washing else []))
        for key, a in agg.items():
            tk, y, q, post = info[key]
            sector = U.get(tk, {}).get("gics_sector", "")
            ai = a["ai"]
            mix = [f"{h}:{c}" for h in heads for c in HEADS[h]] + (["washing"] if washing else [])
            w.writerow([tk, y, q, post, sector, int(sector == "Information Technology"), int(a["sentences"]), int(ai),
                        round(ai / a["sentences"], 6), round(a["keyword_core"] / a["sentences"], 6)]
                       + [round(a[m] / ai, 4) if ai else "" for m in mix])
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
    for i, r in meta_rows(len(probs)):
        post[i], is_tech[i] = r["post_chatgpt"] == "1", tech(r["ticker"])
        core[i] = r["kind"] == "ai" and r["uncertain"] == "0"
    oof = list(csv.DictReader(open(oof_path, encoding="utf-8")))
    p = probs.astype(np.float64)
    pos, vague, real = p[:, j["tone:positive"]], p[:, j["specificity:vague"]], p[:, j["actuality:realized"]]
    fp = lambda r, k: float(r[k])  # noqa: E731
    ai = (p[:, j["about_ai:1"]] >= 0.5).astype(float)
    oof_ai = lambda r: float(fp(r, "p_about_ai_1") >= 0.5)  # noqa: E731
    task1 = lambda *tiers: lambda r: r["task"] == "1" and r["cell"].rsplit("|", 1)[-1] in tiers  # noqa: E731
    task2 = lambda r: r["task"] == "2"  # noqa: E731
    # name: (which coded items, needed labels, only keyword-core windows?, model score per window, gold, out-of-fold score)
    is_ai = lambda r: r["about_ai_label"] == "1"  # noqa: E731
    targets = {
        "ai_share": (task1("core", "weak", "borderline", "none"), ["about_ai"], False, ai, is_ai, oof_ai),
        "ai_share_unflagged_uncorrected": (task1("core", "weak", "borderline"), ["about_ai"], False, ai, is_ai, oof_ai),
        "positive_ai_share_of_core": (task1("core"), ["about_ai"], True, ai * pos,
                                      lambda r: is_ai(r) and r["tone_label"] == "positive",
                                      lambda r: oof_ai(r) * fp(r, "p_tone_positive")),
        "positive_share_of_core_ai": (task2, ["tone"], True, pos,
                                      lambda r: r["tone_label"] == "positive", lambda r: fp(r, "p_tone_positive")),
        "vague_share_of_core_ai": (task2, ["specificity"], True, vague,
                                   lambda r: r["specificity_label"] == "vague", lambda r: fp(r, "p_specificity_vague")),
        "realized_share_of_core_ai": (task2, ["actuality"], True, real,
                                      lambda r: r["actuality_label"] == "realized",
                                      lambda r: fp(r, "p_actuality_realized")),
        "washing_share_of_core_ai": (task2, ["tone", "specificity", "actuality"], True, pos * vague * (1 - real),
                                     lambda r: (r["tone_label"] == "positive" and r["specificity_label"] == "vague"
                                                and r["actuality_label"] != "realized"),
                                     lambda r: fp(r, "p_tone_positive") * fp(r, "p_specificity_vague")
                                     * (1 - fp(r, "p_actuality_realized"))),
    }
    groups = {"all": None, "tech": True, "non-tech": False}
    out = []
    for name, (wanted, needed, core_only, score, gold, oof_score) in targets.items():
        for gname, want_tech in groups.items():
            for period, is_post in (("before ChatGPT", False), ("after ChatGPT", True)):
                mask = (post == is_post) & (core if core_only else True)
                if want_tech is not None:
                    mask &= is_tech == want_tech
                items = [r for r in oof if wanted(r) and all(r[f"{h}_label"] for h in needed)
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
    probs, human = score_all(a.smoke)
    call_rollup(probs, human, a.smoke)
    if not a.smoke:
        corrected(probs)


if __name__ == "__main__":
    main()
