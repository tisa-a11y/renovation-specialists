#!/usr/bin/env python3
"""Unit tests for the project plumbing, drain slope, mixing-valve depth, skirted toilet, standpipe & gas-test gates."""
from __future__ import annotations

import io
import json
import pathlib
import sys
import unittest
from contextlib import redirect_stdout

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from plumbing_roughin_and_slope_check import (  # noqa: E402
    check_drain_slope_and_trap_arm,
    check_gas_pressure_test,
    check_mixing_valve_depth,
    check_skirted_toilet_roughin,
    check_washtower_standpipe,
    main,
)


class TestPlumbingRoughinAndSlopeCheck(unittest.TestCase):
    def test_01_slope_valid_2in_trap_arm_at_quarter_inch_per_foot(self) -> None:
        res = check_drain_slope_and_trap_arm(
            pipe_size_in=2.0,
            run_in=48.0,
            actual_drop_in=1.0,
            is_trap_arm=True,
            vent_type="atmospheric",
        )
        self.assertTrue(res["passes"], f"Unexpected violations: {res['violations']}")
        self.assertAlmostEqual(res["required_min_drop_in"], 1.0, places=4)
        self.assertAlmostEqual(res["actual_slope_in_per_ft"], 0.25, places=4)
        self.assertAlmostEqual(res["max_trap_arm_in"], 60.0, places=4)

    def test_02_slope_rejects_flat_back_pitched_and_undersloped_runs(self) -> None:
        flat = check_drain_slope_and_trap_arm(pipe_size_in=1.5, run_in=36.0, actual_drop_in=0.0)
        self.assertFalse(flat["passes"])
        self.assertTrue(any("BACK_PITCHED_OR_FLAT" in v for v in flat["violations"]))

        back = check_drain_slope_and_trap_arm(pipe_size_in=1.5, run_in=36.0, actual_drop_in=-0.25)
        self.assertFalse(back["passes"])
        self.assertTrue(any("BACK_PITCHED_OR_FLAT" in v for v in back["violations"]))

        under = check_drain_slope_and_trap_arm(pipe_size_in=1.5, run_in=36.0, actual_drop_in=0.375)
        self.assertFalse(under["passes"])
        self.assertTrue(any("UNDERSLOPED" in v for v in under["violations"]))

    def test_03_slope_enforces_cpc_table_1002_2_max_trap_arm_lengths(self) -> None:
        expected_max = {
            1.25: 30.0,
            1.5: 42.0,
            2.0: 60.0,
            3.0: 72.0,
            4.0: 120.0,
        }
        for size_in, max_len_in in expected_max.items():
            ok = check_drain_slope_and_trap_arm(
                pipe_size_in=size_in,
                run_in=max_len_in,
                actual_drop_in=(max_len_in / 12.0) * 0.25,
                is_trap_arm=True,
            )
            self.assertTrue(ok["passes"], f"Expected {size_in}in @ {max_len_in}in to pass: {ok['violations']}")
            too_long = check_drain_slope_and_trap_arm(
                pipe_size_in=size_in,
                run_in=max_len_in + 6.0,
                actual_drop_in=((max_len_in + 6.0) / 12.0) * 0.25,
                is_trap_arm=True,
            )
            self.assertFalse(too_long["passes"])
            self.assertTrue(any("EXCEEDS_MAX_TRAP_ARM_LENGTH" in v for v in too_long["violations"]))

    def test_04_slope_flags_crown_siphon_and_weir_drop_exceeding_pipe_diameter(self) -> None:
        # 1.5" trap arm over 36" (3 ft) with 2.25" drop -> 0.75"/ft (> 0.50"/ft) AND 2.25" > 1.5" pipe diameter
        steep = check_drain_slope_and_trap_arm(
            pipe_size_in=1.5,
            run_in=36.0,
            actual_drop_in=2.25,
            is_trap_arm=True,
        )
        self.assertFalse(steep["passes"])
        self.assertTrue(any("CROWN_SIPHON_SLOPE_RISK" in v for v in steep["violations"]))
        self.assertTrue(any("TRAP_WEIR_SIPHON_VIOLATION" in v for v in steep["violations"]))

    def test_05_slope_rejects_mechanical_aav_studor_vents_per_sfpc_901_1(self) -> None:
        for bad_vent in ("aav", "studor", "mechanical"):
            res = check_drain_slope_and_trap_arm(
                pipe_size_in=1.5,
                run_in=24.0,
                actual_drop_in=0.5,
                is_trap_arm=True,
                vent_type=bad_vent,
            )
            self.assertFalse(res["passes"])
            self.assertTrue(any("SFPC_901_1_AAV_BANNED" in v for v in res["violations"]))

    def test_06_valve_depth_unit4_stack_computes_exact_stringer_setback_window(self) -> None:
        # the project wet wall: 0.42" HardieBacker + 0.03" membrane + 0.125" thinset + 0.3125" AO 3x6 tile = 0.8875"
        res = check_mixing_valve_depth(
            backer_in=0.42,
            membrane_in=0.03,
            thinset_in=0.125,
            tile_in=0.3125,
            valve_body_to_guard_in=2.75,
            actual_stringer_setback_in=2.0,
        )
        self.assertTrue(res["passes"], f"Unexpected violations: {res['violations']}")
        self.assertAlmostEqual(res["wall_stack_in"], 0.8875, places=4)
        self.assertAlmostEqual(res["stringer_setback_flush_in"], 1.8625, places=4)
        self.assertAlmostEqual(res["stringer_setback_max_subflush_in"], 2.1125, places=4)
        self.assertAlmostEqual(res["guard_vs_finished_tile_in"], -0.1375, places=4)

    def test_07_valve_depth_flags_proud_and_buried_placements(self) -> None:
        proud = check_mixing_valve_depth(actual_stringer_setback_in=1.50)
        self.assertFalse(proud["passes"])
        self.assertGreater(proud["guard_vs_finished_tile_in"], 0.0)
        self.assertTrue(any("GUARD_PROUD_OF_TILE" in v for v in proud["violations"]))

        buried = check_mixing_valve_depth(actual_stringer_setback_in=2.30)
        self.assertFalse(buried["passes"])
        self.assertLess(buried["guard_vs_finished_tile_in"], -0.25)
        self.assertTrue(any("GUARD_BURIED_TOO_DEEP" in v for v in buried["violations"]))

    def test_08_skirted_10in_toilet_passes_with_finished_wall_top_flange_and_clear_stop(self) -> None:
        res = check_skirted_toilet_roughin(
            measured_bolt_center_in=10.25,
            measured_from="finished_wall",
            flange_height_vs_finished_floor_in=0.125,
            supply_offset_from_cl_in=8.0,
            supply_height_aff_in=7.0,
        )
        self.assertTrue(res["passes"], f"Unexpected violations: {res['violations']}")
        self.assertAlmostEqual(res["net_finished_roughin_in"], 10.25, places=4)

    def test_09_skirted_10in_toilet_catches_bare_stud_measurement_trap(self) -> None:
        # 10.5" off bare studs minus 0.50" drywall and 0.75" wainscot baseboard = 9.25" (< 10.0" FAIL!)
        trapped = check_skirted_toilet_roughin(
            measured_bolt_center_in=10.5,
            measured_from="bare_stud",
            drywall_in=0.50,
            wainscot_or_baseboard_in=0.75,
        )
        self.assertFalse(trapped["passes"])
        self.assertAlmostEqual(trapped["net_finished_roughin_in"], 9.25, places=4)
        self.assertTrue(any("INSUFFICIENT_FINISHED_ROUGHIN" in v for v in trapped["violations"]))
        self.assertTrue(any("BARE_STUD_DATUM_WARNING" in w for w in trapped["warnings"]))

        # 12.0" off bare studs minus 1.25" = 10.75" (>= 10.0" PASS, but still emits datum warning)
        properly_furred = check_skirted_toilet_roughin(
            measured_bolt_center_in=12.0,
            measured_from="bare_stud",
            drywall_in=0.50,
            wainscot_or_baseboard_in=0.75,
        )
        self.assertTrue(properly_furred["passes"])
        self.assertAlmostEqual(properly_furred["net_finished_roughin_in"], 10.75, places=4)
        self.assertTrue(any("BARE_STUD_DATUM_WARNING" in w for w in properly_furred["warnings"]))

    def test_10_skirted_10in_toilet_catches_bad_flange_height_and_skirt_stop_collision(self) -> None:
        recessed = check_skirted_toilet_roughin(
            measured_bolt_center_in=10.25,
            flange_height_vs_finished_floor_in=-0.25,
        )
        self.assertFalse(recessed["passes"])
        self.assertTrue(any("FLANGE_RECESSED_BELOW_FINISHED_FLOOR" in v for v in recessed["violations"]))

        proud_flange = check_skirted_toilet_roughin(
            measured_bolt_center_in=10.25,
            flange_height_vs_finished_floor_in=0.375,
        )
        self.assertFalse(proud_flange["passes"])
        self.assertTrue(any("FLANGE_TOO_PROUD_ROCKS_SKIRTED_BASE" in v for v in proud_flange["violations"]))

        collided_stop = check_skirted_toilet_roughin(
            measured_bolt_center_in=10.25,
            supply_offset_from_cl_in=6.0,
        )
        self.assertFalse(collided_stop["passes"])
        self.assertTrue(any("SKIRTED_TRAPWAY_STOP_COLLISION" in v for v in collided_stop["violations"]))

    def test_11_washtower_standpipe_validates_lg_wkg101hva_and_cpc_804_1(self) -> None:
        ok = check_washtower_standpipe(
            standpipe_diameter_in=2.0,
            standpipe_top_above_floor_in=40.0,
            standpipe_length_above_trap_weir_in=28.0,
            hose_insertion_depth_in=6.0,
        )
        self.assertTrue(ok["passes"], f"Unexpected violations: {ok['violations']}")

        bad_diam = check_washtower_standpipe(
            standpipe_diameter_in=1.5,
            standpipe_top_above_floor_in=40.0,
            standpipe_length_above_trap_weir_in=28.0,
            hose_insertion_depth_in=6.0,
        )
        self.assertFalse(bad_diam["passes"])
        self.assertTrue(any("UNDERSIZED_STANDPIPE_DIAMETER" in v for v in bad_diam["violations"]))

        bad_low = check_washtower_standpipe(
            standpipe_diameter_in=2.0,
            standpipe_top_above_floor_in=25.0,
            standpipe_length_above_trap_weir_in=19.0,
            hose_insertion_depth_in=6.0,
        )
        self.assertFalse(bad_low["passes"])
        self.assertTrue(any("LG_STANDPIPE_HEIGHT_OUT_OF_RANGE" in v for v in bad_low["violations"]))

        bad_weir = check_washtower_standpipe(
            standpipe_diameter_in=2.0,
            standpipe_top_above_floor_in=56.0,
            standpipe_length_above_trap_weir_in=45.0,
            hose_insertion_depth_in=6.0,
        )
        self.assertFalse(bad_weir["passes"])
        self.assertTrue(any("CPC_804_1_STANDPIPE_WEIR_LENGTH_VIOLATION" in v for v in bad_weir["violations"]))

        bad_hose = check_washtower_standpipe(
            standpipe_diameter_in=2.0,
            standpipe_top_above_floor_in=40.0,
            standpipe_length_above_trap_weir_in=28.0,
            hose_insertion_depth_in=10.0,
        )
        self.assertFalse(bad_hose["passes"])
        self.assertTrue(any("DRAIN_HOSE_SIPHON_INSERTION_EXCEEDED" in v for v in bad_hose["violations"]))

    def test_12_gas_pressure_test_enforces_cpc_1213_3(self) -> None:
        ok = check_gas_pressure_test(
            test_pressure_psi=10.5,
            duration_min=15.0,
            pressure_drop_psi=0.0,
            test_medium="air",
        )
        self.assertTrue(ok["passes"], f"Unexpected violations: {ok['violations']}")

        low_psi = check_gas_pressure_test(test_pressure_psi=8.0, duration_min=15.0, pressure_drop_psi=0.0)
        self.assertFalse(low_psi["passes"])
        self.assertTrue(any("INSUFFICIENT_TEST_PRESSURE" in v for v in low_psi["violations"]))

        short_hold = check_gas_pressure_test(test_pressure_psi=10.0, duration_min=10.0, pressure_drop_psi=0.0)
        self.assertFalse(short_hold["passes"])
        self.assertTrue(any("INSUFFICIENT_HOLD_DURATION" in v for v in short_hold["violations"]))

        leaking = check_gas_pressure_test(test_pressure_psi=10.0, duration_min=15.0, pressure_drop_psi=0.2)
        self.assertFalse(leaking["passes"])
        self.assertTrue(any("PRESSURE_DROP_DETECTED" in v for v in leaking["violations"]))

        bad_medium = check_gas_pressure_test(
            test_pressure_psi=10.0,
            duration_min=15.0,
            pressure_drop_psi=0.0,
            test_medium="oxygen",
        )
        self.assertFalse(bad_medium["passes"])
        self.assertTrue(any("PROHIBITED_GAS_TEST_MEDIUM" in v for v in bad_medium["violations"]))

    def test_13_cli_modes_produce_valid_json(self) -> None:
        cli_cases = [
            ["--mode", "slope", "--pipe-size", "2.0", "--run-in", "48", "--drop-in", "1.0"],
            ["--mode", "valve", "--actual-setback", "2.0"],
            ["--mode", "toilet", "--bolt-center", "10.25", "--measured-from", "finished_wall"],
            [
                "--mode",
                "standpipe",
                "--diameter-in",
                "2.0",
                "--top-aff-in",
                "40.0",
                "--above-weir-in",
                "28.0",
                "--insertion-in",
                "6.0",
            ],
            ["--mode", "gas-test", "--pressure-psi", "10.0", "--duration-min", "15.0", "--drop-psi", "0.0"],
        ]
        for argv in cli_cases:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main(argv)
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertTrue(payload["passes"], f"CLI {argv} failed: {payload}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
