"""Stages 1 and 2: teach the four heads, first from the rule-based weak labels, then from the human labels.

Stage 1 (weak)   start from the pretrained encoder; train on a class-balanced sample of weak labels (weak_labels.py).
                 Every human-coded sentence is left out, so stage 2's evaluation stays honest. Saves stage1.pt.
                 Runs before any human label exists.
Stage 2 (human)  5-fold cross-validation grouped by firm: for each fold, start from stage1.pt, fine-tune on the other
                 four folds' human labels, and predict the held-out fold. Every coded sentence thus gets a prediction
                 from a model that never saw it (out-of-fold). Those predictions give the evaluation (evaluate.py)
                 and a temperature per head that calibrates the probabilities. Then one final model is trained on
                 all human labels: final.pt (with the temperatures).
A sentence labeled for only some heads (task 1 gives about_ai only) trains only those heads.

Reads   out/checkpoints/encoder_pretrained.pt (pretrain.py), out/windows/, out/weak_labels/, out/human_labels/
Writes  out/checkpoints/stage1.pt, final.pt; out/human_labels/oof_predictions.csv          local only
Usage:  python sp493/model/finetune.py --stage weak        (now)
        python sp493/model/finetune.py --stage human       (after labels.py)
        add --smoke for a quick end-to-end check with a tiny model
"""
import argparse
import csv
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint as ck  # noqa: E402
import windows as W  # noqa: E402
from config import CHECKPOINTS, HEADS, OUT, PAD, FinetuneConfig, ModelConfig  # noqa: E402
from encoder import AITalkClassifier  # noqa: E402
from pretrain import autocast, device, grad_scaler, optimizer_step  # noqa: E402

WEAK = OUT / "weak_labels"
HUMAN = OUT / "human_labels"
HUMAN_SMOKE = OUT / "human_labels_smoke"          # --smoke: made-up labels, so the real folder is never touched


def sections():
    """Prepared (0) / Q&A (1) flag per window, cached as a small array after the first read of meta.csv.gz."""
    path = W.WINDOWS / "section.npy"
    if not path.exists():
        csv.field_size_limit(10 ** 8)
        with gzip.open(W.WINDOWS / "meta.csv.gz", "rt", encoding="utf-8") as f:
            sec = np.fromiter((int(r["section"]) for r in csv.DictReader(f)), dtype=np.int8)
        np.save(path, sec)
    return np.load(path)


def tensors(ids_mm, sec, rows):
    order = np.argsort(rows)
    x = np.asarray(ids_mm[rows[order]], dtype=np.int64)[np.argsort(order)]       # memmap reads in sorted order
    x = x[:, :int((x != PAD).sum(1).max())]
    return torch.from_numpy(x), torch.from_numpy(W.segments(x)), torch.from_numpy(sec[rows].astype(np.int64))


def head_loss(logits, labels, dev):
    """Sum over heads of cross-entropy on the examples labeled for that head (-1 = not labeled)."""
    total = 0.0
    for h, lg in logits.items():
        y = labels[h].to(dev)
        if (y >= 0).any():
            total = total + torch.nn.functional.cross_entropy(lg.float(), y, ignore_index=-1)
    return total


def make_model(c, dev, from_path=None):
    m = AITalkClassifier(c).to(dev)
    st = ck.load(from_path, map_location=dev) if from_path else None
    if st is not None:
        if "encoder" in st:
            m.encoder.load_state_dict(st["encoder"])
        else:
            m.load_state_dict(st["model"])
    elif from_path:
        print(f"WARNING: {from_path} not found; starting from random weights")
    return m


def optimizer(m, f: FinetuneConfig):
    return torch.optim.AdamW([{"params": m.encoder.parameters(), "lr": f.lr_encoder},
                              {"params": [p for n, p in m.named_parameters() if not n.startswith("encoder.")],
                               "lr": f.lr_heads}], weight_decay=0.01)


def train_steps(m, opt, ids_mm, sec, rows, labels, steps, bs, dev, rng, start=0, save=None, every=1000):
    """Train for steps (counting from start). save(step, scaler), if given, is called every `every` steps."""
    m.train()
    scaler = grad_scaler(dev)
    for s in range(start, steps):
        pick = rng.integers(0, len(rows), size=min(bs, len(rows)))
        x, seg, sc = tensors(ids_mm, sec, rows[pick])
        with autocast(dev):
            out = m(x.to(dev), seg.to(dev), sc.to(dev))
        loss = head_loss(out, {h: torch.from_numpy(labels[h][pick]) for h in HEADS}, dev)
        optimizer_step(m, opt, scaler, loss)
        if (s + 1) % 500 == 0:
            print(f"  step {s + 1}/{steps} loss {loss.item():.3f}", flush=True)
        if save and ((s + 1) % every == 0 or s + 1 == steps):
            save(s + 1, scaler)


@torch.no_grad()
def predict_logits(m, ids_mm, sec, rows, dev, bs=256):
    m.eval()
    out = {h: [] for h in HEADS}
    for i in range(0, len(rows), bs):
        x, seg, sc = tensors(ids_mm, sec, rows[i:i + bs])
        with autocast(dev):
            lg = m(x.to(dev), seg.to(dev), sc.to(dev))
        for h in HEADS:
            out[h].append(lg[h].float().cpu())
    return {h: torch.cat(v) for h, v in out.items()}


def fit_temperature(logits, y):
    """One number per head that rescales logits so predicted probabilities match how often the model is right."""
    keep = y >= 0
    if keep.sum() < 10:
        return 1.0
    lg, yy = logits[keep], y[keep]
    t = torch.zeros(1, requires_grad=True)                      # log temperature, kept within [-3, 3]
    opt = torch.optim.LBFGS([t], lr=0.1, max_iter=100)

    def closure():
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(lg / t.clamp(-3, 3).exp(), yy)
        loss.backward()
        return loss
    opt.step(closure)
    return float(t.detach().clamp(-3, 3).exp())                # temperature between 0.05 and 20


def weak_sample(f: FinetuneConfig, exclude, rng):
    arrays = {h: np.load(WEAK / f"{h}.npy") for h in HEADS}
    chosen = []
    for h, arr in arrays.items():
        cap = f.weak_per_class["about_ai" if h == "about_ai" else "content"]
        for k in range(len(HEADS[h])):
            idx = np.flatnonzero(arr == k)
            idx = idx[~np.isin(idx, exclude)]
            chosen.append(rng.choice(idx, size=min(cap, len(idx)), replace=False) if len(idx) else idx)
    rows = np.unique(np.concatenate(chosen))
    return rows, {h: arrays[h][rows].astype(np.int64) for h in HEADS}


def load_human(folder=HUMAN):
    rows, labels, meta = [], {h: [] for h in HEADS}, []
    for r in csv.DictReader(open(folder / "human_labels.csv", encoding="utf-8")):
        rows.append(int(r["row"]))
        for h, cats in HEADS.items():
            labels[h].append(cats.index(r[h]) if r[h] in cats else -1)
        meta.append(r)
    return np.array(rows), {h: np.array(v, dtype=np.int64) for h, v in labels.items()}, meta


def stage_weak(c, f, dev, smoke, fresh=False):
    """Resumable: checkpoints every 1,000 steps (stage1_latest.pt) with the exact training sample, so a rerun after
    a crash continues where it stopped."""
    pre = "smoke_" if smoke else ""
    latest, done = CHECKPOINTS / f"{pre}stage1_latest.pt", CHECKPOINTS / f"{pre}stage1.pt"
    steps = 20 if smoke else f.weak_steps
    ids_mm, _ = W.load()
    sec = sections()
    m = make_model(c, dev, CHECKPOINTS / f"{'smoke_encoder' if smoke else 'encoder_pretrained'}.pt")
    opt = optimizer(m, f)
    st = None if fresh else ck.load(latest, map_location=dev)
    if st is not None and st["step"] >= steps and done.exists():
        print(f"stage 1 already finished ({done.name}); use --fresh to redo it")
        return
    rng = np.random.default_rng(f.seed)
    if st is not None:
        m.load_state_dict(st["model"])
        opt.load_state_dict(st["optimizer"])
        rows, labels, start = st["rows"], st["labels"], st["step"]
        rng.bit_generator.state = st["rng"]
        print(f"stage 1: resumed at step {start}")
    else:
        exclude = load_human()[0] if (HUMAN / "human_labels.csv").exists() else np.array([], dtype=np.int64)
        rows, labels = weak_sample(f, exclude, rng)
        start = 0
    print(f"stage 1: {len(rows):,} weakly labeled windows; "
          + ", ".join(f"{h} {int((labels[h] >= 0).sum()):,}" for h in HEADS))
    ck.run_info(CHECKPOINTS, "finetune.py --stage weak", resumed_from=start, steps=steps, windows=len(rows))

    def save(step, scaler):
        ck.save({"model": m.state_dict(), "optimizer": opt.state_dict(), "step": step, "rows": rows,
                 "labels": labels, "rng": rng.bit_generator.state, "config": c.to_dict()}, latest)
    train_steps(m, opt, ids_mm, sec, rows, labels, steps, f.batch_size, dev, rng, start=start, save=save)
    ck.save({"model": m.state_dict(), "config": c.to_dict()}, done)
    print(f"saved {done.name}")


def stage_human(c, f, dev, smoke, fresh=False):
    """Resumable: each fold's out-of-fold predictions are saved as soon as the fold finishes (human_fold<k>.pt,
    tagged with a fingerprint of human_labels.csv); a rerun skips finished folds unless the labels changed."""
    ids_mm, _ = W.load()
    sec = sections()
    folder = HUMAN_SMOKE if smoke else HUMAN
    pre = "smoke_" if smoke else ""
    rows, labels, meta = load_human(folder)
    labels_sha = hashlib.sha256((folder / "human_labels.csv").read_bytes()).hexdigest()
    ck.run_info(CHECKPOINTS, "finetune.py --stage human", labels_sha256=labels_sha, coded=len(rows))
    folds = np.array([int(r["fold"]) for r in meta])
    start = CHECKPOINTS / ("smoke_stage1.pt" if smoke else "stage1.pt")
    rng = np.random.default_rng(f.seed)
    oof = {h: torch.zeros(len(rows), len(HEADS[h])) for h in HEADS}
    epochs = 1 if smoke else f.human_epochs
    for k in range(f.folds):
        tr, te = np.flatnonzero(folds != k), np.flatnonzero(folds == k)
        if not len(te) or not len(tr):
            continue
        fold_path = CHECKPOINTS / f"{pre}human_fold{k}.pt"
        saved = None if fresh else ck.load(fold_path)
        if saved is not None and saved.get("labels_sha256") == labels_sha:
            for h in HEADS:
                oof[h][te] = saved["logits"][h]
            print(f"fold {k}: already done, loaded")
            continue
        m = make_model(c, dev, start)
        steps = max(1, epochs * len(tr) // f.batch_size)
        train_steps(m, optimizer(m, f), ids_mm, sec, rows[tr], {h: labels[h][tr] for h in HEADS}, steps,
                    f.batch_size, dev, rng)
        lg = predict_logits(m, ids_mm, sec, rows[te], dev)
        for h in HEADS:
            oof[h][te] = lg[h]
        ck.save({"logits": lg, "labels_sha256": labels_sha, "te": te}, fold_path)
        print(f"fold {k}: trained on {len(tr)}, predicted {len(te)} (saved)")
    temps = {h: fit_temperature(oof[h], torch.from_numpy(labels[h])) for h in HEADS}
    with open(folder / "oof_predictions.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "task", "item", "ticker", "weight", "cell", "fold"]
                   + [f"{h}_label" for h in HEADS] + [f"p_{h}_{c_}" for h in HEADS for c_ in HEADS[h]])
        probs = {h: torch.softmax(oof[h] / temps[h], -1).numpy() for h in HEADS}
        for i, r in enumerate(meta):
            w.writerow([r["row"], r["task"], r["item"], r["ticker"], r["weight"], r["cell"], r["fold"]]
                       + [r[h] for h in HEADS] + [round(float(probs[h][i, j]), 5) for h in HEADS
                                                  for j in range(len(HEADS[h]))])
    m = make_model(c, dev, start)
    train_steps(m, optimizer(m, f), ids_mm, sec, rows, labels, max(1, epochs * len(rows) // f.batch_size),
                f.batch_size, dev, rng)
    ck.save({"model": m.state_dict(), "config": c.to_dict(), "temperatures": temps, "labels_sha256": labels_sha},
            CHECKPOINTS / f"{pre}final.pt")
    print("temperatures:", {h: round(t, 3) for h, t in temps.items()}, "| saved final model; run evaluate.py next")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["weak", "human"], required=True)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--fresh", action="store_true", help="ignore saved progress for this stage and redo it")
    a = ap.parse_args()
    c, f = ModelConfig(), FinetuneConfig()
    if a.smoke:
        c = ModelConfig(d_model=64, n_layers=2, n_heads=2, d_ff=128)
        f = FinetuneConfig(weak_per_class={"about_ai": 200, "content": 50})
    torch.manual_seed(f.seed)
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)
    (stage_weak if a.stage == "weak" else stage_human)(c, f, device(), a.smoke, a.fresh)


if __name__ == "__main__":
    main()
