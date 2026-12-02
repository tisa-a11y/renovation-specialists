#!/usr/bin/env python3
"""Unit tests for the project sidewall venting, dryer exhaust, kitchen hood, and bath fan calculator."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import vent_pitch_and_clearance_check as vpc  # noqa: E402


class TestSidewallVentGate(unittest.TestCase):
    def test_rejects_category1_gravity_horizontal_sidewall_vent(self) -> None:
        res = vpc.evaluate_sidewall_vent(
            mode="category1_gravity_sidewall",
            horizontal_run_ft=14.5,
            pitch_in_per_ft=0.25,
            property_line_ft=12.0,
            is_public_way=False,
            forced_air_inlet_within_10ft_vertical_ft=5.0,
            operable_opening_clearance_ft=6.0,
            cavity_height_in=66.0,
        )
        self.assertFalse(res["approved"])
        self.assertTrue(
            any("Category I" in v or "gravity" in v.lower() for v in res["violations"]),
            msg=f"Expected Category I gravity rejection in {res['violations']}",
        )

    def test_power_venter_fails_under_4ft_from_interior_property_line(self) -> None:
        res = vpc.evaluate_sidewall_vent(
            mode="mechanical_draft_power_venter",
            horizontal_run_ft=8.0,
            pitch_in_per_ft=0.25,
            property_line_ft=3.2,
            is_public_way=False,
            forced_air_inlet_within_10ft_vertical_ft=4.0,
            operable_opening_clearance_ft=5.0,
            cavity_height_in=66.0,
        )
        self.assertFalse(res["approved"])
        self.assertTrue(any("4.0 ft" in v or "property line" in v.lower() for v in res["violations"]))

    def test_power_venter_allows_public_way_and_computes_pitch_rise_in_66in_cavity(self) -> None:
        # the project West rear-yard / public-way style valid run: 14.5 ft @ 0.25 in/ft = 3.625 in rise
        res = vpc.evaluate_sidewall_vent(
            mode="mechanical_draft_power_venter",
            horizontal_run_ft=14.5,
            pitch_in_per_ft=0.25,
            property_line_ft=15.0,
            is_public_way=False,
            forced_air_inlet_within_10ft_vertical_ft=3.5,
            operable_opening_clearance_ft=4.5,
            cavity_height_in=66.0,
            outlet_start_height_in=28.0,
            vent_diameter_in=4.0,
        )
        self.assertTrue(res["approved"], msg=f"Unexpected violations: {res['violations']}")
        self.assertAlmostEqual(res["total_rise_in"], 3.625, places=3)
        self.assertTrue(res["fits_cavity_height"])

        # Public way exemption check (< 4.0 ft lot line distance on public way)
        res_pub = vpc.evaluate_sidewall_vent(
            mode="mechanical_draft_power_venter",
            horizontal_run_ft=10.0,
            pitch_in_per_ft=0.25,
            property_line_ft=1.0,
            is_public_way=True,
            forced_air_inlet_within_10ft_vertical_ft=3.5,
            operable_opening_clearance_ft=4.5,
            cavity_height_in=66.0,
        )
        self.assertTrue(res_pub["approved"], msg=f"Public way should pass lot-line check: {res_pub['violations']}")

    def test_power_venter_fails_forced_air_inlet_pitch_and_66in_cavity_overflow(self) -> None:
        res = vpc.evaluate_sidewall_vent(
            mode="mechanical_draft_power_venter",
            horizontal_run_ft=40.0,
            pitch_in_per_ft=0.125,
            property_line_ft=10.0,
            is_public_way=False,
            forced_air_inlet_within_10ft_vertical_ft=2.0,
            operable_opening_clearance_ft=4.5,
            cavity_height_in=66.0,
            outlet_start_height_in=56.0,
            vent_diameter_in=4.0,
        )
        self.assertFalse(res["approved"])
        self.assertFalse(res["fits_cavity_height"])
        joined = " | ".join(res["violations"])
        self.assertIn("0.25", joined)
        self.assertIn("3.0 ft", joined)

    def test_direct_vent_cat_iv_and_heat_pump_paths(self) -> None:
        dv_ok = vpc.evaluate_sidewall_vent(
            mode="direct_vent_cat_iv",
            horizontal_run_ft=14.5,
            pitch_in_per_ft=0.25,
            property_line_ft=6.0,
            is_public_way=False,
            operable_opening_clearance_ft=1.5,
            adjacent_building_opening_horizontal_ft=12.0,
            has_condensate_disposal_and_pan=True,
            cavity_height_in=66.0,
        )
        self.assertTrue(dv_ok["approved"], msg=f"Unexpected DV violations: {dv_ok['violations']}")

        dv_bad_lightwell = vpc.evaluate_sidewall_vent(
            mode="direct_vent_cat_iv",
            horizontal_run_ft=14.5,
            pitch_in_per_ft=0.25,
            property_line_ft=4.0,
            is_public_way=False,
            operable_opening_clearance_ft=1.5,
            adjacent_building_opening_horizontal_ft=6.0,
            has_condensate_disposal_and_pan=False,
            cavity_height_in=66.0,
        )
        self.assertFalse(dv_bad_lightwell["approved"])
        self.assertGreaterEqual(len(dv_bad_lightwell["violations"]), 2)

        hp = vpc.evaluate_sidewall_vent(
            mode="heat_pump",
            horizontal_run_ft=0.0,
            pitch_in_per_ft=0.0,
            property_line_ft=5.0,
        )
        self.assertTrue(hp["approved"])
        self.assertFalse(hp["requires_combustion_flue"])
        self.assertTrue(hp["rebate_pre_purchase_guard_required"])


class TestDryerHoodAndBathExhaust(unittest.TestCase):
    def test_dryer_cmc_base_14ft_and_extra_elbow_deductions(self) -> None:
        # 10 ft straight + two 90-deg elbows -> 0 extra deduction -> eq length 10.0 <= 14.0 PASS
        ok = vpc.evaluate_dryer_duct(
            straight_run_ft=10.0,
            elbows_90=2,
            elbows_45=0,
            diameter_in=4.0,
            wall_thickness_in=0.016,
            material="rigid_metal",
            screws_in_airstream=False,
            has_screen_at_cap=False,
            has_backdraft_damper=True,
            property_line_clearance_ft=4.0,
            opening_clearance_ft=3.5,
            in_closet=True,
            closet_makeup_air_sq_in=100.0,
        )
        self.assertTrue(ok["approved"], msg=f"Unexpected dryer violations: {ok['violations']}")
        self.assertAlmostEqual(ok["elbow_deduction_ft"], 0.0)
        self.assertAlmostEqual(ok["max_allowed_straight_ft"], 14.0)
        self.assertAlmostEqual(ok["equivalent_length_cmc_ft"], 10.0)

        # 10 ft straight + four 90-deg elbows (-4 ft) + one 45-deg elbow (-1 ft) -> max straight 9.0 ft -> 10.0 > 9.0 FAIL
        too_long = vpc.evaluate_dryer_duct(
            straight_run_ft=10.0,
            elbows_90=4,
            elbows_45=1,
            diameter_in=4.0,
            wall_thickness_in=0.016,
            material="rigid_metal",
            screws_in_airstream=False,
            has_screen_at_cap=False,
            has_backdraft_damper=True,
            property_line_clearance_ft=4.0,
            opening_clearance_ft=4.0,
        )
        self.assertFalse(too_long["approved"])
        self.assertAlmostEqual(too_long["elbow_deduction_ft"], 5.0)
        self.assertAlmostEqual(too_long["max_allowed_straight_ft"], 9.0)
        self.assertAlmostEqual(too_long["equivalent_length_cmc_ft"], 15.0)

    def test_dryer_flags_foil_vinyl_screws_screen_and_lightwell_clearances(self) -> None:
        bad = vpc.evaluate_dryer_duct(
            straight_run_ft=6.0,
            elbows_90=1,
            elbows_45=0,
            diameter_in=4.0,
            wall_thickness_in=0.010,
            material="foil",
            screws_in_airstream=True,
            has_screen_at_cap=True,
            has_backdraft_damper=False,
            property_line_clearance_ft=1.5,
            opening_clearance_ft=2.0,
            in_closet=True,
            closet_makeup_air_sq_in=60.0,
        )
        self.assertFalse(bad["approved"])
        joined = " | ".join(bad["violations"]).lower()
        self.assertIn("foil", joined)
        self.assertIn("screw", joined)
        self.assertIn("screen", joined)
        self.assertIn("3.0 ft", joined)
        self.assertIn("100", joined)

    def test_kitchen_hood_prescriptive_table_160_2_h_and_cmc_701_3_makeup_air(self) -> None:
        ok = vpc.evaluate_kitchen_hood_duct(
            duct_diameter_in=6.0,
            hood_outlet_diameter_in=6.0,
            duct_length_ft=18.0,
            elbows_count=2,
            material="rigid_metal",
            termination_diameter_in=6.0,
            hood_cfm=685,
            has_natural_draft_gas_appliance=False,
        )
        self.assertTrue(ok["prescriptive_table_160_2_h_pass"])
        self.assertTrue(ok["approved"])
        self.assertFalse(ok["california_has_400_cfm_irc_trigger"])
        self.assertFalse(ok["cmc_701_3_spillage_test_required"])

        # Natural-draft appliance present -> triggers CMC 701.3 spillage/makeup check; >25 ft / >3 elbows fails prescriptive table
        non_prescriptive = vpc.evaluate_kitchen_hood_duct(
            duct_diameter_in=6.0,
            hood_outlet_diameter_in=6.0,
            duct_length_ft=28.0,
            elbows_count=4,
            material="rigid_metal",
            termination_diameter_in=6.0,
            hood_cfm=685,
            has_natural_draft_gas_appliance=True,
        )
        self.assertFalse(non_prescriptive["prescriptive_table_160_2_h_pass"])
        self.assertTrue(non_prescriptive["cmc_701_3_spillage_test_required"])
        self.assertTrue(non_prescriptive["requires_measured_airflow_ecc"])

    def test_panasonic_fv_0511vqc1_housing_and_4in_vs_6in_static_pressure(self) -> None:
        # 6-inch duct at 110 CFM in 14.5-in bay -> passes cleanly with low static pressure
        res_6in = vpc.evaluate_bath_fan_duct(
            duct_diameter_in=6,
            straight_run_ft=18.0,
            elbows_90=2,
            target_cfm=110,
            joist_bay_clear_in=14.0,
            cavity_depth_in=66.0,
        )
        self.assertTrue(res_6in["approved"])
        self.assertEqual(res_6in["housing_dims_in"], [10.25, 10.25, 7.375])
        self.assertLessEqual(res_6in["estimated_static_pressure_iwc"], 0.25)

        # 4-inch duct at 110 CFM with 25 ft + 3 elbows -> static pressure penalty / warning vs 6-inch
        res_4in = vpc.evaluate_bath_fan_duct(
            duct_diameter_in=4,
            straight_run_ft=25.0,
            elbows_90=3,
            target_cfm=110,
            joist_bay_clear_in=14.0,
            cavity_depth_in=66.0,
        )
        self.assertFalse(res_4in["approved"])
        self.assertGreater(res_4in["estimated_static_pressure_iwc"], res_6in["estimated_static_pressure_iwc"])

    def test_cli_json_output(self) -> None:
        script_path = os.path.join(SCRIPT_DIR, "vent_pitch_and_clearance_check.py")
        proc = subprocess.run(
            [
                sys.executable,
                script_path,
                "sidewall",
                "--mode",
                "mechanical_draft_power_venter",
                "--run-ft",
                "14.5",
                "--pitch",
                "0.25",
                "--property-line-ft",
                "12.0",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["approved"])
        self.assertAlmostEqual(payload["total_rise_in"], 3.625, places=3)


if __name__ == "__main__":
    unittest.main()
