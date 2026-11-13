import csv
import gzip
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MODEL = Path(__file__).resolve().parent.parent / "sp493" / "model"
sys.path.insert(0, str(MODEL))
import check_tokenizer as ct  # noqa: E402
import tokenizer as tk  # noqa: E402

M = tk.MARK
SENTENCES = [
    "We launched our generative AI assistant this quarter.",
    "Revenue grew 23% year-over-year to $4.2 billion.",
    "non-AI demand, GenAI pilots and ChatGPT-style tools.",
    "The CHAIR of HPAI said 売上高 rose ™ ½.",
    "Our agents wrote a record number of policies.",
]


class ReferencePieces(unittest.TestCase):
    def test_reference_applies_merges_in_learned_order(self):
        merges = [("l", "o"), ("lo", "w"), (M, "low")]
        self.assertEqual(ct.ref_segment(M + "low", merges, set("low")), [M + "low"])
        self.assertEqual(ct.ref_segment("lowl", merges, set("low")), ["low", "l"])
        self.assertEqual(ct.ref_segment(M + "AI", merges, set("AI")), [M + "AI"])

    def test_expected_decode_collapses_touching_unknowns(self):
        self.assertEqual(ct.expected_decode("a 売上、b  c 売 売", set("abc")), ("a [UNK]b c [UNK] [UNK]", 3))


class CheckerCatchesBrokenTokenizers(unittest.TestCase):
    """Train a tiny tokenizer with the real command line, then break it on purpose: each break must FAIL."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp())
        cls.corpus = cls.dir / "sentences.csv.gz"
        with gzip.open(cls.corpus, "wt", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["unit_id", "ticker", "text"])
            w.writerow(["JUNK_0", "JUNK", "​"])
            for i in range(20):
                for j, s in enumerate(SENTENCES):
                    w.writerow([f"T_{i}_{j}", "T", s])
        subprocess.run([sys.executable, str(MODEL / "tokenizer.py"), "--corpus", str(cls.corpus), "--vocab-size", "150",
                        "--min-char-count", "1", "--out-dir", str(cls.dir / "out")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.path = cls.dir / "out" / "tokenizer.json"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir)

    def run_check(self, tok, path=None, retrain=False):
        lines = []
        fails = ct.check(tok, path or self.path, self.corpus, workers=1, retrain=retrain, log=lines.append)
        return fails, "\n".join(lines)

    def test_correct_tokenizer_passes_every_check(self):
        fails, out = self.run_check(tk.Tokenizer.load(self.path), retrain=True)
        self.assertFalse(fails, out)
        self.assertIn("ALL CHECKS PASSED", out)
        self.assertIn("JUNK_0", out)                      # the invisible-only sentence is listed for dropping
        self.assertIn(ct.RETRAIN_SAME, out)

    def test_encoder_that_ignores_later_merges_is_caught(self):
        tok = tk.Tokenizer.load(self.path)
        tok.ranks = {p: r for p, r in tok.ranks.items() if r < len(tok.merges) // 2}
        fails, out = self.run_check(tok)
        self.assertGreater(fails[ct.SPLIT], 0, out)
        self.assertEqual(fails[ct.ROUND_TRIP], 0)          # the text still round-trips: only the reference sees it

    def test_protected_token_inside_a_word_is_caught(self):
        tok = tk.Tokenizer.load(self.path)
        real = tok._encode_pretoken
        tok._encode_pretoken = lambda p: [M + "CH", "AI", "R"] if p == M + "CHAIR" else real(p)
        fails, out = self.run_check(tok)
        self.assertGreater(fails[ct.PROT_INSIDE], 0, out)

    def test_wrong_corpus_is_caught(self):
        tok = tk.Tokenizer.load(self.path)
        tok.meta["corpus_sha256"] = "0" * 64
        fails, out = self.run_check(tok, retrain=True)
        self.assertEqual(fails[ct.CORPUS_MATCH], 1, out)
        self.assertIn("retrain check skipped", out)

    def test_tokenizer_that_retraining_does_not_reproduce_is_caught(self):
        tok = tk.Tokenizer.load(self.path)
        tok.meta["vocab_size_requested"] = 140             # retraining now builds a different vocabulary
        path = self.dir / "edited.json"
        tok.save(path)
        fails, out = self.run_check(tk.Tokenizer.load(path), path=path, retrain=True)
        self.assertEqual(fails[ct.RETRAIN_SAME], 2, out)
        self.assertEqual(fails[ct.FILE_SAME], 0)


if __name__ == "__main__":
    unittest.main()
