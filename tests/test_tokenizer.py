import collections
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


if __name__ == "__main__":
    unittest.main()
