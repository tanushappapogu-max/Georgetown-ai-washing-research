import collections
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sp493" / "model"))
import tokenizer as tk  # noqa: E402

M = tk.MARK
CORPUS = [
    "We launched our generative AI assistant this quarter.",
    "Revenue grew 23% year-over-year to $4.2 billion.",
    "Our agents wrote a record number of policies.",
    "Machine learning models improve fraud detection.",
    "GenAI and ChatGPT came up on every call.",
] * 20


def build(vocab_size=150):
    return tk.train(tk.count_pretokens(CORPUS), vocab_size=vocab_size, min_char_count=1)


class NormalizeAndPretokenize(unittest.TestCase):
    def test_normalize_quotes_spaces_dashes(self):
        self.assertEqual(tk.normalize("It’s “AI” costs–benefits"), "It's \"AI\" costs-benefits")

    def test_digits_split_and_word_marks(self):
        self.assertEqual(tk.pretokenize("Revenue grew 23% to $4.2B"),
                         [M + "Revenue", M + "grew", M + "2", "3", "%", M + "to", M + "$", "4", ".", "2", "B"])

    def test_hyphenated_word_stays_together(self):
        self.assertEqual(tk.pretokenize("year-over-year growth"), [M + "year-over-year", M + "growth"])

    def test_protected_terms(self):
        self.assertEqual(tk.pretokenize("GenAI, AI-powered xAI and A.I."),
                         [M + "GenAI", ",", M + "AI", "-", "powered", M + "xAI", M + "and", M + "A.I."])


class Training(unittest.TestCase):
    def test_first_merges_follow_frequency_then_alphabet(self):
        counts = collections.Counter({M + "low": 5, M + "lower": 2, M + "newest": 6, M + "widest": 3})
        tok = tk.train(counts, vocab_size=40, min_char_count=1, min_word_count=1)
        self.assertEqual(tok.merges[:3], [("e", "s"), ("es", "t"), ("l", "o")])

    def test_deterministic(self):
        a, b = build(), build()
        self.assertEqual(a.merges, b.merges)
        self.assertEqual(a.id_to_token, b.id_to_token)

    def test_specials_have_fixed_ids(self):
        tok = build()
        for i, s in enumerate(tk.SPECIALS):
            self.assertEqual(tok.token_to_id[s], i)

    def test_merges_never_cross_word_boundaries(self):
        for t in build().id_to_token:
            self.assertNotIn(M, t[1:], t)


class Encoding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tok = build()

    def test_round_trip(self):
        for s in CORPUS[:5] + ["Our generative agents grew 23%."]:
            self.assertEqual(self.tok.decode(self.tok.encode(s)), " ".join(tk.normalize(s).split()))

    def test_protected_term_is_one_token_even_if_unseen(self):
        self.assertEqual(self.tok.tokenize("NLP"), [M + "NLP"])
        toks = self.tok.tokenize("$AI.")
        self.assertIn("AI", toks)
        self.assertEqual("".join(toks), M + "$AI.")

    def test_unknown_characters_collapse_to_one_unk(self):
        toks = self.tok.tokenize("grew 売上高 and �")
        self.assertEqual(toks.count(tk.UNK), 2)
        self.assertEqual(self.tok.decode(self.tok.encode("grew 売上高")), "grew [UNK]")

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "tok.json"
            self.tok.save(path)
            again = tk.Tokenizer.load(path)
        for s in CORPUS[:5]:
            self.assertEqual(again.encode(s), self.tok.encode(s))


class AuditRegressions(unittest.TestCase):
    """Bugs found in the 2026-11-10 audit (four independent auditors); each test failed on the first version."""

    def test_protected_term_after_hyphen_is_split_out(self):
        self.assertEqual(tk.pretokenize("non-AI pre-ChatGPT non-AIDA"),
                         [M + "non", "-", "AI", M + "pre", "-", "ChatGPT", M + "non-AIDA"])

    def test_digits_look_the_same_after_a_space(self):
        counts = tk.count_pretokens(["Revenue grew 4.2 billion.", "Revenue was $4.2 billion."] * 20)
        tok = tk.train(counts, vocab_size=120, min_char_count=1)
        self.assertEqual(tok.tokenize("grew 4.2")[-3:], tok.tokenize("$4.2")[-3:])
        self.assertFalse([m for m in tok.merges if any(c.isdigit() for c in m[0] + m[1])])

    def test_merges_never_produce_a_protected_form(self):
        counts = collections.Counter({M + "HPAI": 50, M + "FAIR": 50, M + "AIDA": 50, M + "AI": 50, "AI": 50})
        tok = tk.train(counts, vocab_size=80, min_char_count=1, min_word_count=1)
        self.assertFalse([m for m in tok.merges if m[0] + m[1] in tk.PROTECTED_FORMS])
        for w in ("HPAI", "FAIR", "AIDA"):
            self.assertFalse(tk.PROTECTED_FORMS & set(tok.tokenize(w)), w)

    def test_touching_unknown_characters_are_one_unk(self):
        tok = build()
        for s in ["��", "売上高、利益"]:
            self.assertEqual(tok.tokenize(s), [M, tk.UNK], s)

    def test_normalize_is_idempotent(self):
        tricky = ["e", "=", " ", "­", "́", "̸", "�", "™", "½", "″", "‑",
                  "​", "\x80", " ", "¨", ".", "…", "▁", "A", "I", "-", "﻿", "\t"]
        rng = random.Random(7)
        for _ in range(20000):
            s = "".join(rng.choice(tricky) for _ in range(rng.randint(1, 8)))
            once = tk.normalize(s)
            self.assertEqual(tk.normalize(once), once, repr(s))

    def test_normalize_symbols_and_broken_dashes(self):
        self.assertEqual(tk.normalize("″x″ IQ™ ½ a​b"), '"x" IQ 1/2 ab')
        self.assertEqual(tk.normalize("Swinburne ­ Morgan, cost � margin, trans­formation"),
                         "Swinburne - Morgan, cost - margin, transformation")
        self.assertEqual(tk.normalize("Operator.......... 3 and a\x80b\x07c"), "Operator... 3 and abc")
        self.assertEqual(tk.pretokenize(tk.normalize("OpenAI™")), [M + "OpenAI"])

    def test_load_rejects_inconsistent_files(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "tok.json"
            build().save(path)
            data = json.loads(path.read_text(encoding="utf-8"))
            data["vocab"].remove("".join(data["merges"][-1]))
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                tk.Tokenizer.load(path)
            path.write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                tk.Tokenizer.load(path)

    def test_pct_is_nearest_rank(self):
        self.assertEqual(tk.pct(list(range(1, 21)), 95), 19)
        self.assertEqual(tk.pct([1, 2, 3, 4], 50), 2)
        self.assertEqual(tk.pct([], 50), 0)

    def test_report_survives_a_tiny_sample(self):
        info = {"corpus": "x", "sha256": "0" * 64, "rows": 2, "limit": 2, "count_s": 0, "train_s": 0}
        tk.build_report(build(), info, [("A_2021Q1_0", "A", "Hello."), ("A_2021Q1_1", "A", "Bye.")],
                        collections.Counter(), collections.Counter())


if __name__ == "__main__":
    unittest.main()
