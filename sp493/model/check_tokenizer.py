"""Full-corpus check of our BPE tokenizer (tokenizer.py). Run it after every retrain.

The unit tests (tests/test_tokenizer.py) check each piece on small made-up inputs. This script checks the
trained tokenizer.json on every sentence of the real corpus:

  1. corpus     the tokenizer was trained on this exact corpus file (its sha256 is stored in tokenizer.json)
  2. sentences  for every sentence: decode(encode(text)) gives back the normalized text, with each run of
                touching unknown characters as one [UNK]; the number of [UNK] tokens is exactly right; plain
                text never produces [PAD], [CLS], [SEP] or [MASK]; normalize() changes nothing the second time
  3. words      for every distinct word: the encoder's split equals a slow reference written separately here,
                which applies the merges one at a time in the order training learned them (that is how training
                split words); protected AI terms are exactly one token and never appear inside another word
  4. file       save -> load -> save reproduces tokenizer.json byte for byte
  5. retrain    (--retrain) training again from scratch under two different hash seeds reproduces
                tokenizer.json byte for byte, so training is deterministic

Prints PASS/FAIL for each check and exits with status 1 if anything fails. Also lists sentences that encode
to nothing (junk units for the training-window step to drop) and vocabulary entries the corpus never uses.

Usage (from the repo root):
  .venv/bin/python sp493/model/check_tokenizer.py               # every sentence, about 4 minutes
  .venv/bin/python sp493/model/check_tokenizer.py --retrain     # plus the retrain check
  .venv/bin/python sp493/model/check_tokenizer.py --limit 100000
"""
import argparse
import collections
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import tokenizer as tk

HERE = Path(__file__).resolve().parent
DEFAULT_TOKENIZER = tk.OUT_DIR / "tokenizer.json"
SEEDS = ("0", "4242")

CORPUS_MATCH = "trained on this exact corpus file"
ROUND_TRIP = "decode(encode(text)) gives back the text"
UNK_COUNT = "number of [UNK] tokens is exactly right"
ONLY_TEXT_IDS = "text never produces [PAD]/[CLS]/[SEP]/[MASK] or a bad id"
IDEMPOTENT = "normalize() changes nothing the second time"
SPLIT = "split matches the slow reference"
PROT_WHOLE = "protected AI term is one token"
PROT_INSIDE = "protected token never inside another word"
IN_VOCAB = "every token is in the vocabulary"
FILE_SAME = "save -> load -> save reproduces tokenizer.json"
RETRAIN_SAME = "retraining reproduces tokenizer.json"


# --- slow reference: written from the description in tokenizer.py, without calling the encoder ---

def ref_symbols(pretoken, alphabet):
    """MARK (if the word follows a space), then one symbol per character; a run of unknown ones is one [UNK]."""
    out, rest = [], pretoken
    if pretoken.startswith(tk.MARK):
        out, rest = [tk.MARK], pretoken[1:]
    for ch in rest:
        if ch in alphabet:
            out.append(ch)
        elif not out or out[-1] != tk.UNK:
            out.append(tk.UNK)
    return out


def ref_segment(pretoken, merges, alphabet):
    """Split one word the way training did: every merge applied once, in learned order, left to right."""
    body = pretoken[1:] if pretoken.startswith(tk.MARK) else pretoken
    if body in tk.PROTECTED_SET:
        return [pretoken]
    w = ref_symbols(pretoken, alphabet)
    have = set(w)
    for a, b in merges:
        if a not in have or b not in have:
            continue                                  # shortcut: this merge cannot apply to this word
        out, j = [], 0
        while j < len(w):
            if j + 1 < len(w) and w[j] == a and w[j + 1] == b:
                out.append(a + b)
                j += 2
            else:
                out.append(w[j])
                j += 1
        if len(out) != len(w):
            w, have = out, set(out)
    return w


def expected_decode(norm, alphabet):
    """For normalized text: what decode(encode(text)) must return, and how many [UNK] tokens encode() must
    produce. Whitespace is collapsed and each run of touching unknown characters becomes one [UNK]."""
    buf, in_unk, n_unk = [], False, 0
    for ch in norm:
        if ch.isspace():
            buf.append(" ")
            in_unk = False
        elif ch in alphabet:
            buf.append(ch)
            in_unk = False
        elif not in_unk:
            buf.append(tk.UNK)
            n_unk += 1
            in_unk = True
    return " ".join("".join(buf).split()), n_unk


def word_problems(tok, pretoken):
    """None if this word is encoded correctly, else (word, list of problems, encoder split, reference split)."""
    got = tok._encode_pretoken(pretoken)
    want = ref_segment(pretoken, tok.merges, tok.alphabet)
    protected = (pretoken[1:] if pretoken.startswith(tk.MARK) else pretoken) in tk.PROTECTED_SET
    problems = []
    if got != want:
        problems.append(SPLIT)
    if protected and got != [pretoken]:
        problems.append(PROT_WHOLE)
    if not protected and tk.PROTECTED_FORMS.intersection(got):
        problems.append(PROT_INSIDE)
    if any(t not in tok.token_to_id for t in got):
        problems.append(IN_VOCAB)
    return (pretoken, problems, got, want) if problems else None


_WORKER_TOK = None


def _init_worker(path):
    global _WORKER_TOK
    _WORKER_TOK = tk.Tokenizer.load(path)


def _worker_problems(pretoken):
    return word_problems(_WORKER_TOK, pretoken)


def start_retrains(tok, corpus, tmp):
    """Start training from scratch under each seed in SEEDS, with the settings stored in tokenizer.json."""
    meta = tok.meta
    keys = ("vocab_size_requested", "min_char_count", "min_word_count", "corpus_rows")
    if any(k not in meta for k in keys) or meta.get("min_pair_count", 2) != 2:
        return None
    cmd = [sys.executable, str(HERE / "tokenizer.py"), "--corpus", str(corpus), "--limit", str(meta["corpus_rows"]),
           "--vocab-size", str(meta["vocab_size_requested"]), "--min-char-count", str(meta["min_char_count"]),
           "--min-word-count", str(meta["min_word_count"])]
    runs = {}
    for seed in SEEDS:
        out_dir = Path(tmp) / f"seed{seed}"
        log = open(Path(tmp) / f"seed{seed}.log", "w")
        proc = subprocess.Popen(cmd + ["--out-dir", str(out_dir)], stdout=log, stderr=subprocess.STDOUT,
                                env={**os.environ, "PYTHONHASHSEED": seed})
        runs[seed] = (proc, log, out_dir / "tokenizer.json")
    return runs


def check(tok, tok_path, corpus, limit=None, workers=None, retrain=False, log=print):
    """Run every check. Returns a Counter of failures by check name; empty means everything passed."""
    fails, examples = collections.Counter(), collections.defaultdict(list)

    def bad(name, example):
        fails[name] += 1
        if len(examples[name]) < 3:
            examples[name].append(example)

    def report(*names):
        for name in names:
            status = f"FAIL {fails[name]:,}" if fails[name] else "PASS"
            log(f"   {status:10} {name}" + (f"   e.g. {examples[name]}" if fails[name] else ""))

    tok_path, corpus = Path(tok_path), Path(corpus)
    tmp = tempfile.TemporaryDirectory()
    runs = None

    log(f"1. Corpus: {corpus}")
    recorded = tok.meta.get("corpus_sha256")
    if recorded is None:
        log("   SKIP       tokenizer.json does not record which corpus it was trained on")
    else:
        actual = tk.file_sha256(corpus)
        if actual != recorded:
            bad(CORPUS_MATCH, f"tokenizer.json says {recorded[:12]}..., the file is {actual[:12]}...")
        report(CORPUS_MATCH)
    if retrain:
        if fails[CORPUS_MATCH]:
            log("   (retrain check skipped: the corpus is not the one the tokenizer was trained on)")
        else:
            runs = start_retrains(tok, corpus, tmp.name)          # runs in the background during checks 2-4
            if runs is None:
                log("   (retrain check skipped: tokenizer.json lacks the training settings)")

    unk_id = tok.token_to_id[tk.UNK]
    forbidden = {tok.token_to_id[s] for s in (tk.PAD, tk.CLS, tk.SEP, tk.MASK)}
    words, lengths, empty_units = collections.Counter(), [], []
    unk_tokens = rows_with_unk = 0
    t0 = time.time()
    for row in tk.iter_rows(corpus, limit):
        text, uid = row["text"], row["unit_id"]
        norm = tk.normalize(text)
        if tk.normalize(norm) != norm:
            bad(IDEMPOTENT, uid)
        words.update(tk.pretokenize(norm))
        ids = tok.encode(text)
        want, n_unk = expected_decode(norm, tok.alphabet)
        if tok.decode(ids) != want:
            bad(ROUND_TRIP, uid)
        if ids.count(unk_id) != n_unk:
            bad(UNK_COUNT, uid)
        if forbidden.intersection(ids) or any(not 0 <= i < len(tok) for i in ids):
            bad(ONLY_TEXT_IDS, uid)
        if not ids and text.strip():
            empty_units.append(uid)
        lengths.append(len(ids))
        unk_tokens += ids.count(unk_id)
        rows_with_unk += ids.count(unk_id) > 0
        if len(lengths) % 1_000_000 == 0:
            log(f"   ... {len(lengths):,} sentences ({time.time() - t0:.0f}s)")
    n, total = len(lengths), sum(lengths)
    log(f"2. Sentences: {n:,} checked in {time.time() - t0:.0f}s")
    report(ROUND_TRIP, UNK_COUNT, ONLY_TEXT_IDS, IDEMPOTENT)
    if n:
        log(f"   info: {total:,} tokens; [UNK] is {100 * unk_tokens / max(total, 1):.4f}% of them, in {rows_with_unk:,} "
            f"sentences; tokens per sentence median {tk.pct(lengths, 50)}, 99th {tk.pct(lengths, 99)}, "
            f"max {max(lengths)}")
    if empty_units:
        log(f"   info: {len(empty_units)} sentences encode to nothing (only invisible characters; drop them as "
            f"training units): {empty_units[:10]}")

    t1 = time.time()
    pretokens = sorted(words)
    if workers == 1:
        results = [word_problems(tok, p) for p in pretokens]
    else:
        with mp.Pool(workers, initializer=_init_worker, initargs=(str(tok_path),)) as pool:
            results = pool.map(_worker_problems, pretokens, chunksize=500)
    for r in results:
        if r:
            for problem in r[1]:
                bad(problem, (r[0], r[2], r[3]))
    log(f"3. Words: {len(pretokens):,} distinct words checked against the slow reference in {time.time() - t1:.0f}s")
    report(SPLIT, PROT_WHOLE, PROT_INSIDE, IN_VOCAB)
    used = set()
    for p in pretokens:
        used.update(tok._encode_pretoken(p))
    never = [t for t in tok.id_to_token if t not in used and t not in tk.SPECIALS]
    never_prot = [t for t in never if t in tk.PROTECTED_FORMS]
    log(f"   info: {len(never):,} of {len(tok):,} vocabulary entries never come out on this corpus: "
        f"{len(never_prot)} protected forms that never occur {never_prot[:5]}, and {len(never) - len(never_prot)} "
        f"pieces that only exist on the way to longer tokens {[t for t in never if t not in never_prot][:5]}")

    log("4. File")
    a, b = Path(tmp.name) / "a.json", Path(tmp.name) / "b.json"
    tok.save(a)
    tk.Tokenizer.load(a).save(b)
    if not a.read_bytes() == b.read_bytes() == tok_path.read_bytes():
        bad(FILE_SAME, str(tok_path))
    report(FILE_SAME)

    if runs:
        log(f"5. Retrain from scratch under hash seeds {', '.join(SEEDS)}")
        for seed, (proc, logf, out) in runs.items():
            code = proc.wait()
            logf.close()
            if code != 0 or not out.exists():
                bad(RETRAIN_SAME, f"seed {seed}: training failed (exit {code})")
            elif out.read_bytes() != tok_path.read_bytes():
                bad(RETRAIN_SAME, f"seed {seed}: produced a different tokenizer.json")
        report(RETRAIN_SAME)
    tmp.cleanup()

    log("")
    log("ALL CHECKS PASSED" if not fails else f"FAILED: {', '.join(f'{k} ({v:,})' for k, v in fails.items())}")
    return fails


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tokenizer", default=str(DEFAULT_TOKENIZER))
    ap.add_argument("--corpus", default=str(tk.CORPUS))
    ap.add_argument("--limit", type=int, default=None, help="check only the first N sentences")
    ap.add_argument("--workers", type=int, default=None, help="processes for the word check (default: all cores)")
    ap.add_argument("--retrain", action="store_true", help="also retrain under two hash seeds and compare")
    args = ap.parse_args()
    tok = tk.Tokenizer.load(args.tokenizer)
    fails = check(tok, args.tokenizer, args.corpus, args.limit, args.workers, args.retrain)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
