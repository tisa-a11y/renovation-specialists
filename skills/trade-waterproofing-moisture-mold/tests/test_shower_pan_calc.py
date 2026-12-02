import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from shower_pan_preslope_and_flood_calc import calc_shower_pan

class TestShowerPanCalc(unittest.TestCase):
    def test_centered_36x60_pan(self):
        r = calc_shower_pan(36.0, 60.0, 18.0, 30.0, 2.5)
        self.assertEqual(r["status"], "PASS")
        self.assertGreater(r["flood_test_2in_depth_gallons"], 18.0)

    def test_low_curb_fails(self):
        r = calc_shower_pan(36.0, 60.0, 18.0, 30.0, 1.5)
        self.assertEqual(r["status"], "FAIL_SHOWER_PAN")

if __name__ == "__main__":
    unittest.main()
