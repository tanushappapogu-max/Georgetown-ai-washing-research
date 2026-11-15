import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sp493" / "validation"))
import build_ai_talk_sample as build  # noqa: E402
import score_ai_talk as st  # noqa: E402


def write(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class BuildPieces(unittest.TestCase):
    def test_period_split(self):
        self.assertEqual(build.period_of("0", "2022"), "pre")
        self.assertEqual(build.period_of("1", "2022"), "2023")          # calendar-Q4-2022 calls are post-launch
        self.assertEqual(build.period_of("1", "2023"), "2023")
        self.assertEqual(build.period_of("1", "2024"), "2024-26")

    def test_allocation_is_even_and_respects_capacity(self):
        cap = {("a",): 100, ("b",): 100, ("c",): 10}
        want = build.allocate_even(90, cap)
        self.assertEqual(sum(want.values()), 90)
        self.assertEqual(want[("c",)], 10)                             # a small cell gives all it has
        self.assertEqual(want[("a",)], want[("b",)])                   # the rest is split evenly
        self.assertEqual(sum(build.allocate_even(500, cap).values()), 210)   # never more than capacity

    def test_coder_assignment(self):
        a = build.assign_coders(40)
        self.assertEqual(a.count("both"), 15)                          # 3 of every 8
        self.assertEqual(a.count("A") + a.count("B"), 25)
        self.assertLessEqual(abs(a.count("A") - a.count("B")), 1)
        self.assertEqual(a[:3], ["both"] * 3)


class Scoring(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.d = Path(self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    def test_normalize_accepts_variants(self):
        self.assertEqual(st.normalize("tone", " Positive "), "positive")
        self.assertEqual(st.normalize("tone", "neg"), "negative")
        self.assertEqual(st.normalize("actuality", "done"), "realized")
        self.assertEqual(st.normalize("actuality", "realised"), "realized")
        self.assertEqual(st.normalize("specificity", "q"), "quantified")
        self.assertEqual(st.normalize("about_ai", "Yes"), "1")
        self.assertIsNone(st.normalize("tone", "great"))
        self.assertIsNone(st.normalize("tone", ""))

    def test_gold_rules(self):
        assigned = {"T1": "both", "T2": "both", "T3": "A", "T4": "B", "T5": "both"}
        a = {"T1": {"about_ai": "1", "tone": "positive"}, "T2": {"about_ai": "1", "tone": "positive"},
             "T3": {"about_ai": "1", "tone": "negative"}, "T5": {"about_ai": "0"}}
        b = {"T1": {"about_ai": "1", "tone": "positive"}, "T2": {"about_ai": "1", "tone": "neutral"},
             "T4": {"about_ai": "1", "tone": "neutral"}, "T5": {"about_ai": "0", "tone": "positive"}}
        gold, unresolved = st.gold_labels(a, b, {"T2": {}}, assigned)
        self.assertEqual(gold["T1"]["tone"], "positive")              # agreement
        self.assertNotIn("tone", gold["T2"])                          # disagreement, not adjudicated
        self.assertEqual(unresolved["tone"], 1)
        self.assertEqual(gold["T3"]["tone"], "negative")              # single-coded by A
        self.assertEqual(gold["T4"]["tone"], "neutral")               # single-coded by B
        self.assertEqual(gold["T5"], {"about_ai": "0"})               # not AI: content labels dropped
        gold, _ = st.gold_labels(a, b, {"T2": {"tone": "neutral"}}, assigned)
        self.assertEqual(gold["T2"]["tone"], "neutral")               # adjudication settles it

    def test_skipped_about_ai_counts_as_ai(self):
        p = self.d / "a.csv"
        write(p, ["item_id", "about_ai", "tone", "specificity", "actuality", "notes"],
              [{"item_id": "T1", "about_ai": "", "tone": "pos", "specificity": "vague", "actuality": "h"}])
        rows, unknown = st.read_sheet(p)
        self.assertEqual(rows["T1"], {"about_ai": "1", "tone": "positive", "specificity": "vague",
                                      "actuality": "hypothetical"})
        self.assertFalse(unknown)

    def test_pattern(self):
        self.assertEqual(st.pattern({"tone": "positive", "specificity": "vague", "actuality": "planned"}), 1)
        self.assertEqual(st.pattern({"tone": "positive", "specificity": "vague", "actuality": "realized"}), 0)
        self.assertEqual(st.pattern({"tone": "neutral", "specificity": "vague", "actuality": "planned"}), 0)
        self.assertIsNone(st.pattern({"tone": "positive", "specificity": "vague"}))

    def test_weighted_shares_match_hand_calculation(self):
        # cell 1: population 100, half positive; cell 2: population 300, all neutral -> positive = 50/400
        cells = {("pre", "tech", "qa"): (100, ["positive", "neutral"]), ("2023", "tech", "qa"): (300, ["neutral"] * 4)}
        s = st.weighted_shares(cells)
        self.assertAlmostEqual(s["positive"], 0.125)
        self.assertAlmostEqual(s["neutral"], 0.875)

    def test_end_to_end_agreement_and_estimates(self):
        key = [{"item_id": f"T{i}", "period": "pre" if i < 4 else "2024-26", "group": "non-tech", "section": "qa",
                "assigned": "both", "cell_population": 100} for i in range(8)]
        lab = [{"item_id": f"T{i}", "about_ai": "1", "tone": "positive" if i % 2 else "neutral",
                "specificity": "vague", "actuality": "planned"} for i in range(8)]
        cols = ["item_id", "about_ai", "tone", "specificity", "actuality"]
        write(self.d / "key.csv", list(key[0]), key)
        write(self.d / "a.csv", cols, lab)
        write(self.d / "b.csv", cols, lab)
        a, _ = st.read_sheet(self.d / "a.csv")
        b, _ = st.read_sheet(self.d / "b.csv")
        assigned = {r["item_id"]: "both" for r in key}
        agree = {(r["label"], r["category"]): r["estimate"] for r in st.agreement(a, b, assigned)}
        self.assertEqual(agree[("tone", "percent_agreement")], 1.0)
        self.assertEqual(agree[("tone", "kappa")], 1.0)
        gold, _ = st.gold_labels(a, b, {}, assigned)
        est = {(r["group"], r["label"], r["category"]): r["estimate"]
               for r in st.estimates(list(csv.DictReader(open(self.d / "key.csv"))), gold)}
        self.assertAlmostEqual(est[("overall", "tone", "positive")], 0.5)
        self.assertAlmostEqual(est[("overall", "pattern", "yes")], 0.5)
        self.assertAlmostEqual(est[("period=pre", "specificity", "vague")], 1.0)


if __name__ == "__main__":
    unittest.main()
