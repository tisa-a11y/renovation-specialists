#!/usr/bin/env python3
"""Unit tests for 2025 CEC / SFEC box-fill (incl. 2023 >4 EGC rule), Wago 221 planner, and panel clearance checker."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import cec_box_fill_and_clearance_check as cec  # noqa: E402


class TestCecBoxFillWagoAndPanel(unittest.TestCase):
    def test_01_four_12_2_cables_in_4_11_16_deep_metal_box_passes_with_20_25_cu_in(self) -> None:
        res = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={12: 8},
            egc_count=4,
            largest_egc_awg=12,
            box_volume_cu_in=42.0,
        )
        self.assertTrue(res["passes"])
        self.assertAlmostEqual(res["total_required_cu_in"], 20.25, places=2)
        self.assertAlmostEqual(res["spare_cu_in"], 21.75, places=2)

    def test_02_2023_nec_over_four_egc_quarter_allowance_rule_matches_exact_table(self) -> None:
        # 2x 12/2 + 4x 14/2 = 4x#12 (9.00) + 8x#14 (16.00) + 6 EGCs (1.0 + 2*0.25 = 1.5 * 2.25 = 3.375 -> 3.38) = 28.38 cu in
        res = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={12: 4, 14: 8},
            egc_count=6,
            largest_egc_awg=12,
            box_volume_cu_in=42.0,
        )
        self.assertTrue(res["passes"])
        self.assertAlmostEqual(res["total_required_cu_in"], 28.38, places=2)

    def test_03_five_12_2_cables_with_clamps_crowds_small_box_and_fails(self) -> None:
        crowded = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={12: 10},
            egc_count=5,
            largest_egc_awg=12,
            internal_cable_clamps=2,
            box_volume_cu_in=21.0,
        )
        self.assertFalse(crowded["passes"])
        self.assertTrue(any("CEC_314_16_BOX_OVERFILL" in v for v in crowded["violations"]))

    def test_04_three_gang_dimmer_box_with_seven_grounds_chains_two_wago_221_415(self) -> None:
        fill = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={14: 8},
            device_yokes=3,
            largest_yoke_awg=14,
            egc_count=7,
            largest_egc_awg=14,
            box_volume_cu_in=54.0,
        )
        self.assertTrue(fill["passes"])
        wago = cec.plan_wago_221_splices([
            {"id": "constant_hot", "role": "hot", "wire_count": 4, "breaker_amps": 15, "awgs": [14]},
            {"id": "sw1", "role": "switched_hot", "wire_count": 2, "breaker_amps": 15, "awgs": [14, 18]},
            {"id": "sw2", "role": "switched_hot", "wire_count": 2, "breaker_amps": 15, "awgs": [14, 18]},
            {"id": "sw3", "role": "switched_hot", "wire_count": 2, "breaker_amps": 15, "awgs": [14, 18]},
            {"id": "neutrals", "role": "neutral", "wire_count": 5, "breaker_amps": 15, "awgs": [14, 18]},
            {"id": "grounds", "role": "ground", "wire_count": 7, "breaker_amps": 15, "awgs": [14, 18]},
        ])
        self.assertTrue(wago["passes"])
        self.assertEqual(wago["wago_counts"], {"221-412": 3, "221-413": 0, "221-415": 4})
        self.assertEqual(len(wago["chained_jumpers"]), 1)

    def test_05_wago_rejects_14awg_branch_wire_on_20a_circuit_but_allows_mixed_grounds(self) -> None:
        bad = cec.plan_wago_221_splices([
            {"id": "bad_20a_hot", "role": "hot", "wire_count": 2, "breaker_amps": 20, "awgs": [12, 14]},
        ])
        self.assertFalse(bad["passes"])
        self.assertTrue(any("CEC_240_4_D_MIXED_14AWG_ON_20A" in v for v in bad["violations"]))

        good_ground = cec.plan_wago_221_splices([
            {"id": "shared_ground_only", "role": "ground", "wire_count": 4, "breaker_amps": 20, "awgs": [12, 14]},
        ])
        self.assertTrue(good_ground["passes"])

    def test_06_sfec_110_26_deleted_height_exception_and_backside_red_zone_guard(self) -> None:
        short_headroom = cec.check_panel_clearances_and_backside_zone(working_height_in=74.0, jurisdiction="sfec_2025")
        self.assertFalse(short_headroom["passes"])
        self.assertTrue(any("SFEC_110_26_A_HEIGHT" in v for v in short_headroom["violations"]))

        backside_hit = cec.check_panel_clearances_and_backside_zone(
            panel_back_zone={"x_min_in": 13.0, "x_max_in": 27.5, "y_min_aff_in": 53.0, "y_max_aff_in": 77.0},
            proposed_backside_penetrations=[{"id": "cabinet_screw_bad", "x_in": 20.0, "y_aff_in": 60.0}],
        )
        self.assertFalse(backside_hit["passes"])
        self.assertEqual(len(backside_hit["backside_clashes"]), 1)

    def test_07_cli_box_fill_json(self) -> None:
        script = SCRIPTS_DIR / "cec_box_fill_and_clearance_check.py"
        proc = subprocess.run(
            [sys.executable, str(script), "box-fill", "--c12", "8", "--egcs", "4", "--box-vol", "42.0"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["passes"])
        self.assertAlmostEqual(payload["total_required_cu_in"], 20.25, places=2)


    def test_08_shallow_pancake_sconce_box_fails_12awg_feed_through_while_1_5_octagon_passes(self) -> None:
        pancake = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={12: 4},
            egc_count=2,
            largest_egc_awg=12,
            box_volume_cu_in=6.0,
        )
        self.assertFalse(pancake["passes"])
        self.assertAlmostEqual(pancake["total_required_cu_in"], 11.25, places=2)

        octagon = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={12: 4},
            egc_count=2,
            largest_egc_awg=12,
            box_volume_cu_in=15.5,
        )
        self.assertTrue(octagon["passes"])

    def test_09_six_14_2_lighting_hub_equals_27_cu_in_and_paired_neutrals_avoid_5port_overflow(self) -> None:
        fill6 = cec.calculate_cec_314_16_box_fill(
            conductors_by_awg={14: 12},
            egc_count=6,
            largest_egc_awg=14,
            box_volume_cu_in=42.0,
        )
        self.assertTrue(fill6["passes"])
        self.assertAlmostEqual(fill6["total_required_cu_in"], 27.0, places=2)

        wago = cec.plan_wago_221_splices([
            {"id": "pend_sw_hot", "role": "switched_hot", "wire_count": 3, "breaker_amps": 15, "awgs": [14]},
            {"id": "pend_neutral", "role": "neutral", "wire_count": 3, "breaker_amps": 15, "awgs": [14]},
            {"id": "eu2_sw_hot", "role": "switched_hot", "wire_count": 2, "breaker_amps": 15, "awgs": [14]},
            {"id": "eu2_neutral", "role": "neutral", "wire_count": 2, "breaker_amps": 15, "awgs": [14]},
            {"id": "grounds_7", "role": "ground", "wire_count": 7, "breaker_amps": 15, "awgs": [14]},
        ])
        self.assertTrue(wago["passes"])
        self.assertEqual(wago["wago_counts"], {"221-412": 2, "221-413": 2, "221-415": 2})


    def test_10_cec_334_23_attic_wooden_cable_guard_strips_height_and_roof_screw_rules(self) -> None:
        missing = cec.check_attic_cable_guard_strips(
            cable_height_in=0.30,
            guard_height_in=0.0,
            within_scuttle_ft=4.0,
            across_joist_tops=True,
        )
        self.assertFalse(missing["passes"])
        self.assertTrue(any("CEC_334_23_ATTIC_GUARD_MISSING" in v for v in missing["violations"]))

        flat_ok = cec.check_attic_cable_guard_strips(
            cable_height_in=0.30,
            guard_height_in=0.75,
            within_scuttle_ft=4.0,
            across_joist_tops=True,
            both_sides_guarded=True,
            fastened_to_roof_deck=False,
        )
        self.assertTrue(flat_ok["passes"])
        self.assertEqual(flat_ok["recommended_lumber_orientation"], "1x2_flat_0.75in")
        self.assertIn("1x2", flat_ok["shopping_item"])
        self.assertEqual(flat_ok["protection_role"], "physical_barrier_only_cable_jacket_provides_electrical_insulation")

        too_low = cec.check_attic_cable_guard_strips(
            cable_height_in=0.95,
            guard_height_in=0.75,
            within_scuttle_ft=5.0,
            across_joist_tops=True,
        )
        self.assertFalse(too_low["passes"])
        self.assertTrue(any("CEC_320_23_A_GUARD_SHORTER_THAN_CABLE" in v for v in too_low["violations"]))
        self.assertEqual(too_low["recommended_lumber_orientation"], "1x2_on_edge_or_stacked_1.50in")

        edge_ok = cec.check_attic_cable_guard_strips(
            cable_height_in=0.95,
            guard_height_in=1.50,
            within_scuttle_ft=5.0,
            across_joist_tops=True,
        )
        self.assertTrue(edge_ok["passes"])

        roof_screw_bad = cec.check_attic_cable_guard_strips(
            cable_height_in=0.30,
            guard_height_in=0.75,
            within_scuttle_ft=3.0,
            across_joist_tops=True,
            fastened_to_roof_deck=True,
        )
        self.assertFalse(roof_screw_bad["passes"])
        self.assertTrue(any("CEC_300_4_E_ROOF_DECK_FASTENER_FORBIDDEN" in v for v in roof_screw_bad["violations"]))

    def test_11_cli_attic_guard_json(self) -> None:
        script = SCRIPTS_DIR / "cec_box_fill_and_clearance_check.py"
        proc = subprocess.run(
            [
                sys.executable,
                str(script),
                "attic-guard",
                "--cable-height-in",
                "0.30",
                "--guard-height-in",
                "0.75",
                "--within-scuttle-ft",
                "4.0",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["passes"])
        self.assertGreaterEqual(payload["guard_height_in"], payload["cable_height_in"])


if __name__ == "__main__":
    unittest.main()
