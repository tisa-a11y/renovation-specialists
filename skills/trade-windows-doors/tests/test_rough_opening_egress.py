import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from rough_opening_and_egress_calc import check_door_ro, check_egress_and_glazing

class TestRoughOpeningEgress(unittest.TestCase):
    def test_standard_30x80_door_ro(self):
        r = check_door_ro(30.0, 80.0)
        self.assertEqual(r["recommended_ro_width_in"], 32.0)
        self.assertEqual(r["recommended_ro_height_in"], 82.5)

    def test_egress_pass_and_fail(self):
        ok = check_egress_and_glazing(24.0, 36.0, 38.0, wet_zone_under_60in=True)
        self.assertEqual(ok["status"], "PASS")
        self.assertTrue(ok["safety_tempered_required"])
        bad = check_egress_and_glazing(18.0, 36.0, 46.0)
        self.assertEqual(bad["status"], "FAIL_EGRESS")
        self.assertEqual(len(bad["violations"]), 3)

if __name__ == "__main__":
    unittest.main()
