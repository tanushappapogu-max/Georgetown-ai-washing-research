"""Context-window sentence embeddings, cached locally.

Each unit is encoded as ONE string holding the target sentence and exactly one neighbouring unit on each side,
with explicit markers:

    [PREV] <previous unit> [TARGET] <sentence being classified> [NEXT] <next unit>

A missing neighbour (start or end of a call) is written as an empty slot, e.g. "[PREV]  [TARGET] ...". Each
neighbour is cut to --context-max-words words (the previous one keeps its last words, the next one its first
words), so a long neighbour cannot push the target past the encoder's token limit. The target is never cut here.

Encoders
  sentence-transformers/all-mpnet-base-v2   default; runs on CPU (device forced to "cpu")
  any other sentence-transformers model     --encoder NAME [--encoder-revision COMMIT] (pin a revision for
                                            a reproducible paper run)
  test:hashing                              offline, deterministic bag-of-n-grams hashing. For unit tests
                                            only: anything trained on it is marked not reportable.

Cache
  private/embedding_cache/<encoder slug>/<sha256>.npy  (git-ignored). The file name is the SHA-256 of the encoder
  name and revision, this module's FORMAT_VERSION, the context settings, and the SHA-256 of every input string in
  order, so the same records with the same settings always reuse the same file, and any change makes a new one.
  Records are cached in shards of --shard-size so long full-corpus runs can resume. Nothing written here or printed
  holds text; the cache holds only float32 vectors.

CLI (optional; train_evaluate.py and score_full_corpus.py call embed() themselves)
  python sp493/classifier/build_features.py --input sp493/classifier/private/labels.csv [--encoder NAME]
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clf_common as cc  # noqa: E402

FORMAT_VERSION = "ctx1"
CONTEXT_MAX_WORDS = 64
PREV, TARGET, NEXT = "[PREV]", "[TARGET]", "[NEXT]"
_WS = re.compile(r"\s+")


def _clean(s):
    return _WS.sub(" ", (s or "")).strip()


def context_string(previous, text, nxt, max_words=CONTEXT_MAX_WORDS):
    p = _clean(previous).split(" ")
    n = _clean(nxt).split(" ")
    p = " ".join(p[-max_words:]) if p != [""] else ""
    n = " ".join(n[:max_words]) if n != [""] else ""
    return f"{PREV} {p} {TARGET} {_clean(text)} {NEXT} {n}"


class HashingTestEncoder:
    """Offline deterministic encoder for tests (word 1-2 grams, hashed to 256 dims, L2-normalised)."""
    name, revision, dim = cc.TEST_ENCODER, "builtin", 256

    def __init__(self):
        from sklearn.feature_extraction.text import HashingVectorizer
        self._v = HashingVectorizer(n_features=self.dim, alternate_sign=False, ngram_range=(1, 2), norm="l2",
                                    token_pattern=r"(?u)\b\w\w+\b|\[\w+\]")

    def encode(self, strings, batch_size=64):
        return self._v.transform(strings).toarray().astype(np.float32)


class SentenceTransformerEncoder:
    def __init__(self, name, revision=None, batch_size=32):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            cc.stop("sentence-transformers is not installed: pip install -r requirements.txt")
        self.name, self.revision = name, revision or "unpinned"
        kw = {"device": "cpu"}
        if revision:
            kw["revision"] = revision
        self._m = SentenceTransformer(name, **kw)
        get_dim = getattr(self._m, "get_embedding_dimension", None) or self._m.get_sentence_embedding_dimension
        self.dim = get_dim()                       # renamed in sentence-transformers 6.x
        self.batch_size = batch_size

    def encode(self, strings, batch_size=None):
        return self._m.encode(list(strings), batch_size=batch_size or self.batch_size, show_progress_bar=False,
                              convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)


def get_encoder(name=cc.DEFAULT_ENCODER, revision=None, batch_size=32):
    if name == cc.TEST_ENCODER:
        return HashingTestEncoder()
    if name.startswith("test:"):
        cc.stop(f"unknown test encoder {name}")
    return SentenceTransformerEncoder(name, revision, batch_size)


def encoder_signature(encoder, max_words=CONTEXT_MAX_WORDS):
    return f"{encoder.name}|{encoder.revision}|{FORMAT_VERSION}|maxw={max_words}"


def _slug(name):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)


def embed_strings(strings, encoder, cache_dir=cc.CACHE, shard_size=4096, max_words=CONTEXT_MAX_WORDS,
                  verbose=False):
    """Embed already-built context strings, reusing cached shards. Returns float32 array (len(strings), dim)."""
    sig = encoder_signature(encoder, max_words)
    folder = Path(cache_dir) / _slug(encoder.name)
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for start in range(0, len(strings), shard_size):
        shard = strings[start:start + shard_size]
        h = hashlib.sha256(sig.encode())
        for s in shard:
            h.update(hashlib.sha256(s.encode("utf-8")).digest())
        f = folder / f"{h.hexdigest()}.npy"
        if f.exists():
            vec = np.load(f)
            if vec.shape[0] != len(shard):
                cc.stop(f"embedding cache file {f.name} has the wrong shape; delete it and rerun")
        else:
            vec = encoder.encode(shard)
            tmp = f.with_name(f.stem + ".tmp.npy")
            np.save(tmp, vec)
            tmp.replace(f)
        if verbose:
            print(f"  embedded {min(start + shard_size, len(strings)):,}/{len(strings):,}", flush=True)
        out.append(vec)
    if not out:
        return np.zeros((0, encoder.dim), dtype=np.float32)
    return np.vstack(out)


def embed_records(df, encoder, cache_dir=cc.CACHE, max_words=CONTEXT_MAX_WORDS, shard_size=4096, verbose=False):
    """df with previous_unit, text, next_unit columns -> embedding matrix (rows in df order)."""
    strings = [context_string(p, t, n, max_words)
               for p, t, n in zip(df["previous_unit"], df["text"], df["next_unit"])]
    return embed_strings(strings, encoder, cache_dir, shard_size, max_words, verbose)


def main(argv=None):
    import pandas as pd
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default=str(cc.LABELS), help="CSV with previous_unit, text, next_unit columns")
    ap.add_argument("--encoder", default=cc.DEFAULT_ENCODER)
    ap.add_argument("--encoder-revision")
    ap.add_argument("--context-max-words", type=int, default=CONTEXT_MAX_WORDS)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--cache-dir", default=str(cc.CACHE))
    args = ap.parse_args(argv)
    if not Path(args.input).exists():
        cc.stop(f"input not found: {args.input}")
    df = pd.read_csv(args.input, dtype=str, keep_default_na=False)
    for col in ("previous_unit", "text", "next_unit"):
        if col not in df.columns:
            cc.stop(f"{Path(args.input).name} has no {col} column")
    enc = get_encoder(args.encoder, args.encoder_revision, args.batch_size)
    X = embed_records(df, enc, args.cache_dir, args.context_max_words, verbose=True)
    print(f"{X.shape[0]:,} embeddings of dimension {X.shape[1]} cached under {args.cache_dir} "
          f"(encoder {enc.name}, revision {enc.revision})")


if __name__ == "__main__":
    cc.run_cli(main)
