"""Stages 1 and 2: teach the heads, first from the rule-based weak labels, then from the human labels.

Stage 1 (weak)   start from the pretrained encoder; train on a class-balanced sample of weak labels (weak_labels.py).
                 Every human-coded sentence is left out, so stage 2's evaluation stays honest. Saves stage1.pt.
                 Run labels.py first, so it knows which sentences were coded.
                 v2's time head is a "natural" head (config.py): each step trains on run 1's batch of 64 from the
                 balanced sample, plus 64 more from a plain random sample of the time labels that teach time alone.
Stage 2 (human)  5-fold cross-validation grouped by firm: for each fold, start from stage1.pt, fine-tune on the other
                 four folds' human labels, and predict the held-out fold. Every coded sentence thus gets a prediction
                 from a model that never saw it (out-of-fold). Those predictions give the evaluation (evaluate.py)
                 and a temperature per head that calibrates the probabilities. Then one final model is trained on
                 all human labels: final.pt (with the temperatures). The five fold models are kept too: scoring the
                 corpus uses, for each firm, the fold model that never trained on that firm (score_corpus.py).
A sentence labeled for only some heads (task 1 gives about_ai only) trains only those heads. A head with no human
labels at all is not trained in stage 2: it stays as stage 1 left it, on an encoder that stage 2 has nudged. The
exception is a natural head (v2's time): it keeps training on its weak labels through stage 2 (kept_up), so it
still fits the encoder it is read from.

Reads   out/checkpoints/encoder_pretrained.pt (pretrain.py), out/windows/, out/weak_labels/, out/human_labels/
Writes  out/checkpoints/stage1.pt, final.pt; out/human_labels/oof_predictions.csv          local only
        (v2, SP493_MODEL=v2: the same encoder, and everything else under out/v2/)
Usage:  python sp493/model/finetune.py --stage weak        (after pretrain.py and labels.py; for v2, v2_labels.py)
        python sp493/model/finetune.py --stage human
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
from config import (CHECKPOINTS, CONTENT_HEADS, HEADS, HUMAN_LABELS, MODEL, NATURAL_HEADS, PAD, PRETRAINED,  # noqa: E402
                    RUN_DIR, WEAK_LABELS, FinetuneConfig, ModelConfig)
from encoder import AITalkClassifier  # noqa: E402
from pretrain import autocast, device, grad_scaler, optimizer_step  # noqa: E402

WEAK = WEAK_LABELS
HUMAN = HUMAN_LABELS
HUMAN_SMOKE = RUN_DIR / "human_labels_smoke"      # --smoke: made-up labels, so the real folder is never touched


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
        sys.exit(f"{from_path} not found: run the stage before this one first")
    return m


def need_finished_pretraining():
    """Stage 1 must start from the finished encoder; a half-trained one is on disk from step 2,000 on."""
    st = ck.load(PRETRAINED / "pretrain_latest.pt")
    if st is not None and st["step"] < st["pretrain"]["steps"]:
        sys.exit(f"pretraining is at step {st['step']:,} of {st['pretrain']['steps']:,}: finish it first (rerun "
                 "pretrain.py), or pass --unfinished-encoder to go on with what there is")


def fingerprint(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()


def optimizer(m, f: FinetuneConfig):
    return torch.optim.AdamW([{"params": m.encoder.parameters(), "lr": f.lr_encoder},
                              {"params": [p for n, p in m.named_parameters() if not n.startswith("encoder.")],
                               "lr": f.lr_heads}], weight_decay=0.01)


def train_steps(m, opt, ids_mm, sec, rows, labels, steps, bs, dev, rng, start=0, save=None, every=1000, pools=None):
    """Train for steps (counting from start). save(step, scaler), if given, is called every `every` steps.
    pools (weak_pools), if given: each step draws a batch from every pool, and a pool's windows train only its heads."""
    m.train()
    scaler = grad_scaler(dev)
    for s in range(start, steps):
        if pools is None:
            pick = rng.integers(0, len(rows), size=min(bs, len(rows)))
            y = {h: labels[h][pick] for h in HEADS}
        else:
            parts = [(heads, idx[rng.integers(0, len(idx), size=min(bs, len(idx)))]) for heads, idx in pools]
            pick = np.concatenate([part for _, part in parts])
            y = {h: np.concatenate([labels[h][part] if h in heads else np.full(len(part), -1, dtype=np.int64)
                                    for heads, part in parts]) for h in HEADS}
        x, seg, sc = tensors(ids_mm, sec, rows[pick])
        with autocast(dev):
            out = m(x.to(dev), seg.to(dev), sc.to(dev))
        loss = head_loss(out, {h: torch.from_numpy(y[h]) for h in HEADS}, dev)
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
    """Up to a cap of weak labels per category of each head. A "natural" head (config.py) instead gets a plain
    random draw of its labeled windows, and trains on that draw alone; a window drawn only for it trains no other
    head (weak_pools), so the other heads see the same mix as in run 1."""
    arrays = {h: np.load(WEAK / f"{h}.npy") for h in HEADS}
    chosen = []
    for h, arr in arrays.items():
        if h in NATURAL_HEADS:
            continue
        cap = f.weak_per_class["content" if h in CONTENT_HEADS else "about_ai"]   # every-sentence heads get the bigger cap
        for k in range(len(HEADS[h])):
            idx = np.flatnonzero(arr == k)
            idx = idx[~np.isin(idx, exclude)]
            chosen.append(rng.choice(idx, size=min(cap, len(idx)), replace=False) if len(idx) else idx)
    rows = np.unique(np.concatenate(chosen))
    if not NATURAL_HEADS:
        return rows, {h: arrays[h][rows].astype(np.int64) for h in HEADS}
    natural = {}
    for h in NATURAL_HEADS:
        idx = np.flatnonzero(arrays[h] >= 0)
        idx = idx[~np.isin(idx, exclude)]
        natural[h] = rng.choice(idx, size=min(f.weak_natural, len(idx)), replace=False) if len(idx) else idx
    every = np.unique(np.concatenate([rows, *natural.values()]))
    return every, {h: np.where(np.isin(every, natural.get(h, rows)), arrays[h][every], -1).astype(np.int64)
                   for h in HEADS}


def weak_pools(labels):
    """What each stage 1 step draws from, as (heads, positions in the training sample): the balanced sample for the
    heads run 1 has, and for each natural head its own random sample. None without natural heads: one batch from
    the whole sample, exactly as run 1 trained."""
    if not NATURAL_HEADS:
        return None
    balanced = [h for h in HEADS if h not in NATURAL_HEADS]
    pools = [(balanced, np.flatnonzero(np.any([labels[h] >= 0 for h in balanced], axis=0)))]
    pools += [([h], np.flatnonzero(labels[h] >= 0)) for h in NATURAL_HEADS]
    return [(heads, idx) for heads, idx in pools if len(idx)]


def kept_up(f: FinetuneConfig, labels, exclude):
    """Stage 2 for a natural head that nobody has coded yet. Left alone it would sit untrained while the human labels
    move the encoder under it: on run 1's saved models that changed a rule-only head's answer on up to 1 in 5 of the
    sentences its rules do not cover. So such a head keeps training on its own weak labels through stage 2. Returns
    that sample as (windows, labels per head), drawn like stage 1's and without the human-coded sentences, or None
    when there is no such head (always, in run 1)."""
    heads = [h for h in NATURAL_HEADS if not (labels[h] >= 0).any()]
    if not heads:
        return None
    rng = np.random.default_rng([f.seed, 1000])
    rows, own = [], {}
    for h in heads:
        arr = np.load(WEAK / f"{h}.npy")
        idx = np.flatnonzero(arr >= 0)
        idx = idx[~np.isin(idx, exclude)]
        idx = rng.choice(idx, size=min(f.weak_natural, len(idx)), replace=False)
        own[h] = (sum(len(r) for r in rows), idx, arr[idx].astype(np.int64))
        rows.append(idx)
    n = sum(len(r) for r in rows)
    out = {h: np.full(n, -1, dtype=np.int64) for h in HEADS}
    for h, (at, idx, lab) in own.items():
        out[h][at:at + len(idx)] = lab
    return np.concatenate(rows), out


def with_kept_up(rows, labels, extra):
    """(windows, labels, pools) for train_steps: the human-coded windows, then kept_up's sample if there is one. Each
    step then draws a batch of human-coded windows, as in run 1, and a batch for each kept-up head."""
    if extra is None:
        return rows, labels, None
    more, more_labels = extra
    weak_only = [h for h in HEADS if (more_labels[h] >= 0).any()]
    pools = [([h for h in HEADS if h not in weak_only], np.arange(len(rows)))]
    pools += [([h], len(rows) + np.flatnonzero(more_labels[h] >= 0)) for h in weak_only]
    return (np.concatenate([rows, more]), {h: np.concatenate([labels[h], more_labels[h]]) for h in HEADS}, pools)


def load_human(folder=HUMAN):
    rows, labels, meta = [], {h: [] for h in HEADS}, []
    for r in csv.DictReader(open(folder / "human_labels.csv", encoding="utf-8")):
        rows.append(int(r["row"]))
        for h, cats in HEADS.items():
            labels[h].append(cats.index(r[h]) if r[h] in cats else -1)
        meta.append(r)
    return np.array(rows), {h: np.array(v, dtype=np.int64) for h, v in labels.items()}, meta


def stage_weak(c, f, dev, smoke, fresh=False, unfinished_ok=False):
    """Resumable: checkpoints every 1,000 steps (stage1_latest.pt) with the exact training sample, so a rerun after
    a crash continues where it stopped. It starts over if the pretrained encoder changed, or if its training sample
    holds a sentence that a person has since coded (that sentence must stay unseen until stage 2 tests on it)."""
    pre = "smoke_" if smoke else ""
    latest, done = CHECKPOINTS / f"{pre}stage1_latest.pt", CHECKPOINTS / f"{pre}stage1.pt"
    steps = 20 if smoke else f.weak_steps
    if not smoke and not (HUMAN / "human_labels.csv").exists():
        where, script = ("out", "labels.py") if MODEL == "ai" else (f"out/{MODEL}", "v2_labels.py")
        sys.exit(f"{where}/human_labels/human_labels.csv not found: run {script} first, so stage 1 can leave out the "
                 "sentences people coded")
    if not smoke and not unfinished_ok:
        need_finished_pretraining()
    ids_mm, _ = W.load()
    sec = sections()
    enc_path = PRETRAINED / f"{'smoke_encoder' if smoke else 'encoder_pretrained'}.pt"   # shared by both models
    m = make_model(c, dev, enc_path)
    opt = optimizer(m, f)
    src = fingerprint(enc_path)
    weak_sha = fingerprint(*[WEAK / f"{h}.npy" for h in HEADS])
    exclude = load_human()[0] if (HUMAN / "human_labels.csv").exists() else np.array([], dtype=np.int64)
    st = None if fresh else ck.load(latest)
    if st is not None and st.get("encoder_sha256") != src:
        print("stage 1: the pretrained encoder changed since the last run; starting over")
        st = None
    elif st is not None and st.get("weak_sha256", weak_sha) != weak_sha:      # run 1's checkpoints do not record it
        print("stage 1: the weak labels changed since the last run; starting over")
        st = None
    elif st is not None and np.isin(st["rows"], exclude).any():
        print("stage 1: the last run trained on sentences that are now human-coded; starting over")
        st = None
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
        rows, labels = weak_sample(f, exclude, rng)
        start = 0
        print(f"stage 1: {len(exclude):,} human-coded sentences left out")
    print(f"stage 1: {len(rows):,} weakly labeled windows; "
          + ", ".join(f"{h} {int((labels[h] >= 0).sum()):,}" for h in HEADS))
    ck.run_info(CHECKPOINTS, "finetune.py --stage weak", resumed_from=start, steps=steps, windows=len(rows))

    def save(step, scaler):
        ck.save({"model": m.state_dict(), "optimizer": opt.state_dict(), "step": step, "rows": rows,
                 "labels": labels, "rng": rng.bit_generator.state, "config": c.to_dict(), "encoder_sha256": src,
                 "weak_sha256": weak_sha}, latest)
    train_steps(m, opt, ids_mm, sec, rows, labels, steps, f.batch_size, dev, rng, start=start, save=save,
                pools=weak_pools(labels))
    ck.save({"model": m.state_dict(), "config": c.to_dict()}, done)
    print(f"saved {done.name}")


def stage_human(c, f, dev, smoke, fresh=False):
    """Resumable: each fold's model and out-of-fold predictions are saved as soon as the fold finishes
    (human_fold<k>.pt, tagged with a fingerprint of human_labels.csv and stage1.pt); a rerun skips finished folds
    unless either changed."""
    ids_mm, _ = W.load()
    sec = sections()
    folder = HUMAN_SMOKE if smoke else HUMAN
    pre = "smoke_" if smoke else ""
    rows, labels, meta = load_human(folder)
    start = CHECKPOINTS / ("smoke_stage1.pt" if smoke else "stage1.pt")
    if not start.exists():
        sys.exit(f"{start} not found: run finetune.py --stage weak first")
    coded = {h: int((labels[h] >= 0).sum()) for h in HEADS}
    print(f"stage 2: {len(rows)} human-coded sentences; labels per head: {coded}")
    if not any(coded.values()):
        sys.exit("no head has a human label yet: build the labels first (labels.py; for v2, v2_labels.py)")
    extra = kept_up(f, labels, rows)
    rule_only = [h for h in HEADS if extra is not None and (extra[1][h] >= 0).any()]
    if rule_only:
        print(f"stage 2: {', '.join(rule_only)} has no human labels, so each step also trains it on a batch of its "
              f"weak labels ({len(extra[0]):,} drawn; see kept_up)")
    inputs_sha = fingerprint(folder / "human_labels.csv", start, *[WEAK / f"{h}.npy" for h in rule_only])
    ck.run_info(CHECKPOINTS, "finetune.py --stage human", inputs_sha256=inputs_sha, coded=len(rows))
    folds = np.array([int(r["fold"]) for r in meta])
    oof = {h: torch.zeros(len(rows), len(HEADS[h])) for h in HEADS}
    epochs = 1 if smoke else f.human_epochs
    for k in range(f.folds):
        tr, te = np.flatnonzero(folds != k), np.flatnonzero(folds == k)
        if not len(te) or not len(tr):
            continue
        fold_path = CHECKPOINTS / f"{pre}human_fold{k}.pt"
        saved = None if fresh else ck.load(fold_path)
        if saved is not None and saved.get("inputs_sha256") == inputs_sha:
            for h in HEADS:
                oof[h][te] = saved["logits"][h]
            print(f"fold {k}: already done, loaded")
            continue
        torch.manual_seed(f.seed + k)                       # each fold's randomness is its own, whatever ran before
        rng = np.random.default_rng([f.seed, k])
        m = make_model(c, dev, start)
        steps = max(1, epochs * len(tr) // f.batch_size)
        tr_rows, tr_labels, pools = with_kept_up(rows[tr], {h: labels[h][tr] for h in HEADS}, extra)
        train_steps(m, optimizer(m, f), ids_mm, sec, tr_rows, tr_labels, steps, f.batch_size, dev, rng, pools=pools)
        lg = predict_logits(m, ids_mm, sec, rows[te], dev)
        for h in HEADS:
            oof[h][te] = lg[h]
        ck.save({"model": m.state_dict(), "logits": lg, "inputs_sha256": inputs_sha, "te": te}, fold_path)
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
    final = CHECKPOINTS / f"{pre}final.pt"
    saved = None if fresh else ck.load(final)
    if saved is not None and saved.get("inputs_sha256") == inputs_sha and saved["temperatures"] == temps:
        print("final model: already done")
        return
    torch.manual_seed(f.seed + f.folds)
    rng = np.random.default_rng([f.seed, f.folds])
    m = make_model(c, dev, start)
    all_rows, all_labels, pools = with_kept_up(rows, labels, extra)
    train_steps(m, optimizer(m, f), ids_mm, sec, all_rows, all_labels, max(1, epochs * len(rows) // f.batch_size),
                f.batch_size, dev, rng, pools=pools)
    ck.save({"model": m.state_dict(), "config": c.to_dict(), "temperatures": temps, "inputs_sha256": inputs_sha,
             "human_labels_per_head": coded}, final)
    print("temperatures:", {h: round(t, 3) for h, t in temps.items()}, "| saved final model; run evaluate.py next")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["weak", "human"], required=True)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--fresh", action="store_true", help="ignore saved progress for this stage and redo it")
    ap.add_argument("--unfinished-encoder", action="store_true", help="stage weak: accept unfinished pretraining")
    a = ap.parse_args()
    c, f = ModelConfig(), FinetuneConfig()
    if a.smoke:
        c = ModelConfig(d_model=64, n_layers=2, n_heads=2, d_ff=128)
        f = FinetuneConfig(weak_per_class={"about_ai": 200, "content": 50}, weak_natural=600)
    torch.manual_seed(f.seed)
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)
    if a.stage == "weak":
        stage_weak(c, f, device(), a.smoke, a.fresh, a.unfinished_encoder)
    else:
        stage_human(c, f, device(), a.smoke, a.fresh)


if __name__ == "__main__":
    main()
