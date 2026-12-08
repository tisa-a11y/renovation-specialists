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

# Existing scenario numbers, now explicit caller declarations (not activated by any source string).
FIXTURE_RULE = {"high_min_bottom_aff_in": 72.0, "low_max_top_aff_in": 12.0, "min_net_each_sq_in": 24.0, "source": "existing scenario fixture"}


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
            ],
            required_net_sq_in=100.0,
            requirement_source="existing scenario fixture",
        )
        self.assertAlmostEqual(res["gross_area_sq_in"], 132.0, places=2)
        self.assertAlmostEqual(res["net_free_area_sq_in"], 66.0, places=2)
        self.assertFalse(res["meets_required_net_area"])
        self.assertAlmostEqual(res["net_area_deficit_sq_in"], 34.0, places=2)
        self.assertIsNone(res["passes_cmc_100_sq_in"])  # deprecated named key: applicability unverified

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
            ],
            required_net_sq_in=100.0,
            requirement_source="existing scenario fixture",
            high_low_rule=FIXTURE_RULE,
        )
        self.assertAlmostEqual(res["net_free_area_sq_in"], 115.2, places=2)
        self.assertTrue(res["meets_required_net_area"])
        self.assertTrue(res["meets_declared_high_low_rule"])
        self.assertTrue(res["overall_pass"])
        self.assertEqual(res["overall_pass_covers"], ["meets_declared_high_low_rule", "meets_required_net_area"])
        self.assertIsNone(res["passes_lg_high_low_split"])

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
            ],
            required_net_sq_in=100.0,
            requirement_source="existing scenario fixture",
            high_low_rule=FIXTURE_RULE,
        )
        self.assertTrue(res["meets_required_net_area"])
        self.assertFalse(res["meets_declared_high_low_rule"])
        self.assertFalse(res["overall_pass"])

    def _cli(self, *args: str, check: bool = True) -> subprocess.CompletedProcess:
        script = SCRIPTS_DIR / "murphy_swing_and_louver_check.py"
        return subprocess.run([sys.executable, str(script), *args, "--json"], capture_output=True, text=True, check=check)

    GEOMETRY = ["--jamb-width", "28.4375", "--case-width", "27.1875", "--case-depth", "8.25",
                "--pivot-inset-x", "1.25", "--pivot-inset-y", "0.75", "--lock-bevel-deg", "8.0"]

    def test_cli_geometry_only_leaves_ventilation_site_and_appliance_unassessed(self) -> None:
        payload = json.loads(self._cli(*self.GEOMETRY).stdout)
        self.assertTrue(payload["swing"]["clears_jamb"])
        self.assertIsNone(payload["swing"]["clears_hallway"])
        self.assertIsNone(payload["passthrough"]["pass_before_hanging"])
        self.assertIsNone(payload["passthrough"]["move_in_before_hanging_mandatory"])
        self.assertIsNone(payload["passthrough"]["closet_depth_ok"])
        air = payload["makeup_air"]
        for k in ("net_free_area_sq_in", "meets_required_net_area", "meets_declared_high_low_rule",
                  "overall_pass", "passes_cmc_100_sq_in", "passes_lg_high_low_split"):
            self.assertIsNone(air[k], k)
        self.assertTrue(air["unassessed"])
        self.assertIn("appliance_width_in", payload["inputs"]["not_supplied"])
        self.assertFalse(payload["inputs"]["assumptions"]["pivot_inset_x_in"]["defaulted"])
        self.assertTrue(payload["inputs"]["assumptions"]["hinge_gap_in"]["defaulted"])

    def test_cli_complete_explicit_scenario(self) -> None:
        payload = json.loads(self._cli(
            *self.GEOMETRY, "--hallway-clear-width", "41.25", "--appliance-width", "27",
            "--appliance-open-door-depth", "55", "--rear-clearance", "4", "--closet-depth", "82.625",
            "--opening", "upper_grille:16:6:0.72:72.5:78.5", "--opening", "lower_grille:16:4:0.72:3:7",
            "--required-net-sq-in", "100", "--requirement-source", "caller scenario",
            "--high-low-rule", "72:12:24", "--high-low-rule-source", "caller scenario").stdout)
        self.assertTrue(payload["swing"]["clears_hallway"])
        self.assertTrue(payload["passthrough"]["move_in_before_hanging_mandatory"])
        self.assertTrue(payload["passthrough"]["closet_depth_ok"])
        air = payload["makeup_air"]
        self.assertAlmostEqual(air["net_free_area_sq_in"], 115.2, places=2)
        self.assertTrue(air["overall_pass"])
        self.assertEqual(air["requirement_declared_by"], "caller")
        self.assertEqual(air["high_low_rule"]["source"], "caller scenario")
        self.assertIsNone(air["passes_cmc_100_sq_in"])

    def test_cli_area_only_scenario_keeps_net_area_without_placement(self) -> None:
        # Existing consumer row (Unit 4 ChatGPT plugin e2e): 200 x 0.6 = 120.
        payload = json.loads(self._cli("--jamb-width", "36", "--case-width", "34", "--case-depth", "8",
                                       "--gross-cutout-sq-in", "200", "--louver-ratio", "0.6").stdout)
        air = payload["makeup_air"]
        self.assertAlmostEqual(air["net_free_area_sq_in"], 120.0, places=2)
        self.assertFalse(air["placement_known"])
        self.assertIsNone(air["overall_pass"])

    def test_invalid_ratio_or_nonfinite_input_is_rejected(self) -> None:
        for bad in (["--gross-cutout-sq-in", "200", "--louver-ratio", "1.5"],
                    ["--opening", "u:16:6:nan:72:78"]):
            proc = self._cli("--jamb-width", "36", "--case-width", "34", "--case-depth", "8", *bad, check=False)
            self.assertEqual(proc.returncode, 2, proc.stdout)
            self.assertEqual(proc.stdout, "")
        with self.assertRaises(ValueError):
            murphy.check_makeup_air_louvers([{"id": "x", "width_in": 10, "height_in": 10, "free_area_ratio": float("inf")}])


    # Review R1 F1: missing data leaves the requested check unassessed; independent known outputs survive.
    def test_missing_opening_dimension_or_partial_requirement_or_rule_is_unassessed_not_aborted(self) -> None:
        res = murphy.check_makeup_air_louvers(
            openings=[{"id": "upper", "width_in": 16.0, "free_area_ratio": 0.72, "bottom_aff_in": 72.5, "top_aff_in": 78.5}],
            required_net_sq_in=100.0,
            requirement_source="existing scenario fixture",
            high_low_rule={"high_min_bottom_aff_in": 72.0, "low_max_top_aff_in": 12.0, "source": "existing scenario fixture"},
        )
        self.assertIsNone(res["gross_area_sq_in"])
        self.assertIsNone(res["net_free_area_sq_in"])
        self.assertIsNone(res["meets_required_net_area"])
        self.assertIsNone(res["meets_declared_high_low_rule"])
        self.assertIsNone(res["overall_pass"])
        self.assertEqual(res["overall_pass_covers"], ["meets_declared_high_low_rule", "meets_required_net_area"])
        reasons = {u["check"]: u["reason"] for u in res["unassessed"]}
        self.assertIn("height not supplied", reasons["gross_area_sq_in"])
        self.assertIn("min_net_each_sq_in", reasons["meets_declared_high_low_rule"])

        known = murphy.check_makeup_air_louvers(
            openings=[{"id": "g", "width_in": 16.0, "height_in": 6.0, "free_area_ratio": 0.72}],
            required_net_sq_in=100.0,
        )
        self.assertAlmostEqual(known["net_free_area_sq_in"], 69.12, places=2)  # known output preserved
        self.assertIsNone(known["meets_required_net_area"])
        self.assertEqual(known["overall_pass_covers"], ["meets_required_net_area"])
        self.assertIn("requirement source not supplied", [u["reason"] for u in known["unassessed"]])

        payload = json.loads(self._cli(*self.GEOMETRY, "--opening", "u:16:6:0.72:72.5:78.5",
                                       "--required-net-sq-in", "100").stdout)
        self.assertTrue(payload["swing"]["clears_jamb"])
        self.assertAlmostEqual(payload["makeup_air"]["net_free_area_sq_in"], 69.12, places=2)
        self.assertIsNone(payload["makeup_air"]["overall_pass"])

    # Review R1 F2: contradictory or invalid physical values are rejected at the callable boundary and the CLI.
    def test_reversed_elevations_and_invalid_physical_inputs_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            murphy.check_makeup_air_louvers(
                [{"id": "rev", "width_in": 16, "height_in": 6, "free_area_ratio": 0.72, "bottom_aff_in": 73, "top_aff_in": 7}],
                high_low_rule=FIXTURE_RULE)
        proc = self._cli(*self.GEOMETRY, "--opening", "rev:16:6:0.72:73:7", check=False)
        self.assertEqual((proc.returncode, proc.stdout), (2, ""))
        for kwargs in ({"rear_clearance_in": -4.0}, {"appliance_width_in": -27.0}, {"jamb_clear_width_in": float("inf")}):
            args = dict(jamb_clear_width_in=28.4375, appliance_width_in=27.0, case_depth_in=8.25,
                        appliance_open_door_depth_in=55.0, rear_clearance_in=4.0, closet_depth_in=82.625)
            args.update(kwargs)
            with self.assertRaises(ValueError, msg=str(kwargs)):
                murphy.check_appliance_passthrough(**args)
        with self.assertRaises(ValueError):
            murphy.check_swing_and_hinge_clearance(jamb_clear_width_in=float("nan"), case_width_in=27.1875, case_depth_in=8.25)
        proc = self._cli(*self.GEOMETRY, "--appliance-open-door-depth", "55", "--rear-clearance", "-4", check=False)
        self.assertEqual((proc.returncode, proc.stdout), (2, ""))
        # Legitimate zero clearance is allowed and the arithmetic is unchanged.
        zero = murphy.check_appliance_passthrough(jamb_clear_width_in=28.4375, appliance_width_in=27.0, case_depth_in=8.25,
                                                  appliance_open_door_depth_in=55.0, rear_clearance_in=0.0, closet_depth_in=63.25)
        self.assertAlmostEqual(zero["required_closet_depth_in"], 63.25, places=4)
        self.assertTrue(zero["closet_depth_ok"])


if __name__ == "__main__":
    unittest.main()
