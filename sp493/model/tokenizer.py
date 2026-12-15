"""Our own byte-pair-encoding (BPE) tokenizer for earnings-call text, trained from scratch.

No pretrained vocabulary is used: the vocabulary is learned from the S&P 493 call sentences
(sp493/analysis_full/sentences.csv.gz). How it differs from the tokenizers inside BERT / FinBERT:

1. Trained on 2021-2026 earnings calls, so the vocabulary is call language. New AI words ("agentic",
   "hyperscaler") become single tokens if they are frequent enough; tokenizer_report.md shows what happened.
2. Cased. BERT-base uncased (the vocabulary FinBERT is built on) lowercases, so "AI" becomes "ai" and
   "US" becomes "us".
3. Every digit is its own token and digits are never merged, so "4" is the same token in "grew 4.2" and
   "$4.2" (after a space it is preceded by a bare word-start token). Numbers don't use up vocabulary
   (this matters for the specificity head: quantified vs vague).
4. A short list of AI acronyms (PROTECTED) is always exactly one token, also after a hyphen or apostrophe
   ("non-AI" -> non, -, AI). No merge may rebuild a protected token, so its id never appears inside other
   words (CHAIR, HPAI, AIDA). Everything else has to earn its token by frequency.
5. Transcript clean-up before splitting (normalize, idempotent): control and zero-width characters removed;
   a soft hyphen or U+FFFD standing between spaces (a dash broken in PDF extraction) becomes "-"; Unicode
   NFKC; curly quotes to straight, hyphen-like dashes to "-", fraction slash to "/", trademark signs
   removed (before and after NFKC, so "OpenAI(TM)" stays protected); runs of 4+ dots (dot leaders) become "...".
6. Characters at or above U+2100, or rarer than --min-char-count, become [UNK], and a run of touching
   unknown characters is one [UNK]. The corpus has some Japanese text and U+FFFD replacement characters
   (broken encodings); the report lists where.
7. Smaller vocabulary (16k by default, vs BERT's 30k) to match a small model. If the corpus cannot fill it,
   the vocabulary comes out smaller (a warning is printed): size embeddings from len(tokenizer).

Text is first split into words, digits and punctuation ("pretokens"). A pretoken that follows whitespace
carries the marker "▁" (as in SentencePiece), so decode() can put the spaces back, and merges never
cross a word boundary. Promise: decode(encode(s)) == " ".join(normalize(s).split()) whenever every character
of normalize(s) is in the alphabet. Training is deterministic: ties between equally frequent pairs are broken
alphabetically, so the same corpus always gives the same tokenizer (audited 2026-11-10 against a
recount-from-scratch reference BPE and across hash seeds).

Usage (from the repo root):
  .venv/bin/python sp493/model/tokenizer.py --limit 200000     # quick run on the first 200k sentences
  .venv/bin/python sp493/model/tokenizer.py                    # full corpus
Writes sp493/model/out/tokenizer.json and sp493/model/out/tokenizer_report.md.
"""
import argparse
import collections
import csv
import gzip
import hashlib
import heapq
import json
import re
import statistics
import time
import unicodedata
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"
OUT_DIR = Path(__file__).resolve().parent / "out"

PAD, UNK, CLS, SEP, MASK = "[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"
SPECIALS = [PAD, UNK, CLS, SEP, MASK]          # ids 0-4, fixed
MARK = "▁"                                 # "starts a new word"
PROTECTED = ["AI", "AIs", "A.I.", "GenAI", "OpenAI", "ChatGPT", "LLM", "LLMs", "AGI", "NLP"]
PROTECTED_SET = set(PROTECTED)
PROTECTED_FORMS = frozenset(form for t in PROTECTED for form in (MARK + t, t))
MAX_CODEPOINT = 0x2100                          # Latin scripts, punctuation, currency; nothing above
FORMAT = "ai-washing-bpe"
VERSION = 2

_TRANSLATE = str.maketrans({
    "‘": "'", "’": "'", "‛": "'", "′": "'", "´": "'",
    "“": '"', "”": '"', "„": '"', "″": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "−": "-",
    "―": "—", "⁄": "/",
    "™": None, "℠": None,             # trademark / service mark
    "­": None,                             # soft hyphen inside a word
    MARK: " ",
})
_INVISIBLE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f​-‍⁠﻿]")
_SPACED_DASH = re.compile(r"(?<=\s)[­�](?=\s)")
_DOT_RUN = re.compile(r"\.{4,}")

_LETTERS = r"[^\W\d_]+"
_PROT_WORD = (r"(?:" + "|".join(re.escape(t) for t in sorted(PROTECTED, key=len, reverse=True))
              + r")(?![^\W\d_])")
_PRETOKEN = re.compile(
    r"(?<![^\W\d_])" + _PROT_WORD
    + r"|" + _LETTERS + r"(?:['\-](?!" + _PROT_WORD + r")" + _LETTERS + r")*"
    + r"|\d|\S")
_OUTSIDE = re.compile(r"[^\u0000-⃿]")


def normalize(text):
    text = _SPACED_DASH.sub("-", _INVISIBLE.sub("", text))
    text = unicodedata.normalize("NFKC", text.translate(_TRANSLATE)).translate(_TRANSLATE)
    return _DOT_RUN.sub("...", _SPACED_DASH.sub("-", text))


def pretokenize(text):
    """Normalized text -> words, single digits and single punctuation marks. A pretoken that starts the
    text or follows whitespace gets MARK in front."""
    out = []
    for m in _PRETOKEN.finditer(text):
        s = m.start()
        out.append(MARK + m.group() if s == 0 or text[s - 1].isspace() else m.group())
    return out


def _body(pretoken):
    return pretoken[1:] if pretoken.startswith(MARK) else pretoken


def _has_pair(w, a, b):
    return any(w[k] == a and w[k + 1] == b for k in range(len(w) - 1))


def _merge(w, a, b, merged):
    out, j = [], 0
    while j < len(w):
        if j < len(w) - 1 and w[j] == a and w[j + 1] == b:
            out.append(merged)
            j += 2
        else:
            out.append(w[j])
            j += 1
    return out


class Tokenizer:
    def __init__(self, vocab, merges, alphabet, meta=None):
        self.id_to_token = list(vocab)
        self.token_to_id = {t: i for i, t in enumerate(self.id_to_token)}
        self.merges = [tuple(p) for p in merges]
        self.ranks = {}
        for i, p in enumerate(self.merges):
            self.ranks.setdefault(p, i)
        self.alphabet_list = list(alphabet)
        self.alphabet = set(alphabet)
        self.meta = dict(meta or {})
        self._cache = {}
        self._check()

    def _check(self):
        """Refuse an inconsistent tokenizer instead of quietly encoding worse."""
        for i, s in enumerate(SPECIALS):
            if i >= len(self.id_to_token) or self.id_to_token[i] != s:
                raise ValueError(f"special token {s} must have id {i}")
        if len(self.token_to_id) != len(self.id_to_token):
            raise ValueError("vocab has duplicate tokens")
        if any(len(p) != 2 for p in self.merges):
            raise ValueError("every merge must be a pair")
        missing = [t for t in [MARK, *self.alphabet_list, *PROTECTED_FORMS] if t not in self.token_to_id]
        missing += [t for a, b in self.merges for t in (a, b, a + b) if t not in self.token_to_id]
        if missing:
            raise ValueError(f"vocab lacks {len(missing)} tokens, e.g. {missing[:5]}")

    def __len__(self):
        return len(self.id_to_token)

    def symbols(self, pretoken):
        """A pretoken as its starting symbols: MARK, then one symbol per character; characters outside the
        alphabet become UNK, and a run of them is a single UNK."""
        syms, rest = [], pretoken
        if pretoken.startswith(MARK):
            syms.append(MARK)
            rest = pretoken[1:]
        for ch in rest:
            if ch in self.alphabet:
                syms.append(ch)
            elif not syms or syms[-1] != UNK:
                syms.append(UNK)
        return syms

    def _bpe(self, syms):
        while len(syms) > 1:
            best, best_rank = None, None
            for k in range(len(syms) - 1):
                r = self.ranks.get((syms[k], syms[k + 1]))
                if r is not None and (best_rank is None or r < best_rank):
                    best, best_rank = k, r
            if best is None:
                break
            a, b = syms[best], syms[best + 1]
            syms = _merge(syms, a, b, a + b)
        return syms

    def _encode_pretoken(self, pretoken):
        hit = self._cache.get(pretoken)
        if hit is not None:
            return hit
        res = [pretoken] if _body(pretoken) in PROTECTED_SET else self._bpe(self.symbols(pretoken))
        if len(self._cache) >= 1_000_000:
            self._cache.clear()
        self._cache[pretoken] = res
        return res

    def tokenize(self, text):
        out = []
        for p in pretokenize(normalize(text)):
            toks = self._encode_pretoken(p)
            if out and out[-1] == UNK and toks[0] == UNK:
                toks = toks[1:]          # no space in between: touching unknown characters stay one [UNK]
            out.extend(toks)
        return out

    def encode(self, text):
        unk = self.token_to_id[UNK]
        return [self.token_to_id.get(t, unk) for t in self.tokenize(text)]

    def decode(self, ids):
        toks = [self.id_to_token[i] for i in ids if self.id_to_token[i] != PAD]
        return "".join(toks).replace(MARK, " ").strip()

    def save(self, path):
        data = {"format": FORMAT, "version": VERSION, "specials": SPECIALS, "protected": PROTECTED,
                "max_codepoint": MAX_CODEPOINT, "meta": self.meta, "alphabet": self.alphabet_list,
                "merges": [list(p) for p in self.merges], "vocab": self.id_to_token}
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=0)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("version") != VERSION:
            raise ValueError(f"{path} is not a {FORMAT} v{VERSION} tokenizer")
        if (data.get("specials") != SPECIALS or data.get("protected") != PROTECTED
                or data.get("max_codepoint") != MAX_CODEPOINT):
            raise ValueError(f"{path} was trained with different specials, protected terms or character range "
                             "than this code; retrain it")
        for key in ("vocab", "merges", "alphabet"):
            if not isinstance(data.get(key), list):
                raise ValueError(f"{path}: '{key}' is missing or not a list")
        meta = data.get("meta") or {}
        trained_on = meta.get("unicode_version")
        if trained_on and trained_on != unicodedata.unidata_version:
            warnings.warn(f"{path} was trained with Unicode {trained_on}, this Python has "
                          f"{unicodedata.unidata_version}; NFKC may differ for rare characters")
        return cls(data["vocab"], data["merges"], data["alphabet"], meta)


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

def count_pretokens(texts):
    counts = collections.Counter()
    for t in texts:
        counts.update(pretokenize(normalize(t)))
    return counts


def choose_alphabet(counts, min_char_count):
    chars = collections.Counter()
    for p, n in counts.items():
        for ch in _body(p):
            chars[ch] += n
    return sorted(ch for ch, n in chars.items()
                  if n >= min_char_count and ord(ch) < MAX_CODEPOINT and not ch.isspace())


def learn_merges(words, freqs, n_new, seen, min_pair_count=2, blocked=frozenset()):
    """Classic BPE: repeatedly merge the most frequent adjacent pair of symbols. Pair counts are updated
    only for the words that contain the merged pair, so each merge is cheap. Pairs containing UNK, or whose
    merge would produce a string in `blocked`, are never counted or merged. Returns (merges, new tokens)."""
    def countable(p):
        return UNK not in p and p[0] + p[1] not in blocked

    pair_counts = collections.defaultdict(int)
    where = collections.defaultdict(set)
    for i, w in enumerate(words):
        for p in zip(w, w[1:]):
            if countable(p):
                pair_counts[p] += freqs[i]
                where[p].add(i)
    heap = [(-n, p) for p, n in pair_counts.items()]
    heapq.heapify(heap)
    merges, new_tokens = [], []
    while len(new_tokens) < n_new and heap:
        neg, pair = heapq.heappop(heap)
        n = pair_counts.get(pair, 0)
        if n != -neg:
            continue                       # stale entry; the pair's current count is also in the heap
        if n < min_pair_count:
            break
        a, b = pair
        merged = a + b
        merges.append(pair)
        if merged not in seen:
            seen.add(merged)
            new_tokens.append(merged)
        touched = set()
        for i in where.pop(pair, ()):
            w = words[i]
            if not _has_pair(w, a, b):
                continue
            f = freqs[i]
            for p in zip(w, w[1:]):
                if countable(p):
                    pair_counts[p] -= f
                    touched.add(p)
            w = _merge(w, a, b, merged)
            words[i] = w
            for p in zip(w, w[1:]):
                if countable(p):
                    pair_counts[p] += f
                    where[p].add(i)
                    touched.add(p)
        for p in touched:
            c = pair_counts.get(p, 0)
            if c > 0:
                heapq.heappush(heap, (-c, p))
            else:
                pair_counts.pop(p, None)
    return merges, new_tokens


def train(counts, vocab_size=16000, min_char_count=100, min_word_count=2, min_pair_count=2):
    """counts: Counter of pretokens (from count_pretokens). Returns a Tokenizer."""
    alphabet = choose_alphabet(counts, min_char_count)
    base = SPECIALS + [form for t in PROTECTED for form in (MARK + t, t)] + [MARK] + alphabet
    if vocab_size <= len(base):
        raise ValueError(f"vocab_size {vocab_size} must exceed the {len(base)} base tokens")
    shaper = Tokenizer(base, [], alphabet)
    words, freqs = [], []
    for p in sorted(counts):
        n = counts[p]
        body = _body(p)
        if n < min_word_count or body in PROTECTED_SET or body.isdigit():
            continue                       # digits stay bare: "▁4" encodes as "▁", "4"
        syms = shaper.symbols(p)
        if len(syms) > 1:
            words.append(syms)
            freqs.append(n)
    merges, new_tokens = learn_merges(words, freqs, vocab_size - len(base), set(base), min_pair_count,
                                      blocked=PROTECTED_FORMS)
    meta = {"vocab_size_requested": vocab_size, "min_char_count": min_char_count,
            "min_word_count": min_word_count, "min_pair_count": min_pair_count,
            "distinct_pretokens": len(counts), "pretokens_used_for_merges": len(words),
            "unicode_version": unicodedata.unidata_version}
    return Tokenizer(base + new_tokens, merges, alphabet, meta)


# ---------------------------------------------------------------------------
# Corpus run and report
# ---------------------------------------------------------------------------

REPORT_TERMS = [
    "AI", "AI-powered", "non-AI", "artificial intelligence", "machine learning", "generative AI", "agentic",
    "large language models", "Copilot", "Gemini", "Agentforce", "hyperscaler", "hyperscalers", "inference",
    "Trainium", "Blackwell", "NotebookLM", "CHAIR", "HPAI", "EBITDA", "year-over-year", "basis points",
    "$4.2 billion", "grew 4.2", "23%",
]


def iter_rows(path, limit=None):
    csv.field_size_limit(10 ** 7)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if limit is not None and i >= limit:
                return
            yield row


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pct(xs, q):
    """Nearest-rank percentile; 0 for an empty list."""
    xs = sorted(xs)
    return xs[max(0, -(-q * len(xs) // 100) - 1)] if xs else 0


def build_report(tok, info, sample, outside_rows, fffd_rows):
    unk_id = tok.token_to_id[UNK]
    sent_lens, unk_tokens, total_tokens, unk_sents = [], 0, 0, 0
    enc = {}
    for uid, _, text in sample:
        ids = tok.encode(text)
        enc[uid] = len(ids)
        sent_lens.append(len(ids))
        total_tokens += len(ids)
        k = ids.count(unk_id)
        unk_tokens += k
        unk_sents += k > 0
    windows = []
    for j in range(0, len(sample) - 2, 3):
        trio = sample[j:j + 3]
        calls = {u.rsplit("_", 1)[0] for u, _, _ in trio}
        if len(calls) == 1:
            windows.append(sum(enc[u] for u, _, _ in trio) + 3)   # [CLS] prev [SEP] target [SEP] next
    n_win, n_sample = max(len(windows), 1), max(len(sample), 1)
    lines = [
        "# Tokenizer report", "",
        f"Corpus: `{info['corpus']}` (sha256 {info['sha256'][:16]}...), {info['rows']:,} sentences read"
        + (f" (limited to the first {info['limit']:,})" if info["limit"] else "") + ".",
        f"Vocabulary: {len(tok):,} tokens ({len(SPECIALS)} special, {len(PROTECTED_FORMS)} protected forms, "
        f"{len(tok.alphabet_list) + 1} base characters incl. the word marker, {len(tok.merges):,} merges).",
        f"Settings: {json.dumps(tok.meta)}.",
        f"Time: counting {info['count_s']:.0f}s, training {info['train_s']:.0f}s.", "",
        "## Lengths and unknowns",
        f"Measured on {len(sample):,} sample sentences (rows whose index mod 50 is 0, 1 or 2; they were part of "
        "training, which is fine for a tokenizer because it uses no labels).", "",
        "| measure | value |", "|---|---|",
        f"| tokens per sentence: mean / median / 95th / 99th / max | {statistics.fmean(sent_lens or [0]):.1f} / "
        f"{pct(sent_lens, 50)} / {pct(sent_lens, 95)} / {pct(sent_lens, 99)} / {max(sent_lens, default=0)} |",
        f"| tokens per window (prev + target + next + 3 specials): median / 95th / 99th | "
        f"{pct(windows, 50)} / {pct(windows, 95)} / {pct(windows, 99)} |",
        f"| windows longer than 128 tokens | {sum(w > 128 for w in windows) / n_win:.2%} |",
        f"| windows longer than 256 tokens | {sum(w > 256 for w in windows) / n_win:.2%} |",
        f"| [UNK] share of tokens | {unk_tokens / max(total_tokens, 1):.4%} |",
        f"| sentences with any [UNK] | {unk_sents:,} ({unk_sents / n_sample:.3%}) |", "",
        "## How terms are split", "", "| text | tokens |", "|---|---|",
    ]
    for t in REPORT_TERMS:
        lines.append(f"| {t} | {' · '.join(tok.tokenize(t))} |")
    lines += ["", "## Text outside the character range",
              f"Sentences with characters at or above U+{MAX_CODEPOINT:04X} after normalization (become [UNK]): "
              f"{sum(outside_rows.values()):,}. Top firms: "
              + ", ".join(f"{k} {v:,}" for k, v in outside_rows.most_common(10)) + ".",
              f"Of those, sentences with U+FFFD replacement characters not between spaces (broken encoding): "
              f"{sum(fffd_rows.values()):,}. Top firms: "
              + ", ".join(f"{k} {v:,}" for k, v in fffd_rows.most_common(10)) + ".",
              "Rare characters below that range (fewer than --min-char-count uses) also become [UNK]; they are "
              "included in the [UNK] rows of the table above.", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--corpus", default=str(CORPUS))
    ap.add_argument("--limit", type=int, default=None, help="read only the first N sentences")
    ap.add_argument("--vocab-size", type=int, default=16000)
    ap.add_argument("--min-char-count", type=int, default=100)
    ap.add_argument("--min-word-count", type=int, default=2)
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    args = ap.parse_args()

    t0 = time.time()
    counts = collections.Counter()
    sample, outside_rows, fffd_rows = [], collections.Counter(), collections.Counter()
    rows = 0
    for i, row in enumerate(iter_rows(args.corpus, args.limit)):
        text = normalize(row["text"])
        counts.update(pretokenize(text))
        rows += 1
        if _OUTSIDE.search(text):
            outside_rows[row["ticker"]] += 1
            if "�" in text:
                fffd_rows[row["ticker"]] += 1
        if i % 50 < 3:
            sample.append((row["unit_id"], row["ticker"], row["text"]))
        if rows % 1_000_000 == 0:
            print(f"  counted {rows:,} sentences, {len(counts):,} distinct pretokens ({time.time() - t0:.0f}s)",
                  flush=True)
    count_s = time.time() - t0
    print(f"counted {rows:,} sentences, {len(counts):,} distinct pretokens in {count_s:.0f}s", flush=True)

    t1 = time.time()
    tok = train(counts, args.vocab_size, args.min_char_count, args.min_word_count)
    train_s = time.time() - t1
    corpus = Path(args.corpus).resolve()
    tok.meta.update({"corpus_rows": rows, "corpus_sha256": file_sha256(corpus),
                     "corpus": str(corpus.relative_to(ROOT)) if corpus.is_relative_to(ROOT) else str(corpus)})
    print(f"trained {len(tok):,} tokens ({len(tok.merges):,} merges) in {train_s:.0f}s", flush=True)
    if len(tok) < args.vocab_size:
        print(f"WARNING: vocabulary is {len(tok):,} tokens, not the {args.vocab_size:,} requested: no pair occurs "
              f"at least {tok.meta['min_pair_count']} times any more. Size embeddings from len(tokenizer).")

    info = {"corpus": tok.meta["corpus"], "sha256": tok.meta["corpus_sha256"], "rows": rows,
            "limit": args.limit, "count_s": count_s, "train_s": train_s}
    report = build_report(tok, info, sample, outside_rows, fffd_rows)
    out = Path(args.out_dir)
    tok.save(out / "tokenizer.json")
    (out / "tokenizer_report.md").write_text(report, encoding="utf-8")
    try:
        print(report)
    except UnicodeEncodeError:  # a console that is not UTF-8 (Windows cp1252) cannot show the word-start mark
        print(report.encode("ascii", "replace").decode("ascii"))


if __name__ == "__main__":
    main()
