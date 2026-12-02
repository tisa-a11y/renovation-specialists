import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from cabinet_run_closure_and_filler_calc import compute_closure

class TestCabinetClosure(unittest.TestCase):
    def test_balanced_closure(self):
        r = compute_closure(120.0, [24.0, 36.0, 24.0], [30.0, 24.0 - 21.0])
        self.assertEqual(r["status"], "PASS")
        self.assertAlmostEqual(r["closure_verified_sum_in"], 120.0)

    def test_overflow_fails(self):
        r = compute_closure(96.0, [36.0, 36.0], [30.0])
        self.assertEqual(r["status"], "FAIL_OVERFLOW")

    def test_corner_requires_handle_clearance(self):
        r = compute_closure(61.0, [30.0, 30.0], [], corner_90_left=True, right_against_wall=True)
        self.assertEqual(r["status"], "FAIL_TIGHT_SCRIBE")

if __name__ == "__main__":
    unittest.main()
