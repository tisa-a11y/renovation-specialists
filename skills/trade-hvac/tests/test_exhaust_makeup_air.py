import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from exhaust_duct_and_makeup_air_calc import check_dryer_exhaust, check_hood_makeup_air

class TestExhaustMakeupAir(unittest.TestCase):
    def test_dryer_35ft_limit(self):
        self.assertEqual(check_dryer_exhaust(22.0, elbows_90=2)["status"], "PASS")
        self.assertEqual(check_dryer_exhaust(28.0, elbows_90=2)["status"], "FAIL_DRYER_EQUIV_LENGTH")

    def test_hood_400_cfm_and_backdraft(self):
        r1 = check_hood_makeup_air(390.0, False, 6.0)
        self.assertEqual(r1["status"], "PASS")
        r2 = check_hood_makeup_air(600.0, True, 6.0)
        self.assertEqual(r2["status"], "HOLD_BACKDRAFT_HAZARD")
        self.assertTrue(r2["makeup_air_interlock_required"])

if __name__ == "__main__":
    unittest.main()
