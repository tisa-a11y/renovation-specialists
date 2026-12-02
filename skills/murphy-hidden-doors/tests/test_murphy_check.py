import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import murphy_swing_and_louver_check as murphy  # noqa: E402


class TestMurphySwingAndLouverCheck(unittest.TestCase):
    def test_unbeveled_zero_offset_bookcase_binds_in_28_7_16_opening(self) -> None:
        res = murphy.check_swing_and_hinge_clearance(
            jamb_clear_width_in=28.4375,
            case_width_in=27.1875,
            case_depth_in=8.25,
            hinge_gap_in=0.25,
            pivot_inset_x_in=0.0,
            pivot_inset_y_in=0.0,
            lock_bevel_deg=0.0,
            casing_projection_in=0.0,
        )
        expected_diag = math.hypot(27.1875, 8.25)
        self.assertAlmostEqual(res["r_diag_raw_in"], expected_diag, places=4)
        self.assertGreater(res["max_x_reach_in"], 28.4375)
        self.assertFalse(res["clears_jamb"])

    def test_pivot_offset_and_lock_bevel_clears_28_7_16_opening(self) -> None:
        res = murphy.check_swing_and_hinge_clearance(
            jamb_clear_width_in=28.4375,
            case_width_in=27.1875,
            case_depth_in=8.25,
            hinge_gap_in=0.25,
            pivot_inset_x_in=1.25,
            pivot_inset_y_in=0.75,
            lock_bevel_deg=8.0,
            casing_projection_in=0.0,
            hallway_clear_width_in=41.25,
        )
        self.assertTrue(res["clears_jamb"])
        self.assertGreaterEqual(res["swing_clearance_in"], 0.0625)
        self.assertTrue(res["clears_hallway"])

    def test_lg_washtower_passes_before_hanging_and_fails_after_hanging(self) -> None:
        res = murphy.check_appliance_passthrough(
            jamb_clear_width_in=28.4375,
            appliance_width_in=27.0,
            case_depth_in=8.25,
            hinge_gap_in=0.25,
            pivot_inset_x_in=1.25,
            pivot_inset_y_in=0.75,
            appliance_open_door_depth_in=55.0,
            rear_clearance_in=4.0,
            closet_depth_in=82.625,
        )
        self.assertTrue(res["pass_before_hanging"])
        self.assertFalse(res["pass_after_hanging"])
        self.assertTrue(res["move_in_before_hanging_mandatory"])
        self.assertLess(res["clear_width_at_90_deg_in"], 21.0)
        self.assertTrue(res["closet_depth_ok"])

    def test_undersized_wood_slat_cutouts_fail_cmc_100_net_free_area(self) -> None:
        # 132 sq in gross looks > 100, but 50% wood slats yield only 66 sq in net!
        res = murphy.check_makeup_air_louvers(
            openings=[
                {
                    "id": "upper_grille",
                    "width_in": 12.0,
                    "height_in": 6.0,
                    "free_area_ratio": 0.50,
                    "bottom_aff_in": 73.0,
                    "top_aff_in": 79.0,
                },
                {
                    "id": "lower_grille",
                    "width_in": 12.0,
                    "height_in": 5.0,
                    "free_area_ratio": 0.50,
                    "bottom_aff_in": 2.0,
                    "top_aff_in": 7.0,
                },
            ]
        )
        self.assertAlmostEqual(res["gross_area_sq_in"], 132.0, places=2)
        self.assertAlmostEqual(res["net_free_area_sq_in"], 66.0, places=2)
        self.assertFalse(res["passes_cmc_100_sq_in"])
        self.assertAlmostEqual(res["cmc_deficit_sq_in"], 34.0, places=2)

    def test_stamped_metal_louvers_pass_cmc_100_and_lg_high_low_split(self) -> None:
        res = murphy.check_makeup_air_louvers(
            openings=[
                {
                    "id": "upper_grille",
                    "width_in": 16.0,
                    "height_in": 6.0,
                    "free_area_ratio": 0.72,
                    "bottom_aff_in": 72.5,
                    "top_aff_in": 78.5,
                },
                {
                    "id": "lower_grille",
                    "width_in": 16.0,
                    "height_in": 4.0,
                    "free_area_ratio": 0.72,
                    "bottom_aff_in": 3.0,
                    "top_aff_in": 7.0,
                },
            ]
        )
        self.assertAlmostEqual(res["net_free_area_sq_in"], 115.2, places=2)
        self.assertTrue(res["passes_cmc_100_sq_in"])
        self.assertTrue(res["passes_lg_high_low_split"])
        self.assertTrue(res["overall_pass"])

    def test_high_low_elevation_violation_caught(self) -> None:
        res = murphy.check_makeup_air_louvers(
            openings=[
                {
                    "id": "upper_too_low",
                    "width_in": 18.0,
                    "height_in": 6.0,
                    "free_area_ratio": 0.75,
                    "bottom_aff_in": 64.0,
                    "top_aff_in": 70.0,
                },
                {
                    "id": "lower_too_high",
                    "width_in": 18.0,
                    "height_in": 4.0,
                    "free_area_ratio": 0.75,
                    "bottom_aff_in": 11.0,
                    "top_aff_in": 15.0,
                },
            ]
        )
        self.assertTrue(res["passes_cmc_100_sq_in"])
        self.assertFalse(res["passes_lg_high_low_split"])
        self.assertFalse(res["overall_pass"])

    def test_cli_json_check(self) -> None:
        script = SCRIPTS_DIR / "murphy_swing_and_louver_check.py"
        proc = subprocess.run(
            [
                sys.executable,
                str(script),
                "--jamb-width",
                "28.4375",
                "--case-width",
                "27.1875",
                "--case-depth",
                "8.25",
                "--pivot-inset-x",
                "1.25",
                "--pivot-inset-y",
                "0.75",
                "--lock-bevel-deg",
                "8.0",
                "--gross-cutout-sq-in",
                "150.0",
                "--louver-ratio",
                "0.72",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["swing"]["clears_jamb"])
        self.assertTrue(payload["makeup_air"]["passes_cmc_100_sq_in"])
        self.assertTrue(payload["passthrough"]["move_in_before_hanging_mandatory"])


if __name__ == "__main__":
    unittest.main()
