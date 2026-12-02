import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import stick_yield_and_bay_solver as solver  # noqa: E402


class TestStickYieldAndBaySolver(unittest.TestCase):
    def test_impossible_three_pieces_per_8ft_stick_flagged(self) -> None:
        res = solver.check_per_stick_yield(
            piece_length_in=32.375,
            pieces_per_stick=3,
            stock_length_in=96.0,
            kerf_in=0.125,
            end_trim_in=0.5,
        )
        self.assertFalse(res["fits"])
        self.assertAlmostEqual(res["raw_pieces_sum_in"], 97.125, places=4)
        self.assertEqual(res["max_pieces_per_stick"], 2)
        self.assertIn("97.125", res["reason"])

    def test_valid_three_wainscot_stiles_per_8ft_stick_passes(self) -> None:
        res = solver.check_per_stick_yield(
            piece_length_in=29.25,
            pieces_per_stick=3,
            stock_length_in=96.0,
            kerf_in=0.125,
            end_trim_in=0.5,
        )
        self.assertTrue(res["fits"])
        self.assertAlmostEqual(res["pieces_plus_kerfs_in"], 88.0, places=4)
        self.assertAlmostEqual(res["total_consumed_in"], 88.5, places=4)
        self.assertEqual(res["max_pieces_per_stick"], 3)

    def test_ffd_optimizer_packs_12_stiles_into_4_sticks(self) -> None:
        pieces = [29.25] * 12
        plan = solver.optimize_stick_cuts(
            pieces_in=pieces,
            stock_length_in=96.0,
            kerf_in=0.125,
            end_trim_in=0.5,
            assumed_stick_count=4,
        )
        self.assertEqual(plan["sticks_needed"], 4)
        self.assertTrue(plan["assumption_valid"])
        self.assertEqual(len(plan["impossible_assumptions"]), 0)
        for stick in plan["sticks"]:
            self.assertEqual(stick["cuts_in"], [29.25, 29.25, 29.25])
            self.assertAlmostEqual(stick["pieces_plus_kerfs_in"], 88.0, places=4)
        self.assertAlmostEqual(plan["waste_pct"], (384.0 - 351.0) / 384.0 * 100.0, places=3)

    def test_ffd_optimizer_flags_impossible_stick_count_assumption(self) -> None:
        pieces = [32.375] * 12
        plan = solver.optimize_stick_cuts(
            pieces_in=pieces,
            stock_length_in=96.0,
            kerf_in=0.125,
            end_trim_in=0.5,
            assumed_stick_count=4,
        )
        self.assertEqual(plan["sticks_needed"], 6)
        self.assertFalse(plan["assumption_valid"])
        self.assertGreaterEqual(len(plan["impossible_assumptions"]), 1)

    def test_ffd_optimizer_supports_144_and_192_stock_and_oversize_guard(self) -> None:
        pieces = [68.0, 68.0, 45.5, 45.5, 32.625, 32.625]
        plan_144 = solver.optimize_stick_cuts(pieces_in=pieces, stock_length_in=144.0)
        plan_192 = solver.optimize_stick_cuts(pieces_in=pieces, stock_length_in=192.0)
        self.assertLessEqual(plan_192["sticks_needed"], plan_144["sticks_needed"])

        oversize = solver.optimize_stick_cuts(pieces_in=[95.75], stock_length_in=96.0, end_trim_in=0.5)
        self.assertFalse(oversize["assumption_valid"])
        self.assertGreaterEqual(len(oversize["impossible_assumptions"]), 1)

    def test_symmetric_bay_solver_deducts_casing_and_closes_within_16th(self) -> None:
        layout = solver.solve_symmetric_bays(
            gross_wall_in=50.75,
            left_deduction_in=5.25,
            right_deduction_in=0.0,
            bay_count=3,
            stile_or_reveal_w_in=2.5,
            mode="wainscot",
        )
        self.assertAlmostEqual(layout["net_span_in"], 45.5, places=4)
        self.assertAlmostEqual(layout["bay_width_in"], 35.5 / 3.0, places=4)
        self.assertEqual(len(layout["bays"]), 3)
        self.assertEqual(len(layout["stiles_or_margins"]), 4)
        self.assertTrue(layout["closure_within_16th"])
        self.assertLessEqual(abs(layout["rounded_sum_drift_in"]), 0.0625)

    def test_picture_frame_custom_margin_and_inner_clear_width(self) -> None:
        layout = solver.solve_symmetric_bays(
            gross_wall_in=132.0,
            left_deduction_in=5.25,
            right_deduction_in=5.25,
            bay_count=3,
            stile_or_reveal_w_in=3.5,
            outer_margin_w_in=4.0,
            frame_moulding_w_in=1.25,
            mode="picture_frame",
        )
        # net = 121.5; margins = 2*4.0 + 2*3.5 = 15.0; bays_total = 106.5 -> 35.5 each
        self.assertAlmostEqual(layout["net_span_in"], 121.5, places=4)
        self.assertAlmostEqual(layout["bay_width_in"], 35.5, places=4)
        self.assertAlmostEqual(layout["inner_clear_width_in"], 33.0, places=4)
        self.assertTrue(layout["closure_within_16th"])

    def test_electrical_box_clash_detection_flags_stile_hit_and_passes_clean_bay(self) -> None:
        # West Sink Wall: net 45.5", Stile 1 sits at 14.3333" .. 16.8333"
        clash_layout = solver.solve_symmetric_bays(
            gross_wall_in=45.5,
            bay_count=3,
            stile_or_reveal_w_in=2.5,
            mode="wainscot",
            electrical_boxes=[
                {"id": "BAD-OUTLET", "center_x_in": 15.5, "cover_half_w_in": 1.375}
            ],
        )
        self.assertTrue(clash_layout["has_clash"])
        self.assertEqual(clash_layout["clashes"][0]["device_id"], "BAD-OUTLET")

        # East Toilet Wall: starts at 35.0" bullnose stop, net 47.125" -> South bay 67.25"..79.625", T1 @ 73.4375"
        clean_layout = solver.solve_symmetric_bays(
            gross_wall_in=47.125,
            wall_start_x_in=35.0,
            bay_count=3,
            stile_or_reveal_w_in=2.5,
            mode="wainscot",
            electrical_boxes=[
                {"id": "T1-GFCI", "center_x_in": 73.4375, "cover_half_w_in": 1.75}
            ],
        )
        self.assertFalse(clean_layout["has_clash"])
        self.assertEqual(len(clean_layout["clashes"]), 0)

    def test_cli_json_roundtrip(self) -> None:
        script = SCRIPTS_DIR / "stick_yield_and_bay_solver.py"
        proc = subprocess.run(
            [
                sys.executable,
                str(script),
                "sticks",
                "--pieces",
                "29.25x12",
                "--stock",
                "96",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["sticks_needed"], 4)


if __name__ == "__main__":
    unittest.main()
