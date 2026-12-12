"""Turn every call sentence into a model-ready window of token ids (run once, ~3 minutes).

Reads   sp493/analysis_full/sentences.csv.gz (from run_measure.py; local only) and out/tokenizer.json
Writes  out/windows/ids.u16        (N, max_len) uint16 token ids, padded with [PAD]=0          local only
        out/windows/meta.csv.gz    one row per window: row, unit_id, ticker, year, quarter, post_chatgpt,
                                   source_tier, section (0 prepared / 1 Q&A), kind, uncertain, terms, n_tokens
        out/windows/info.json      counts, settings, and the sha256 of the sentence file it was built from

Window layout: [CLS] previous [SEP] target [SEP] next [SEP], neighbors from the same call. The target sentence is
never cut unless it alone is longer than the window; the rest of the room is shared between the previous sentence
(keeping its end) and the next (keeping its start). Segment ids are not stored: segments() rebuilds them from the
[SEP] positions.

Which sentences become windows: every unit of every call except units with fewer than 2 words (bare labels such as
"Operator", page furniture). Timestamps ("[00:12:34]", from MarketBeat) are removed from the text first. Dropped units
are taken out of the call before neighbors are chosen, so the context is always a real sentence.
Usage: python sp493/model/windows.py [--limit-calls N]
"""
import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
import time

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from config import CLS, PAD, SENTENCES, SEP, TOKENIZER, WINDOWS, ModelConfig  # noqa: E402
from tokenizer import MARK, Tokenizer  # noqa: E402

TIMESTAMP = re.compile(r"\[?\b\d{1,2}:\d\d(?::\d\d)?\b\]?")
WORD = re.compile(r"[A-Za-z]{2,}")
META = ["row", "unit_id", "ticker", "calendar_year", "calendar_quarter", "post_chatgpt", "source_tier", "section",
        "kind", "uncertain", "terms", "n_tokens"]


def clean(text):
    return " ".join(TIMESTAMP.sub(" ", text).split())


def keep(text):
    return len(WORD.findall(text)) >= 2


def assemble(prev, target, nxt, max_len):
    """Token ids for one window, cutting context before the target."""
    budget = max_len - 4                                        # [CLS] and three [SEP]
    target = target[:budget]
    room = budget - len(target)
    want_p, want_n = len(prev), len(nxt)
    give_p = min(want_p, max(room // 2, room - want_n))
    give_n = min(want_n, room - give_p)
    prev = prev[len(prev) - give_p:] if give_p else []
    nxt = nxt[:give_n]
    return [CLS] + prev + [SEP] + target + [SEP] + nxt + [SEP]


def segments(ids):
    """Segment ids from token ids (numpy or torch, (batch, tokens)): 0 previous, 1 target ([CLS] too), 2 next."""
    is_sep = ids == SEP
    before = is_sep.cumsum(1) - is_sep                          # [SEP]s strictly before each position
    seg = before.clip(0, 2) if hasattr(before, "clip") else before.clamp(0, 2)
    seg[:, 0] = 1
    return seg


def calls(path, limit=None):
    """Yield (call_key, [rows]) in file order; run_measure.py writes each call's units together, in order."""
    csv.field_size_limit(10 ** 8)
    key, buf, n = None, [], 0
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = r["unit_id"].rsplit("_", 1)[0]
            if k != key and buf:
                yield key, buf
                n += 1
                if limit and n >= limit:
                    return
                buf = []
            key = k
            buf.append(r)
    if buf:
        yield key, buf


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit-calls", type=int, default=0)
    a = ap.parse_args()
    c = ModelConfig()
    tok = Tokenizer.load(TOKENIZER)
    WINDOWS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ids_path, tmp = WINDOWS / "ids.u16", WINDOWS / "ids.u16.part"
    n_rows, dropped, truncated_target = 0, 0, 0
    with open(tmp, "wb") as fout, gzip.open(WINDOWS / "meta.csv.gz.part", "wt", encoding="utf-8", newline="") as fm:
        w = csv.writer(fm)
        w.writerow(META)
        for ci, (key, rows) in enumerate(calls(SENTENCES, a.limit_calls or None)):
            kept = []
            for r in rows:
                text = clean(r["text"])
                if keep(text):
                    kept.append((r, tok.encode(text)))
                else:
                    dropped += 1
            block = np.zeros((len(kept), c.max_len), dtype=np.uint16)
            for i, (r, enc) in enumerate(kept):
                prev = kept[i - 1][1] if i > 0 else []
                nxt = kept[i + 1][1] if i + 1 < len(kept) else []
                win = assemble(prev, enc, nxt, c.max_len)
                truncated_target += len(enc) > c.max_len - 4
                block[i, :len(win)] = win
                w.writerow([n_rows + i, r["unit_id"], r["ticker"], r["calendar_year"], r["calendar_quarter"],
                            r["post_chatgpt"], r["source_tier"], int(r["section"] == "qa"), r["kind"], r["uncertain"],
                            r["terms"], len(win)])
            fout.write(block.tobytes())
            n_rows += len(kept)
            if ci % 2000 == 0:
                print(f"  {ci} calls, {n_rows:,} windows, {time.time() - t0:.0f}s", flush=True)
    tmp.replace(ids_path)
    (WINDOWS / "meta.csv.gz.part").replace(WINDOWS / "meta.csv.gz")
    info = {"windows": n_rows, "max_len": c.max_len, "dtype": "uint16", "dropped_units": dropped,
            "targets_cut_to_fit": truncated_target, "sentences_sha256": file_sha256(SENTENCES),
            "tokenizer_sha256": file_sha256(TOKENIZER), "seconds": round(time.time() - t0)}
    (WINDOWS / "info.json").write_text(json.dumps(info, indent=1))
    print(info)


def load(mmap=True):
    """(ids memmap (N, max_len) uint16, info dict)."""
    info = json.loads((WINDOWS / "info.json").read_text())
    ids = np.memmap(WINDOWS / "ids.u16", dtype=np.uint16, mode="r", shape=(info["windows"], info["max_len"]))
    return (ids if mmap else np.array(ids)), info


def target_texts(rows=None, chunk=250_000):
    """Yield (row numbers, texts): each window's target sentence (between its first and second [SEP]) decoded back
    to text. The tokenizer promises decode(encode(s)) == its normalized s, so this is the sentence exactly as the
    model reads it, without needing sentences.csv.gz. rows: every window (None), or these row numbers."""
    import warnings
    with warnings.catch_warnings():                             # NFKC's Unicode version only matters for encoding
        warnings.filterwarnings("ignore", message=".*trained with Unicode")
        tok = Tokenizer.load(TOKENIZER)
    table = np.array([t.replace(MARK, " ") for t in tok.id_to_token], dtype=object)
    ids, info = load()
    rows = np.arange(info["windows"]) if rows is None else np.asarray(rows, dtype=np.int64)
    for i in range(0, len(rows), chunk):
        part = rows[i:i + chunk]
        x = np.asarray(ids[part])
        is_sep = x == SEP
        r, c = np.nonzero((is_sep.cumsum(1, dtype=np.int16) == 1) & ~is_sep)
        pieces = np.split(table[x[r, c]], np.cumsum(np.bincount(r, minlength=len(x)))[:-1])
        yield part, ["".join(p).strip() for p in pieces]


if __name__ == "__main__":
    main()
