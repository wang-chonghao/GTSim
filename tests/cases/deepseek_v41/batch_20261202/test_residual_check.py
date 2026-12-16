import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from residual_check import evaluate


class TestResiduals(unittest.TestCase):
    def setUp(self):
        names = ["quant_x_t32", "quant_y_t256", "qdq_a_fp4_t32", "qdq_a_fp8_t32", "sinkhorn_t32"]
        self.rows = [dict(case=k, group="Sinkhorn" if k.startswith("sink") else "Quant",
                          hot=3+i, final=2) for i,k in enumerate(names)]

    def test_excludes_whole_family_and_external_control(self):
        before = evaluate(self.rows)
        self.assertEqual(before["quant"]["median_gap_us"], 3.5)
        self.assertEqual(before["sinkhorn"]["median_gap_us"], 2.5)
        self.rows[-1]["hot"] = 500
        self.rows[0]["hot"] = 100
        self.rows[1]["hot"] = 120
        after = evaluate(self.rows)
        self.assertEqual(after["quant"]["median_gap_us"], 3.5)
        self.assertNotEqual(before["quant"]["diagnostic_mape"], after["quant"]["diagnostic_mape"])
        for fold in after.values():
            self.assertFalse(set(fold["training"]) & set(fold["held_out"]))
            self.assertNotIn("sinkhorn_t32", fold["training"])

    def test_rejects_duplicates_missing_samples_and_invalid_fields(self):
        for bad in [self.rows[:-1], self.rows + self.rows[:1]]:
            with self.assertRaises(ValueError):
                evaluate(bad)
        for patch in (dict(ref="reuse"), dict(hot=None), dict(final=float("nan")),
                      dict(group="Sinkhorn"), dict(case="qdq_unknown_t32")):
            with self.assertRaises(ValueError):
                evaluate([dict(self.rows[0], **patch)] + self.rows[1:])


if __name__ == "__main__":
    unittest.main()
