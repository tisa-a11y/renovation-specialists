import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from dwelling_load_and_voltage_drop_calc import calc_dwelling_load_220_82, calc_voltage_drop_and_dimmer

class TestDwellingLoadVdrop(unittest.TestCase):
    def test_220_82_load(self):
        r = calc_dwelling_load_220_82(1200, [1400, 1200, 5000], largest_hvac_va=3600)
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["minimum_standard_feeder_or_service_amps"], 100)

    def test_vdrop_pass_and_fail(self):
        ok = calc_voltage_drop_and_dimmer(12, 16.0, 50.0, voltage=120.0, fins_removed_sides=2)
        self.assertEqual(ok["status"], "PASS")
        self.assertEqual(ok["dimmer_derated_max_led_watts"], 97.5)
        bad = calc_voltage_drop_and_dimmer(14, 15.0, 120.0, voltage=120.0)
        self.assertEqual(bad["status"], "FAIL_VOLTAGE_DROP")

if __name__ == "__main__":
    unittest.main()
