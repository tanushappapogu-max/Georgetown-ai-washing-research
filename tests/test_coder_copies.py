"""make_coder_copies.check: catches leaked strata, non-opaque ids, wrong size; passes a clean synthetic sample."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sp493" / "validation"))
import make_coder_copies as mcc  # noqa: E402


def write(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class CoderCopyCheckTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = Path(self.dir.name)
        self.sample, self.key = d / "sample.csv", d / "key.csv"
        self.rows = [{c: "" for c in mcc.EXPECTED} for _ in range(10)]
        for i, r in enumerate(self.rows, 1):
            r.update(unit_id=f"V{i:04d}", ticker="XYZ", text="synthetic sentence", previous_unit="p" if i > 1 else "",
                     next_unit="n")
        write(self.key, ["unit_id", "period"], [{"unit_id": r["unit_id"], "period": "pre"} for r in self.rows])

    def tearDown(self):
        self.dir.cleanup()

    def run_check(self, fields=None, rows=None):
        write(self.sample, fields or mcc.EXPECTED, rows or self.rows)
        return mcc.check(self.sample, self.key, 5, 20)

    def test_clean_sample_passes(self):
        problems, stats = self.run_check()
        self.assertEqual(problems, [])
        self.assertEqual((stats["rows"], stats["with_previous"], stats["with_next"]), (10, 9, 10))

    def test_leaked_strata_column_fails(self):
        rows = [dict(r, filter_tier="core") for r in self.rows]
        problems, _ = self.run_check(mcc.EXPECTED + ["filter_tier"], rows)
        self.assertTrue(any("hidden strata" in p for p in problems))

    def test_real_unit_id_fails(self):
        rows = [dict(r) for r in self.rows]
        rows[0]["unit_id"] = "ABC_2023Q1_5"
        problems, _ = self.run_check(rows=rows)
        self.assertTrue(any("opaque" in p for p in problems))

    def test_prefilled_labels_fail(self):
        rows = [dict(r) for r in self.rows]
        rows[0]["coder1_about_ai"] = "1"
        problems, _ = self.run_check(rows=rows)
        self.assertTrue(any("already filled" in p for p in problems))

    def test_size_out_of_range_fails(self):
        problems = mcc.check(self.sample, self.key, 50, 60)[0] if self.run_check() else None
        self.assertTrue(any("rows, expected" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
