"""Tests for our own classifier (sp493/model): attention, encoder, windows, masking, weak labels, label linking,
calibration and the DSL bias correction. Uses small random inputs; no transcript text is needed."""
import sys
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sp493" / "model"))

from attention import MultiHeadSelfAttention  # noqa: E402
from config import CLS, HEADS, MASK, PAD, SEP, ModelConfig  # noqa: E402
from dsl import dsl_ci, dsl_mean  # noqa: E402
from encoder import AITalkClassifier, Encoder, MaskedLM, count_params  # noqa: E402
import windows as W  # noqa: E402


class TestAttention(unittest.TestCase):
    def test_matches_pytorch_reference(self):
        """Our step-by-step attention computes the same thing as torch's scaled_dot_product_attention."""
        torch.manual_seed(0)
        att = MultiHeadSelfAttention(d_model=48, n_heads=4).eval()
        x = torch.randn(3, 7, 48)
        pad = torch.zeros(3, 7, dtype=torch.bool)
        pad[1, 5:] = True                                     # second example has two padding tokens
        ours, weights = att(x, pad, return_weights=True)
        q, k, v = att.qkv(x).chunk(3, dim=-1)
        q, k, v = (z.view(3, 7, 4, 12).transpose(1, 2) for z in (q, k, v))
        ref = torch.nn.functional.scaled_dot_product_attention(q, k, v, attn_mask=~pad[:, None, None, :])
        ref = att.out(ref.transpose(1, 2).reshape(3, 7, 48))
        self.assertTrue(torch.allclose(ours, ref, atol=1e-5))
        self.assertTrue(torch.allclose(weights.sum(-1), torch.ones(3, 4, 7)))
        self.assertEqual(float(weights[1, :, :, 5:].detach().abs().sum()), 0.0)   # nothing attends to padding


class TestEncoder(unittest.TestCase):
    def test_size_and_shapes(self):
        c = ModelConfig()
        self.assertTrue(15e6 < count_params(Encoder(c)) < 25e6)       # "~20M parameters" as planned
        small = ModelConfig(d_model=32, n_layers=2, n_heads=2, d_ff=64, vocab_size=100)
        ids = torch.randint(5, 100, (2, 10))
        seg = torch.ones_like(ids)
        self.assertEqual(MaskedLM(small)(ids, seg).shape, (2, 10, 100))
        at = torch.zeros_like(ids, dtype=torch.bool)
        at[0, 3] = at[1, 4] = True
        self.assertEqual(MaskedLM(small)(ids, seg, predict_at=at).shape, (2, 100))
        out = AITalkClassifier(small)(ids, seg, torch.tensor([0, 1]))
        self.assertEqual({h: tuple(v.shape) for h, v in out.items()}, {h: (2, len(c_)) for h, c_ in HEADS.items()})

    def test_padding_does_not_change_the_answer(self):
        torch.manual_seed(0)
        small = ModelConfig(d_model=32, n_layers=2, n_heads=2, d_ff=64, vocab_size=100, dropout=0.0)
        m = AITalkClassifier(small).eval()
        ids = torch.tensor([[CLS, 10, SEP, 11, 12, SEP, 13, SEP]])
        padded = torch.cat([ids, torch.full((1, 4), PAD)], 1)
        a = m(ids, torch.from_numpy(W.segments(ids.numpy())), torch.tensor([0]))
        b = m(padded, torch.from_numpy(W.segments(padded.numpy())), torch.tensor([0]))
        for h in HEADS:
            self.assertTrue(torch.allclose(a[h], b[h], atol=1e-5))


class TestWindows(unittest.TestCase):
    def test_target_kept_and_context_cut(self):
        prev, target, nxt = list(range(100, 160)), list(range(200, 240)), list(range(300, 360))
        win = W.assemble(prev, target, nxt, 64)
        self.assertEqual(len(win), 64)
        self.assertEqual(win[0], CLS)
        s1, s2 = [i for i, t in enumerate(win) if t == SEP][:2]
        self.assertEqual(win[s1 + 1:s2], target)              # the whole target survives
        self.assertEqual(win[1:s1], prev[-(s1 - 1):])         # previous sentence keeps its end
        self.assertEqual(win[s2 + 1], nxt[0])                 # next sentence keeps its start

    def test_segments(self):
        ids = np.array([[CLS, 7, SEP, 8, 9, SEP, 10, SEP, PAD]])
        self.assertEqual(W.segments(ids)[0].tolist(), [1, 0, 0, 1, 1, 1, 2, 2, 2])

    def test_clean_and_keep(self):
        self.assertEqual(W.clean("Thanks [00:12:34] everyone"), "Thanks everyone")
        self.assertFalse(W.keep("Operator"))
        self.assertTrue(W.keep("Thank you all"))


class TestMasking(unittest.TestCase):
    def test_bert_masking(self):
        import pretrain as P
        g = torch.Generator().manual_seed(0)
        ids = torch.randint(5, 1000, (64, 50))
        ids[:, 0], ids[:, 25], ids[:, 40:] = CLS, SEP, PAD
        inp, lab = P.mask_tokens(ids, 1000, 0.15, g)
        chosen = lab != -100
        self.assertFalse(chosen[:, 0].any() or chosen[:, 25].any() or chosen[:, 40:].any())
        self.assertTrue(0.12 < chosen.float().sum() / (ids.shape[0] * 38) < 0.18)
        self.assertTrue(torch.equal(lab[chosen], ids[chosen]))
        self.assertTrue(0.7 < (inp[chosen] == MASK).float().mean() < 0.9)


class TestWeakLabels(unittest.TestCase):
    def label(self, kind, unc, terms, text):
        import weak_labels as WL
        out = WL.label_row({"kind": kind, "uncertain": unc, "terms": terms}, text)
        return {h: (HEADS[h][v] if v >= 0 else None) for h, v in out.items()}

    def test_rules(self):
        self.assertEqual(self.label("ai", "0", "named AI product",
                                    "Can you talk about the NIM impact at the bank from deposit costs?")["about_ai"], "0")
        self.assertEqual(self.label("ai", "1", "model (bare)", "Our operating model continues to improve.")["about_ai"], "0")
        self.assertEqual(self.label("ai", "1", "agent", "Our insurance agents wrote record policies.")["about_ai"], "0")
        self.assertIsNone(self.label("ai", "1", "model (bare)", "The model is doing well on inference.")["about_ai"])
        a = self.label("ai", "0", "AI", "We deployed an AI assistant that cut handling time by 30% this quarter.")
        self.assertEqual((a["about_ai"], a["specificity"], a["actuality"]), ("1", "quantified", "realized"))
        b = self.label("ai", "0", "AI", "We believe AI could transform the industry over time.")
        self.assertEqual((b["tone"], b["specificity"], b["actuality"]), ("positive", "vague", "hypothetical"))
        self.assertEqual(self.label("ai", "0", "generative",
                                    "We will launch generative AI features next quarter.")["actuality"], "planned")
        self.assertIsNone(self.label("out", "0", "", "Revenue grew 4%.")["tone"])     # content heads only for AI
        self.assertIsNone(self.label("ai", "0", "named AI product", "NIM was a highlight.")["about_ai"])
        c = self.label("ai", "0", "AI", "Our risk management team uses AI for regulatory reports.")
        self.assertEqual(c["tone"], "neutral")

    def test_neighbors(self):
        import weak_labels as WL
        plain = {"uncertain": "0", "terms": ""}
        model = {"uncertain": "1", "terms": "model (bare)"}
        driving = {"uncertain": "1", "terms": "autonomous driving"}
        self.assertEqual(WL.use_neighbors([plain] * 4, [0, 0, 1, 0]), [0, -1, 1, -1])      # a "no" beside a "yes"
        self.assertEqual(WL.use_neighbors([model, plain], [-1, 0]), [0, 0])                # everyday word, no AI near
        self.assertEqual(WL.use_neighbors([model, plain], [-1, 1]), [-1, 1])               # everyday word beside AI
        self.assertEqual(WL.use_neighbors([driving, plain], [-1, 0]), [-1, 0])             # not an everyday word


class TestLabelLinking(unittest.TestCase):
    def test_link_by_text_even_when_ids_shifted(self):
        import labels as L
        by_call = {"ABC_2023Q1": [(10, "ABC_2023Q1_5", L.norm("Our AI assistant is now live.")),
                                  (11, "ABC_2023Q1_6", L.norm("Revenue grew."))]}
        items = [{"task": 1, "item": "V1", "source_unit_id": "ABC_2023Q1_6", "text": "Our AI assistant is now live."},
                 {"task": 1, "item": "V2", "source_unit_id": "ABC_2023Q1_6", "text": ""},
                 {"task": 1, "item": "V3", "source_unit_id": "XYZ_2023Q1_1", "text": "Nothing here."}]
        L.link(items, by_call)
        self.assertEqual((items[0]["row"], items[0]["matched_by"]), (10, "text (id had shifted)"))
        self.assertEqual((items[1]["row"], items[1]["matched_by"]), (11, "unit id"))
        self.assertIsNone(items[2]["row"])

    def test_folds_are_per_firm(self):
        import labels as L
        self.assertEqual(L.fold_of("JPM", 5), L.fold_of("JPM", 5))
        self.assertEqual(len({L.fold_of(t, 5) for t in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]}) > 1, True)


class TestCalibration(unittest.TestCase):
    def test_temperature_is_bounded_and_sensible(self):
        from finetune import fit_temperature
        torch.manual_seed(0)
        y = torch.randint(0, 2, (500,))
        overconfident = torch.nn.functional.one_hot(y, 2).float() * 10 + torch.randn(500, 2) * 6
        self.assertGreater(fit_temperature(overconfident, y), 1.0)          # softens overconfident logits
        self.assertLessEqual(fit_temperature(torch.zeros(500, 2), y), 20.0)  # no blow-up on useless logits


class TestCheckpoint(unittest.TestCase):
    def test_backup_survives_a_damaged_checkpoint(self):
        import tempfile
        import checkpoint as ck
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "latest.pt"
            ck.save({"step": 500}, path)
            ck.save({"step": 1000}, path)
            self.assertEqual(ck.load(path)["step"], 1000)
            self.assertEqual(ck.load(ck.prev_path(path))["step"], 500)
            path.write_bytes(b"half-written file")                # as if Colab died mid-save
            self.assertEqual(ck.load(path)["step"], 500)           # falls back to the backup
            self.assertIsNone(ck.load(Path(d) / "missing.pt"))


class TestDSL(unittest.TestCase):
    def test_exact_when_model_is_right(self):
        self.assertAlmostEqual(dsl_mean(30.0, 100, [1, 0, 1], [1, 0, 1], [10, 10, 10]), 0.30)

    def test_corrects_a_biased_model(self):
        """A model that over-predicts AI in one stratum: DSL recovers the true share on average; the model alone
        does not."""
        rng = np.random.default_rng(1)
        n = 20000
        stratum = rng.integers(0, 2, n)
        y = (rng.random(n) < np.where(stratum == 1, 0.3, 0.05)).astype(float)
        f = np.clip(y * 0.8 + np.where(stratum == 1, 0.25, 0.02), 0, 1)        # biased scores
        est = []
        for _ in range(200):
            idx = np.concatenate([rng.choice(np.flatnonzero(stratum == s), 100, replace=False) for s in (0, 1)])
            w = np.array([np.sum(stratum == stratum[i]) / 100 for i in idx])
            est.append(dsl_mean(f.sum(), n, y[idx], f[idx], w))
        self.assertLess(abs(np.mean(est) - y.mean()), 0.004)
        self.assertGreater(abs(f.mean() - y.mean()), 0.05)
        e, lo, hi = dsl_ci(f.sum(), n, y[idx], f[idx], w, stratum[idx], reps=300)
        self.assertTrue(lo <= e <= hi)


if __name__ == "__main__":
    unittest.main()
