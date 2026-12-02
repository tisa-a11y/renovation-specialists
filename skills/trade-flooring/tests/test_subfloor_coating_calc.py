import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from subfloor_flatness_and_coating_spread_calc import check_flooring_prep, calc_paint_gallons

class TestSubfloorCoatingCalc(unittest.TestCase):
    def test_floor_pass_and_hold(self):
        self.assertEqual(check_flooring_prep(200.0, 0.125, 0.25, 9.0, 8.0, True)["status"], "PASS")
        self.assertEqual(check_flooring_prep(200.0, 0.375, 0.25, 14.0, 8.0, True)["status"], "HOLD_SUBFLOOR_PREP")

    def test_paint_gallons(self):
        r = calc_paint_gallons(600.0, coats=2)
        self.assertEqual(r["purchase_whole_gallons"], 4)

if __name__ == "__main__":
    unittest.main()
