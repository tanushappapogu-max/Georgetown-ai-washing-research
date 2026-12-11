"""Ingesting the v2 coding sheet: rebuilding its key from the corpus, and turning it into training labels."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sp493" / "validation"))
sys.path.insert(0, str(ROOT / "sp493" / "model"))
import build_v2_key as K  # noqa: E402
import labels as L  # noqa: E402


def unit(uid, text, post="1", tier="official", kind="out", uncertain="0"):
    return {"unit_id": uid, "ticker": uid.split("_")[0], "calendar_year": "2024", "calendar_quarter": "1",
            "post_chatgpt": post, "source_tier": tier, "kind": kind, "uncertain": uncertain, "text": text,
            "words": str(len(text.split()))}


def row(sid, prev, sent, nxt, ai="0", tone=""):
    return {"sample_id": sid, "preceding_sentence": prev, "sentence": sent, "following_sentence": nxt,
            "about_AI": ai, "tone": tone, "coder": "X", "notes": ""}


CALLS = [
    [unit("AAA_2024Q1_0", "We opened many stores in the spring season."),
     unit("AAA_2024Q1_1", "Thank you all for joining us today."),
     unit("AAA_2024Q1_2", "Our AI tools helped customers a lot.", kind="ai")],
    [unit("BBB_2020Q1_0", "Margins were down in the second quarter again.", post="0"),
     unit("BBB_2020Q1_1", "Thank you all for joining us today.", post="0"),
     unit("BBB_2020Q1_2", "We expect a quiet year for our pricing.", post="0"),
     unit("BBB_2020Q1_3", "Yes.", post="0")],
]


class RebuildKey(unittest.TestCase):
    def build(self, sheet):
        found, pop = K.find(sheet, iter(CALLS))
        return {r["unit_id"]: r for r in K.key_rows(sheet, found, pop)}, pop

    def test_repeated_sentence_goes_to_the_call_whose_neighbors_match(self):
        key, _ = self.build([row("S1", "Margins were down in the second quarter again.",
                                 "Thank you all for joining us today.", "We expect a quiet year for our pricing.")])
        self.assertEqual(key["S1"]["source_unit_id"], "BBB_2020Q1_1")
        self.assertEqual((key["S1"]["period"], key["S1"]["matched_by"]), ("pre", "text"))

    def test_repeated_sentence_without_telling_neighbors_is_flagged(self):
        key, _ = self.build([row("S1", "", "Thank you all for joining us today.", "")])
        self.assertEqual(key["S1"]["matched_by"], "text_repeated")

    def test_changed_sentence_is_found_by_its_neighbors(self):
        key, _ = self.build([row("S1", "Thank you all for joining us today.",
                                 "We expect a quiet year for our pricing. Page 7", "Yes.")])
        self.assertEqual((key["S1"]["source_unit_id"], key["S1"]["matched_by"]), ("BBB_2020Q1_2", "context"))

    def test_sentence_outside_the_corpus_gets_no_weight(self):
        key, _ = self.build([row("S1", "One two three four five.", "A Mag 7 sentence nobody has.", "Six seven eight nine.")])
        self.assertEqual((key["S1"]["matched_by"], key["S1"].get("weight", "")), ("", ""))

    def test_weight_is_cell_population_over_cell_sample_and_short_none_units_do_not_count(self):
        key, pop = self.build([row("S1", "", "Margins were down in the second quarter again.", "")])
        self.assertEqual(pop[("pre", "official", "none")], 3)                # "Yes." is too short to count
        self.assertEqual(key["S1"]["weight"], 3.0)


class Eras(unittest.TestCase):
    def test_boundaries(self):
        u = unit("AAA_2024Q3_0", "x")
        self.assertEqual(K.era({**u, "post_chatgpt": "0", "calendar_year": "2022", "calendar_quarter": "4"}), "pre")
        self.assertEqual(K.era({**u, "calendar_year": "2022", "calendar_quarter": "4"}), "early")
        self.assertEqual(K.era({**u, "calendar_year": "2024", "calendar_quarter": "3"}), "early")
        self.assertEqual(K.era({**u, "calendar_year": "2024", "calendar_quarter": "4"}), "agent")
        self.assertEqual(K.era({**u, "calendar_year": "2026", "calendar_quarter": "1"}), "agent")


class ReadSheet(unittest.TestCase):
    def items(self, *sheets):
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i, rows in enumerate(sheets):
                paths.append(Path(d) / f"sheet{i}.csv")
                with open(paths[-1], "w", newline="", encoding="utf-8-sig") as f:    # Excel writes a BOM
                    w = csv.DictWriter(f, fieldnames=list(rows[0]))
                    w.writeheader()
                    w.writerows(rows)
            key = Path(d) / "key.csv"
            with open(key, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=K.FIELDS, restval="")
                w.writeheader()
                w.writerows({"unit_id": s, "source_unit_id": u, "ticker": "AAA", "period": "post", "source_tier": "fool",
                             "filter_tier": "core", "weight": "2.5"} for s, u in (("S1", "AAA_2024Q1_1"),
                                                                                 ("S2", "AAA_2024Q1_2"), ("S3", "")))
            items, rep = L.v2_items(paths, key)
            return {i["item"]: i for i in items}, rep["v2"]

    def test_one_coder(self):
        it, rep = self.items([row("S1", "", "a", "", "1", "Positive"), row("S2", "", "b", "", "0"),
                              row("S3", "", "c", "", "1", "neutral")])
        self.assertEqual((it["S1"]["about_ai"], it["S1"]["tone"], it["S1"]["weight"]), ("1", "positive", "2.5"))
        self.assertEqual((it["S2"]["about_ai"], it["S2"]["tone"]), ("0", ""))
        self.assertNotIn("S3", it)                                          # not in our corpus
        self.assertEqual(rep["not in the S&P 493"], 1)

    def test_tone_on_a_not_ai_sentence_is_ignored(self):
        it, _ = self.items([row("S1", "", "a", "", "0", "positive"), row("S2", "", "b", "", "1"), row("S3", "", "c", "")])
        self.assertEqual((it["S1"]["tone"], it["S2"]["tone"]), ("", ""))

    def test_blank_and_unclear_are_left_out(self):
        it, rep = self.items([row("S1", "", "a", "", ""), row("S2", "", "b", "", "unclear"), row("S3", "", "c", "")])
        self.assertEqual((it, rep["blank"], rep["unclear"]), ({}, 1, 1))

    def test_two_coders_keep_only_what_they_agree_on(self):
        it, rep = self.items(
            [row("S1", "", "a", "", "1", "positive"), row("S2", "", "b", "", "1", "neutral"), row("S3", "", "c", "")],
            [row("S1", "", "a", "", "1", "neutral"), row("S2", "", "b", "", "0"), row("S3", "", "c", "")])
        self.assertEqual((it["S1"]["about_ai"], it["S1"]["tone"]), ("1", ""))     # agree on AI, not on tone
        self.assertNotIn("S2", it)
        self.assertEqual(rep["coders disagree"], 1)

    def test_a_sheet_with_other_ids_is_refused(self):
        with self.assertRaises(SystemExit):
            self.items([row("V0001", "", "a", "", "1")])


if __name__ == "__main__":
    unittest.main()
