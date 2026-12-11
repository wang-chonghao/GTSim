"""Compiler-backed completion ancestry, with asynchronous control cases."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests/cases/microarchitecture/ce_l2_gemm'))
from audit_copy_boundaries import inspect


class CopyCompletionTests(unittest.TestCase):
    def test_synchronous_store_completion_precedes_aiu(self):
        result = inspect('tl-k16s8')
        self.assertEqual(result['tiles_per_operand'], 256)
        self.assertEqual(result['ordered_pairs'], 256)
        self.assertEqual(result['status'], 'completion_boundary_present')

    def test_async_operands_are_not_serialized_by_cta_barrier(self):
        for case in ('tl-k32s4', 'tl-k64s2'):
            with self.subTest(case=case):
                result = inspect(case)
                self.assertGreater(result['tiles_per_operand'], 0)
                self.assertEqual(result['ordered_pairs'], 0)


if __name__ == '__main__':
    unittest.main()
