#!/usr/bin/env python3
"""Unit tests for the project structural joist/stud notch & bore checker and CMC 304.4 attic walkway calculator."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import joist_notch_bore_and_catwalk_check as jnb  # noqa: E402


class TestSawnJoistAndStudChecks(unittest.TestCase):
    def test_rejects_any_notch_in_middle_third_of_joist_span(self) -> None:
        res = jnb.evaluate_sawn_joist(
            nominal_size="2x8",
            lumber_era="edwardian_rough",
            span_in=144.0,
            notch_depth_in=0.5,
            notch_length_in=1.5,
            notch_pos_from_support_in=72.0,
        )
        self.assertFalse(res["approved"])
        self.assertTrue(any("middle third" in v.lower() or "middle 1/3" in v.lower() for v in res["violations"]))

    def test_outer_third_and_end_bearing_notch_limits_edwardian_vs_modern(self) -> None:
        # Edwardian rough 2x8 -> actual 2.0 x 7.75 (D/6 = 1.292 in, D/3 = 2.583 in, D/4 = 1.9375 in)
        edw_ok = jnb.evaluate_sawn_joist(
            nominal_size="2x8",
            lumber_era="edwardian_rough",
            span_in=144.0,
            notch_depth_in=1.25,
            notch_length_in=2.5,
            notch_pos_from_support_in=24.0,
        )
        self.assertTrue(edw_ok["approved"], msg=f"Edwardian 2x8 should pass 1.25 in notch: {edw_ok['violations']}")
        self.assertAlmostEqual(edw_ok["actual_depth_in"], 7.75)
        self.assertAlmostEqual(edw_ok["actual_width_in"], 2.0)

        # Modern S4S 2x8 -> actual 1.5 x 7.25 (D/6 = 1.208 in) -> same 1.25 in outer-third notch FAILS!
        mod_fail = jnb.evaluate_sawn_joist(
            nominal_size="2x8",
            lumber_era="modern_s4s",
            span_in=144.0,
            notch_depth_in=1.25,
            notch_length_in=2.5,
            notch_pos_from_support_in=24.0,
        )
        self.assertFalse(mod_fail["approved"])
        self.assertAlmostEqual(mod_fail["actual_depth_in"], 7.25)

        # End-bearing notch on modern 2x8 (pos = 0): D/4 = 1.8125 in -> 1.75 in PASSES
        end_ok = jnb.evaluate_sawn_joist(
            nominal_size="2x8",
            lumber_era="modern_s4s",
            span_in=144.0,
            notch_depth_in=1.75,
            notch_length_in=2.0,
            notch_pos_from_support_in=0.0,
            is_end_bearing_notch=True,
        )
        self.assertTrue(end_ok["approved"], msg=f"End bearing notch should pass: {end_ok['violations']}")

    def test_joist_bored_hole_diameter_and_2in_edge_and_notch_clearance(self) -> None:
        # Valid centered 2.25 in hole in modern 2x8 (7.25 in depth -> D/3 = 2.417 in; edge clear = (7.25 - 2.25)/2 = 2.5 >= 2.0 in)
        ok_bore = jnb.evaluate_sawn_joist(
            nominal_size="2x8",
            lumber_era="modern_s4s",
            span_in=144.0,
            hole_diameter_in=2.25,
            hole_edge_clear_top_in=2.5,
            hole_edge_clear_bottom_in=2.5,
            clear_to_nearest_notch_or_hole_in=3.0,
        )
        self.assertTrue(ok_bore["approved"], msg=f"Valid bore failed: {ok_bore['violations']}")

        # Fails edge clearance (< 2.0 in) and hole diameter (> D/3) and proximity (< 2.0 in)
        bad_bore = jnb.evaluate_sawn_joist(
            nominal_size="2x8",
            lumber_era="modern_s4s",
            span_in=144.0,
            hole_diameter_in=2.625,
            hole_edge_clear_top_in=1.5,
            hole_edge_clear_bottom_in=3.125,
            clear_to_nearest_notch_or_hole_in=1.25,
        )
        self.assertFalse(bad_bore["approved"])
        self.assertGreaterEqual(len(bad_bore["violations"]), 3)

    def test_bearing_vs_nonbearing_stud_bores_notches_and_nail_plate(self) -> None:
        # Bearing single modern 2x4 (3.5 in): max bore 40% = 1.40 in; max notch 25% = 0.875 in
        bear_fail = jnb.evaluate_wall_stud(
            nominal_size="2x4",
            lumber_era="modern_s4s",
            is_bearing=True,
            is_doubled=False,
            hole_diameter_in=1.75,
            hole_edge_clear_in=0.875,
        )
        self.assertFalse(bear_fail["approved"])

        # Bearing DOUBLED modern 2x4 w/ <= 2 successive studs: max bore 60% = 2.10 in -> 2.0 in PASSES, requires 1/16 steel plate since edge < 1.25 in (>= 5/8 in)
        bear_doubled_ok = jnb.evaluate_wall_stud(
            nominal_size="2x4",
            lumber_era="modern_s4s",
            is_bearing=True,
            is_doubled=True,
            successive_bored_studs=2,
            hole_diameter_in=2.0,
            hole_edge_clear_in=0.75,
        )
        self.assertTrue(bear_doubled_ok["approved"], msg=f"Doubled stud bore failed: {bear_doubled_ok['violations']}")
        self.assertTrue(bear_doubled_ok["requires_steel_nail_plate_1_16_in"])

        # Non-bearing modern 2x4: notch <= 40% (1.40 in), bore <= 60% (2.10 in), edge < 5/8 in FAILS
        nonbear_edge_fail = jnb.evaluate_wall_stud(
            nominal_size="2x4",
            lumber_era="modern_s4s",
            is_bearing=False,
            hole_diameter_in=2.0,
            hole_edge_clear_in=0.5,
        )
        self.assertFalse(nonbear_edge_fail["approved"])


class TestAtticWalkwayAndHatchPassThrough(unittest.TestCase):
    def test_unit4_reconciled_walkway_15_8ft_and_4_osb_sheets_and_furnace_pass(self) -> None:
        # Hatch East edge (124, 74) -> SW Dining North platform edge (174, 213.5): dx=50, dy=139.5 -> 189.5 in = 15.79 ft
        res = jnb.evaluate_attic_walkway_and_hatch(
            hx_in=124.0,
            hy_in=74.0,
            fx_in=174.0,
            fy_in=213.5,
            cavity_headroom_in=66.0,
            walkway_width_in=24.0,
            sheathing_thickness_in=0.71875,
            platform_width_in=30.0,
            platform_depth_in=30.0,
            hatch_clear_w_in=24.0,
            hatch_clear_l_in=36.0,
            furnace_dims_in=(33.25, 14.19, 29.0),
        )
        self.assertTrue(res["approved"], msg=f"the project baseline should pass: {res['violations']}")
        self.assertAlmostEqual(res["walkway_length_in"], 189.5, places=2)
        self.assertAlmostEqual(res["walkway_length_ft"], 15.79, places=2)
        self.assertEqual(res["walkway_osb_sheets"], 3)
        self.assertEqual(res["platform_and_lid_osb_sheets"], 1)
        self.assertEqual(res["total_4x8_osb_sheets"], 4)
        self.assertTrue(res["furnace_end_first_fits"])
        self.assertAlmostEqual(res["furnace_total_clearance_short_in"], 9.81, places=2)
        self.assertAlmostEqual(res["furnace_total_clearance_long_in"], 7.0, places=2)

    def test_walkway_fails_over_20ft_at_66in_cavity_or_thin_plywood_or_small_platform(self) -> None:
        bad = jnb.evaluate_attic_walkway_and_hatch(
            hx_in=112.0,
            hy_in=74.0,
            fx_in=174.0,
            fy_in=258.0,
            cavity_headroom_in=66.0,
            walkway_width_in=18.0,
            sheathing_thickness_in=0.375,
            platform_width_in=24.0,
            platform_depth_in=24.0,
            hatch_clear_w_in=14.0,
            hatch_clear_l_in=28.0,
            furnace_dims_in=(33.25, 14.19, 29.0),
        )
        self.assertFalse(bad["approved"])
        self.assertFalse(bad["furnace_end_first_fits"])
        self.assertGreater(bad["walkway_length_ft"], 20.0)
        self.assertGreaterEqual(len(bad["violations"]), 4)

    def test_cli_json_output(self) -> None:
        script_path = os.path.join(SCRIPT_DIR, "joist_notch_bore_and_catwalk_check.py")
        proc = subprocess.run(
            [
                sys.executable,
                script_path,
                "walkway",
                "--hx",
                "124",
                "--hy",
                "74",
                "--fx",
                "174",
                "--fy",
                "213.5",
                "--headroom-in",
                "66",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["approved"])
        self.assertEqual(payload["total_4x8_osb_sheets"], 4)


if __name__ == "__main__":
    unittest.main()
