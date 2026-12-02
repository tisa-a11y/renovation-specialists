import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from closein_gate_and_scale_datum_calc import evaluate_closein_gates, convert_wall_datum, REQUIRED_GATES

class TestCloseinScaleCalc(unittest.TestCase):
    def test_closein_hold_vs_release(self):
        hold = evaluate_closein_gates(["framing_and_backing_verified"])
        self.assertEqual(hold["status"], "HOLD_DO_NOT_COVER")
        rel = evaluate_closein_gates(list(REQUIRED_GATES))
        self.assertEqual(rel["status"], "RELEASE_FOR_BOARD")

    def test_datum_roundtrip(self):
        fwd = convert_wall_datum(120.0, 96.0, x_in=30.0, y_aff_in=48.0)
        self.assertEqual(fwd["x_pct"], 25.0)
        self.assertEqual(fwd["y_top_pct"], 50.0)
        inv = convert_wall_datum(120.0, 96.0, x_pct=fwd["x_pct"], y_top_pct=fwd["y_top_pct"])
        self.assertEqual(inv["x_in"], 30.0)
        self.assertEqual(inv["y_aff_in"], 48.0)

if __name__ == "__main__":
    unittest.main()
