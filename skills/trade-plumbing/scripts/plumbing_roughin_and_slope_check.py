#!/usr/bin/env python3
"""Project-agnostic 2025 CPC / SFPC plumbing rough-in, drain slope, valve depth, skirted toilet, standpipe & gas-test calculator."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

CPC_TABLE_1002_2_MAX_TRAP_ARM_IN: Dict[float, float] = {
    1.25: 30.0,
    1.5: 42.0,
    2.0: 60.0,
    3.0: 72.0,
    4.0: 120.0,
}


def check_drain_slope_and_trap_arm(
    pipe_size_in: float,
    run_in: float,
    actual_drop_in: float,
    is_trap_arm: bool = False,
    vent_type: str = "atmospheric",
) -> Dict[str, Any]:
    violations: List[str] = []
    run_ft = run_in / 12.0 if run_in > 0 else 0.0
    min_slope_in_per_ft = 0.25 if (pipe_size_in <= 3.0 or is_trap_arm) else 0.125
    required_min_drop_in = run_ft * min_slope_in_per_ft
    actual_slope_in_per_ft = (actual_drop_in / run_ft) if run_ft > 0 else 0.0
    max_trap_arm_in = CPC_TABLE_1002_2_MAX_TRAP_ARM_IN.get(float(pipe_size_in), float(pipe_size_in) * 30.0)

    if actual_drop_in <= 0.0:
        violations.append(
            f"BACK_PITCHED_OR_FLAT: actual drop {actual_drop_in:.4f} in over {run_in:.2f} in is <= 0 (CPC 708.1)."
        )
    elif actual_drop_in + 1e-6 < required_min_drop_in:
        violations.append(
            f"UNDERSLOPED: actual slope {actual_slope_in_per_ft:.4f} in/ft < {min_slope_in_per_ft:.3f} in/ft minimum (CPC 708.1)."
        )

    if is_trap_arm:
        if run_in > max_trap_arm_in + 1e-6:
            violations.append(
                f"EXCEEDS_MAX_TRAP_ARM_LENGTH: {run_in:.2f} in exceeds CPC Table 1002.2 max {max_trap_arm_in:.1f} in for {pipe_size_in:.2f}-in pipe."
            )
        if actual_slope_in_per_ft > 0.50 + 1e-6:
            violations.append(
                f"CROWN_SIPHON_SLOPE_RISK: trap-arm slope {actual_slope_in_per_ft:.3f} in/ft > 0.50 in/ft risks crown/weir self-siphoning."
            )
        if actual_drop_in > pipe_size_in + 1e-6:
            violations.append(
                f"TRAP_WEIR_SIPHON_VIOLATION: total trap-arm fall {actual_drop_in:.3f} in exceeds {pipe_size_in:.2f}-in pipe diameter (CPC 1002.4)."
            )

    vent_norm = (vent_type or "atmospheric").strip().lower()
    if vent_norm in {"aav", "studor", "mechanical", "air_admittance", "cheater"}:
        violations.append(
            "SFPC_901_1_AAV_BANNED: Mechanical/Studor air-admittance valves are prohibited under CPC/SFPC 901.1 without explicit DBI approval; provide atmospheric vent."
        )

    return {
        "passes": len(violations) == 0,
        "pipe_size_in": pipe_size_in,
        "run_in": run_in,
        "actual_drop_in": actual_drop_in,
        "required_min_drop_in": round(required_min_drop_in, 4),
        "actual_slope_in_per_ft": round(actual_slope_in_per_ft, 4),
        "max_trap_arm_in": round(max_trap_arm_in, 4),
        "vent_type": vent_norm,
        "violations": violations,
    }


def check_mixing_valve_depth(
    backer_in: float = 0.42,
    membrane_in: float = 0.03,
    thinset_in: float = 0.125,
    tile_in: float = 0.3125,
    valve_body_to_guard_in: float = 2.75,
    max_subflush_tolerance_in: float = 0.25,
    actual_stringer_setback_in: float = 2.0,
) -> Dict[str, Any]:
    violations: List[str] = []
    wall_stack_in = backer_in + membrane_in + thinset_in + tile_in
    stringer_setback_flush_in = valve_body_to_guard_in - wall_stack_in
    stringer_setback_max_subflush_in = stringer_setback_flush_in + max_subflush_tolerance_in
    guard_vs_finished_tile_in = stringer_setback_flush_in - actual_stringer_setback_in

    if guard_vs_finished_tile_in > 1e-6:
        violations.append(
            f"GUARD_PROUD_OF_TILE: plaster guard protrudes +{guard_vs_finished_tile_in:.4f} in proud of finished tile (escutcheon gap risk)."
        )
    elif guard_vs_finished_tile_in < -(max_subflush_tolerance_in + 1e-6):
        violations.append(
            f"GUARD_BURIED_TOO_DEEP: plaster guard sits {guard_vs_finished_tile_in:.4f} in behind finished tile (< -{max_subflush_tolerance_in:.3f} in OEM limit; extension kit required)."
        )

    return {
        "passes": len(violations) == 0,
        "wall_stack_in": round(wall_stack_in, 4),
        "stringer_setback_flush_in": round(stringer_setback_flush_in, 4),
        "stringer_setback_max_subflush_in": round(stringer_setback_max_subflush_in, 4),
        "actual_stringer_setback_in": round(actual_stringer_setback_in, 4),
        "guard_vs_finished_tile_in": round(guard_vs_finished_tile_in, 4),
        "violations": violations,
    }


def check_skirted_toilet_roughin(
    measured_bolt_center_in: float,
    measured_from: str = "finished_wall",
    drywall_in: float = 0.50,
    wainscot_or_baseboard_in: float = 0.0,
    required_roughin_in: float = 10.0,
    flange_height_vs_finished_floor_in: float = 0.125,
    supply_offset_from_cl_in: float = 8.0,
    supply_height_aff_in: float = 7.0,
    min_skirt_supply_offset_in: float = 7.25,
) -> Dict[str, Any]:
    violations: List[str] = []
    warnings: List[str] = []
    datum = (measured_from or "finished_wall").strip().lower()

    if datum in {"bare_stud", "stud", "framing"}:
        net_finished = measured_bolt_center_in - drywall_in - wainscot_or_baseboard_in
        warnings.append(
            "BARE_STUD_DATUM_WARNING: Toilet rough-in is governed from FINISHED wall/wainscot/baseboard plane, not bare studs."
        )
    else:
        net_finished = measured_bolt_center_in

    if net_finished + 1e-6 < required_roughin_in:
        violations.append(
            f"INSUFFICIENT_FINISHED_ROUGHIN: net finished rough-in {net_finished:.3f} in < {required_roughin_in:.2f} in minimum; tank will hit wall."
        )
    if flange_height_vs_finished_floor_in < -1e-6:
        violations.append(
            f"FLANGE_RECESSED_BELOW_FINISHED_FLOOR: flange sits {flange_height_vs_finished_floor_in:.3f} in below finished tile (spacer/extender required)."
        )
    elif flange_height_vs_finished_floor_in > 0.25 + 1e-6:
        violations.append(
            f"FLANGE_TOO_PROUD_ROCKS_SKIRTED_BASE: flange protrudes +{flange_height_vs_finished_floor_in:.3f} in (> 0.25 in) and rocks 1-piece skirted base."
        )
    if abs(supply_offset_from_cl_in) + 1e-6 < min_skirt_supply_offset_in:
        violations.append(
            f"SKIRTED_TRAPWAY_STOP_COLLISION: supply offset {abs(supply_offset_from_cl_in):.2f} in < {min_skirt_supply_offset_in:.2f} in collides with 1-piece skirted trapway (use 7.5-8.5 in offset)."
        )

    return {
        "passes": len(violations) == 0,
        "measured_from": datum,
        "net_finished_roughin_in": round(net_finished, 4),
        "flange_height_vs_finished_floor_in": round(flange_height_vs_finished_floor_in, 4),
        "supply_offset_from_cl_in": round(supply_offset_from_cl_in, 4),
        "supply_height_aff_in": round(supply_height_aff_in, 4),
        "warnings": warnings,
        "violations": violations,
    }


def check_washtower_standpipe(
    standpipe_diameter_in: float,
    standpipe_top_above_floor_in: float,
    standpipe_length_above_trap_weir_in: float,
    hose_insertion_depth_in: float,
    oem_min_top_aff_in: float = 29.0,
    oem_max_top_aff_in: float = 96.0,
    max_hose_insertion_in: float = 8.0,
) -> Dict[str, Any]:
    violations: List[str] = []
    if standpipe_diameter_in + 1e-6 < 2.0:
        violations.append(
            f"UNDERSIZED_STANDPIPE_DIAMETER: {standpipe_diameter_in:.2f} in < 2.0 in minimum clothes-washer standpipe (CPC Table 702.1)."
        )
    if not (oem_min_top_aff_in - 1e-6 <= standpipe_top_above_floor_in <= oem_max_top_aff_in + 1e-6):
        violations.append(
            f"LG_STANDPIPE_HEIGHT_OUT_OF_RANGE: top {standpipe_top_above_floor_in:.1f} in AFF outside OEM {oem_min_top_aff_in:.0f}-{oem_max_top_aff_in:.0f} in pump head window."
        )
    if not (18.0 - 1e-6 <= standpipe_length_above_trap_weir_in <= 42.0 + 1e-6):
        violations.append(
            f"CPC_804_1_STANDPIPE_WEIR_LENGTH_VIOLATION: standpipe receptor {standpipe_length_above_trap_weir_in:.1f} in outside CPC 804.1 18-42 in above trap weir."
        )
    if hose_insertion_depth_in > max_hose_insertion_in + 1e-6:
        violations.append(
            f"DRAIN_HOSE_SIPHON_INSERTION_EXCEEDED: hose inserted {hose_insertion_depth_in:.1f} in (> {max_hose_insertion_in:.1f} in max) risks self-siphoning."
        )
    return {
        "passes": len(violations) == 0,
        "standpipe_diameter_in": standpipe_diameter_in,
        "standpipe_top_above_floor_in": standpipe_top_above_floor_in,
        "standpipe_length_above_trap_weir_in": standpipe_length_above_trap_weir_in,
        "hose_insertion_depth_in": hose_insertion_depth_in,
        "violations": violations,
    }


def check_gas_pressure_test(
    test_pressure_psi: float,
    duration_min: float,
    pressure_drop_psi: float,
    test_medium: str = "air",
) -> Dict[str, Any]:
    violations: List[str] = []
    medium = (test_medium or "air").strip().lower()
    if medium not in {"air", "nitrogen", "co2"}:
        violations.append(
            f"PROHIBITED_GAS_TEST_MEDIUM: '{medium}' is prohibited (CPC 1213.1.6 allows air, nitrogen, or CO2 only; NEVER oxygen or fuel gas)."
        )
    if test_pressure_psi + 1e-6 < 10.0:
        violations.append(
            f"INSUFFICIENT_TEST_PRESSURE: {test_pressure_psi:.2f} psi < 10.0 psi minimum test pressure (CPC 1213.3)."
        )
    if duration_min + 1e-6 < 15.0:
        violations.append(
            f"INSUFFICIENT_HOLD_DURATION: {duration_min:.1f} min < 15.0 min minimum hold duration (CPC 1213.3)."
        )
    if abs(pressure_drop_psi) > 1e-6:
        violations.append(
            f"PRESSURE_DROP_DETECTED: {pressure_drop_psi:.3f} psi drop > 0.000 psi perceptible drop allowed."
        )
    return {
        "passes": len(violations) == 0,
        "test_pressure_psi": test_pressure_psi,
        "duration_min": duration_min,
        "pressure_drop_psi": pressure_drop_psi,
        "test_medium": medium,
        "violations": violations,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="2025 CPC / SFPC plumbing & fuel-gas rough-in checker.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    ap.add_argument("--mode", required=True, choices=["slope", "valve", "toilet", "standpipe", "gas-test"])
    ap.add_argument("--pipe-size", type=float, default=2.0)
    ap.add_argument("--run-in", type=float, default=48.0)
    ap.add_argument("--drop-in", type=float, default=1.0)
    ap.add_argument("--trap-arm", action="store_true")
    ap.add_argument("--vent-type", default="atmospheric")
    ap.add_argument("--backer-in", type=float, default=0.42)
    ap.add_argument("--membrane-in", type=float, default=0.03)
    ap.add_argument("--thinset-in", type=float, default=0.125)
    ap.add_argument("--tile-in", type=float, default=0.3125)
    ap.add_argument("--valve-guard-in", type=float, default=2.75)
    ap.add_argument("--actual-setback", type=float, default=2.0)
    ap.add_argument("--bolt-center", type=float, default=10.25)
    ap.add_argument("--measured-from", default="finished_wall")
    ap.add_argument("--drywall-in", type=float, default=0.50)
    ap.add_argument("--wainscot-in", type=float, default=0.0)
    ap.add_argument("--required-roughin", type=float, default=10.0)
    ap.add_argument("--flange-height-in", type=float, default=0.125)
    ap.add_argument("--supply-offset-in", type=float, default=8.0)
    ap.add_argument("--diameter-in", type=float, default=2.0)
    ap.add_argument("--top-aff-in", type=float, default=40.0)
    ap.add_argument("--above-weir-in", type=float, default=28.0)
    ap.add_argument("--insertion-in", type=float, default=6.0)
    ap.add_argument("--pressure-psi", type=float, default=10.0)
    ap.add_argument("--duration-min", type=float, default=15.0)
    ap.add_argument("--drop-psi", type=float, default=0.0)
    ap.add_argument("--medium", default="air")
    args = ap.parse_args(argv)

    if args.mode == "slope":
        res = check_drain_slope_and_trap_arm(args.pipe_size, args.run_in, args.drop_in, args.trap_arm, args.vent_type)
    elif args.mode == "valve":
        res = check_mixing_valve_depth(
            backer_in=args.backer_in,
            membrane_in=args.membrane_in,
            thinset_in=args.thinset_in,
            tile_in=args.tile_in,
            valve_body_to_guard_in=args.valve_guard_in,
            actual_stringer_setback_in=args.actual_setback,
        )
    elif args.mode == "toilet":
        res = check_skirted_toilet_roughin(
            measured_bolt_center_in=args.bolt_center,
            measured_from=args.measured_from,
            drywall_in=args.drywall_in,
            wainscot_or_baseboard_in=args.wainscot_in,
            required_roughin_in=args.required_roughin,
            flange_height_vs_finished_floor_in=args.flange_height_in,
            supply_offset_from_cl_in=args.supply_offset_in,
        )
    elif args.mode == "standpipe":
        res = check_washtower_standpipe(args.diameter_in, args.top_aff_in, args.above_weir_in, args.insertion_in)
    else:
        res = check_gas_pressure_test(args.pressure_psi, args.duration_min, args.drop_psi, args.medium)

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
