"""Appendix of adoption buckets: rule boundaries, committed output shape, no text columns."""
import csv
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sp493" / "appendix_buckets"))
import make_bucket_appendix as mba  # noqa: E402


def calls(core_counts):
    return pd.DataFrame({"qi": range(len(core_counts)), "ai_core": core_counts})


class OnsetRuleTests(unittest.TestCase):
    def test_first_hit_followed_by_half_hits(self):
        self.assertEqual(mba.onset_quarter(calls([0, 3, 0, 0, 0, 3, 3, 0])), 5)   # q1: 2/7 later calls < half

    def test_exactly_half_counts(self):
        self.assertEqual(mba.onset_quarter(calls([0, 3, 0])), 1)                  # 1 of 2 calls from q1 on

    def test_never(self):
        self.assertTrue(np.isnan(mba.onset_quarter(calls([2, 2, 2, 0]))))

    def test_bucket_boundaries(self):
        cases = {"2021Q1": "pre", "2022Q3": "pre", "2022Q4": "w1", "2023Q2": "w1", "2023Q3": "mid",
                 "2024Q3": "mid", "2024Q4": "w2", "2026Q2": "w2", "": "never"}
        for q, b in cases.items():
            self.assertEqual(mba.bucket_of(q), b, q)


class CommittedAppendixTests(unittest.TestCase):
    path = ROOT / "sp493" / "appendix_buckets" / "appendix_adoption_buckets.csv"

    def setUp(self):
        if not self.path.exists():
            self.skipTest("appendix not generated")
        self.rows = list(csv.DictReader(open(self.path, encoding="utf-8")))

    def test_one_row_per_company_and_reported_counts(self):
        self.assertEqual(len(self.rows), len({r["ticker"] for r in self.rows}))
        counts = {}
        for r in self.rows:
            counts[r["bucket_code"]] = counts.get(r["bucket_code"], 0) + 1
        self.assertEqual(counts, {b[0]: b[3] for b in mba.BUCKETS})

    def test_columns_are_metadata_and_aggregates_only(self):
        cols = set(self.rows[0])
        self.assertFalse(cols & mba.FORBIDDEN)
        self.assertEqual(cols, {"ticker", "company", "gics_sector", "tech_or_nontech", "onset_quarter", "bucket",
                                "bucket_code", "post_period_core_ai_share_pct",
                                "bucket_without_nim_false_positive", "note"})

    def test_nim_column_only_differs_for_listed_banks(self):
        moves = {r["ticker"] for r in csv.DictReader(open(mba.NIM_MOVES, encoding="utf-8"))}
        differ = {r["ticker"] for r in self.rows if r["bucket"] != r["bucket_without_nim_false_positive"]}
        self.assertEqual(differ, moves)

    def test_matches_figure_one_source(self):
        src = pd.read_csv(mba.ONSETS, keep_default_na=False)
        got = {r["ticker"]: (r["bucket_code"], r["onset_quarter"]) for r in self.rows}
        for r in src.itertuples():
            self.assertEqual(got[r.ticker], (r.bucket, r.onset_quarter), r.ticker)


if __name__ == "__main__":
    unittest.main()
