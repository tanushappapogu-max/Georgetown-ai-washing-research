"""Stage 0: pretrain the encoder on all call windows by masked-word prediction (no labels needed).

Each step takes a random batch of windows, hides 15% of the word tokens (of those: 80% become [MASK], 10% a random
token, 10% stay as they are) and trains the model to recover the originals from the surrounding words. That is how the
encoder learns earnings-call language before it ever sees a human label.

Reads   out/windows/ (windows.py), out/tokenizer.json
Writes  out/checkpoints/pretrain_latest.pt   full state (model, optimizer, step), for --resume
        out/checkpoints/encoder_pretrained.pt encoder weights from the best held-out loss, for finetune.py
        out/checkpoints/pretrain_log.csv      step, train loss, learning rate, held-out loss and accuracy
A held-out 0.5% of windows is never trained on; masked-word accuracy on it is the progress check.
Runs on the Mac's GPU (MPS) when available. Safe to stop at any time: rerunning continues from the last checkpoint (saved every 2,000 steps,
crash-safe, previous one kept as a backup); --fresh starts over.
Usage: python sp493/model/pretrain.py [--steps 40000] [--fresh] [--batch-size 64] [--smoke]
"""
import argparse
import csv
import math
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint as ck  # noqa: E402
import windows as W  # noqa: E402
from config import CHECKPOINTS, CLS, MASK, PAD, SEP, ModelConfig, PretrainConfig  # noqa: E402
from encoder import MaskedLM, count_params  # noqa: E402

N_SPECIAL = 5


def device():
    """NVIDIA GPU (Colab, Kaggle, a rented GPU) if there is one, else the Mac's GPU (MPS), else the CPU."""
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def amp_dtype(dev):
    """16-bit math: bfloat16 on the Mac GPU and on newer NVIDIA GPUs (A100, L4); float16 on older ones (Colab's free
    T4), which needs a gradient scaler; none on the CPU. On this Mac it is ~1.9x faster (0.59 vs 1.11 s per step)."""
    if dev.type == "mps":
        return torch.bfloat16
    if dev.type == "cuda":
        # a T4 "supports" bfloat16 only in slow software emulation, so do not count that
        return torch.bfloat16 if torch.cuda.is_bf16_supported(including_emulation=False) else torch.float16
    return None


def autocast(dev):
    dt = amp_dtype(dev)
    return torch.autocast(dev.type, dtype=dt or torch.float32, enabled=dt is not None)


def grad_scaler(dev):
    """Keeps float16 gradients from underflowing; a no-op everywhere else."""
    return torch.amp.GradScaler("cuda", enabled=amp_dtype(dev) == torch.float16)


def optimizer_step(model, opt, scaler, loss):
    """One optimizer step with gradient clipping (and loss scaling when float16 needs it)."""
    opt.zero_grad(set_to_none=True)
    scaler.scale(loss).backward()
    scaler.unscale_(opt)
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    scaler.step(opt)
    scaler.update()


def mlm_loss(model, inp, seg, lab, dev):
    """Cross-entropy on the masked positions only (the model scores just those against the vocabulary)."""
    inp, seg, lab = inp.to(dev), seg.to(dev), lab.to(dev)
    m = lab != -100
    with autocast(dev):
        logits = model(inp, seg, predict_at=m)
    logits = logits.float()
    return torch.nn.functional.cross_entropy(logits, lab[m], reduction="sum"), (logits.argmax(-1) == lab[m]).sum(), m.sum()


def split(n, frac, seed):
    rng = np.random.default_rng(seed)
    hold = np.zeros(n, dtype=bool)
    hold[rng.choice(n, size=max(1, int(n * frac)), replace=False)] = True
    return np.flatnonzero(~hold), np.flatnonzero(hold)


def batch(ids_mm, rows):
    """Token ids for the given rows, trimmed to the longest window in the batch (saves compute)."""
    x = np.asarray(ids_mm[np.sort(rows)], dtype=np.int64)
    width = int((x != PAD).sum(1).max())
    x = x[:, :width]
    return torch.from_numpy(x), torch.from_numpy(W.segments(x))


def mask_tokens(ids, vocab_size, prob, gen):
    """BERT masking. Returns (inputs, labels); labels are -100 where nothing was hidden."""
    word = (ids != PAD) & (ids != CLS) & (ids != SEP)
    chosen = (torch.rand(ids.shape, generator=gen) < prob) & word
    labels = torch.where(chosen, ids, torch.full_like(ids, -100))
    r = torch.rand(ids.shape, generator=gen)
    inputs = ids.clone()
    inputs[chosen & (r < 0.8)] = MASK
    rand_tok = torch.randint(N_SPECIAL, vocab_size, ids.shape, generator=gen)
    swap = chosen & (r >= 0.8) & (r < 0.9)
    inputs[swap] = rand_tok[swap]
    return inputs, labels


def lr_at(step, p: PretrainConfig):
    if step < p.warmup:
        return p.lr * (step + 1) / p.warmup
    frac = (step - p.warmup) / max(1, p.steps - p.warmup)
    return p.lr * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * min(1.0, frac))))     # cosine down to 10%


def optimizer(model, p: PretrainConfig):
    decay, no_decay = [], []
    for name, prm in model.named_parameters():
        (no_decay if prm.ndim < 2 or "ln" in name or name.endswith("bias") else decay).append(prm)
    return torch.optim.AdamW([{"params": decay, "weight_decay": p.weight_decay},
                              {"params": no_decay, "weight_decay": 0.0}], lr=p.lr, betas=(0.9, 0.98), eps=1e-6)


@torch.no_grad()
def evaluate(model, ids_mm, hold, c, p, dev, n_batches=40):
    model.eval()
    gen = torch.Generator().manual_seed(p.seed + 1)                       # same masks every evaluation
    rng = np.random.default_rng(p.seed + 1)
    tot_loss, tot_hit, tot_n = 0.0, 0, 0
    for _ in range(n_batches):
        x, seg = batch(ids_mm, rng.choice(hold, size=min(p.batch_size, len(hold)), replace=False))
        inp, lab = mask_tokens(x, c.vocab_size, p.mask_prob, gen)
        loss_sum, hits, n = mlm_loss(model, inp, seg, lab, dev)
        tot_loss += loss_sum.item()
        tot_hit += hits.item()
        tot_n += n.item()
    model.train()
    return tot_loss / tot_n, tot_hit / tot_n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int)
    ap.add_argument("--batch-size", type=int)
    ap.add_argument("--resume", action="store_true", help="(default) continue from the last checkpoint")
    ap.add_argument("--fresh", action="store_true", help="ignore existing checkpoints and start over")
    ap.add_argument("--smoke", action="store_true", help="tiny model, 30 steps, separate checkpoint names")
    a = ap.parse_args()
    c, p = ModelConfig(), PretrainConfig()
    if a.steps:
        p.steps = a.steps
    if a.batch_size:
        p.batch_size = a.batch_size
    tag = "pretrain"
    if a.smoke:
        c = ModelConfig(d_model=64, n_layers=2, n_heads=2, d_ff=128)
        p = PretrainConfig(steps=30, warmup=5, eval_every=15, save_every=15, batch_size=16)
        tag = "smoke"
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)
    ids_mm, info = W.load()
    train, hold = split(info["windows"], p.holdout_frac, p.seed)
    dev = device()
    torch.manual_seed(p.seed)
    model = MaskedLM(c).to(dev)
    opt = optimizer(model, p)
    scaler = grad_scaler(dev)
    step, best = 0, float("inf")
    latest = CHECKPOINTS / f"{tag}_latest.pt"
    enc_path = CHECKPOINTS / ("encoder_pretrained.pt" if tag == "pretrain" else "smoke_encoder.pt")
    gen = torch.Generator().manual_seed(p.seed)
    rng = np.random.default_rng(p.seed)
    st = None if a.fresh else ck.load(latest)              # on the CPU; load_state_dict moves it to the GPU
    if st is not None:                                   # resume: weights, optimizer, scaler, step, random streams
        model.load_state_dict(st["model"])
        opt.load_state_dict(st["optimizer"])
        if st.get("scaler"):
            scaler.load_state_dict(st["scaler"])
        step, best = st["step"], st["best"]
        if st.get("rng"):
            rng.bit_generator.state = st["rng"]
            gen.set_state(st["gen"].cpu())                # random state must live on the CPU
        print(f"resumed from step {step} (best held-out loss so far {best:.3f})", flush=True)
    ck.run_info(CHECKPOINTS, "pretrain.py", tag=tag, resumed_from=step, model=c.to_dict(), pretrain=asdict(p),
                windows=info)
    print(f"{count_params(model) / 1e6:.1f}M parameters on {dev}; {len(train):,} training windows, "
          f"{len(hold):,} held out; {p.steps} steps of {p.batch_size}; checkpoint every {p.save_every} steps",
          flush=True)
    log = CHECKPOINTS / f"{tag}_log.csv"
    new_log = not log.exists() or st is None
    with open(log, "w" if new_log else "a", newline="") as fh:
        w = csv.writer(fh)
        if new_log:
            w.writerow(["step", "train_loss", "lr", "heldout_loss", "heldout_acc", "seconds"])
        t0, run_loss, run_n = time.time(), 0.0, 0
        model.train()
        while step < p.steps:
            x, seg = batch(ids_mm, train[rng.integers(0, len(train), size=p.batch_size)])   # fast random batch
            inp, lab = mask_tokens(x, c.vocab_size, p.mask_prob, gen)
            for g in opt.param_groups:
                g["lr"] = lr_at(step, p)
            loss_sum, _, n = mlm_loss(model, inp, seg, lab, dev)
            loss = loss_sum / n
            optimizer_step(model, opt, scaler, loss)
            step += 1
            run_loss += loss.item()
            run_n += 1
            if step % p.eval_every == 0 or step == p.steps:
                hl, ha = evaluate(model, ids_mm, hold, c, p, dev)
                w.writerow([step, round(run_loss / run_n, 4), f"{lr_at(step, p):.2e}", round(hl, 4), round(ha, 4),
                            round(time.time() - t0)])
                fh.flush()
                print(f"step {step}: train {run_loss / run_n:.3f}  held-out {hl:.3f} (acc {ha:.1%})  "
                      f"{(time.time() - t0) / 60:.1f} min", flush=True)
                run_loss, run_n = 0.0, 0
                if hl < best:
                    best = hl
                    ck.save({"encoder": model.encoder.state_dict(), "config": c.to_dict(), "step": step,
                             "heldout_loss": hl, "heldout_acc": ha}, enc_path)
            if step % p.save_every == 0 or step == p.steps:
                ck.save({"model": model.state_dict(), "optimizer": opt.state_dict(), "scaler": scaler.state_dict(),
                         "step": step, "best": best, "rng": rng.bit_generator.state, "gen": gen.get_state(),
                         "config": c.to_dict(), "pretrain": asdict(p)}, latest)
    print(f"done: {step} steps, best held-out loss {best:.3f}")


if __name__ == "__main__":
    main()
