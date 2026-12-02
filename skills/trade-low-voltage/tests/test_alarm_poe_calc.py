import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from alarm_interconnect_and_poe_budget_calc import evaluate_low_voltage

class TestAlarmPoe(unittest.TestCase):
    def test_compliant_unit(self):
        r = evaluate_low_voltage(2, 1, 1, True, ["af", "at", "af"], 120.0, 140.0, 6.0)
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["required_smoke_alarms"], 3)
        self.assertEqual(r["required_co_alarms"], 1)

    def test_poe_and_separation_violation(self):
        r = evaluate_low_voltage(1, 1, 1, False, ["bt", "bt"], 100.0, 310.0, 1.0)
        self.assertEqual(r["status"], "FAIL_LV_CHECK")
        self.assertEqual(len(r["violations"]), 3)

if __name__ == "__main__":
    unittest.main()
