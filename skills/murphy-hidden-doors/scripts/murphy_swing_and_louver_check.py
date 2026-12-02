#!/usr/bin/env python3
"""Project-agnostic concealed bookcase (Murphy) door swing-chord, appliance pass-through & CMC 504.4.1 makeup-air calculator."""
from __future__ import annotations

import argparse
import json
import math
from typing import Any, Dict, List, Optional, Sequence


def check_swing_and_hinge_clearance(
    jamb_clear_width_in: float,
    case_width_in: float,
    case_depth_in: float,
    hinge_gap_in: float = 0.25,
    pivot_inset_x_in: float = 0.0,
    pivot_inset_y_in: float = 0.0,
    lock_bevel_deg: float = 0.0,
    casing_projection_in: float = 0.0,
    hallway_clear_width_in: float = 42.0,
) -> Dict[str, Any]:
    r_diag_raw_in = math.hypot(case_width_in, case_depth_in)
    pivot_x = hinge_gap_in + pivot_inset_x_in

    dx_front = max(0.0, case_width_in - pivot_inset_x_in)
    dy_front = pivot_inset_y_in
    r_front = math.hypot(dx_front, dy_front)

    rear_depth = max(0.0, case_depth_in - pivot_inset_y_in)
    bevel_reduction_x = rear_depth * math.tan(math.radians(max(0.0, lock_bevel_deg)))
    dx_back = max(0.0, dx_front - bevel_reduction_x)
    r_back = math.hypot(dx_back, rear_depth)

    max_radius = max(r_front, r_back)
    max_x_reach_in = pivot_x + max_radius
    effective_jamb_limit = jamb_clear_width_in - casing_projection_in
    swing_clearance_in = effective_jamb_limit - max_x_reach_in
    clears_jamb = swing_clearance_in >= 0.0625 - 1e-6

    outswing_projection_in = dx_front + pivot_inset_y_in
    clears_hallway = outswing_projection_in <= hallway_clear_width_in - 6.0

    return {
        "r_diag_raw_in": round(r_diag_raw_in, 4),
        "max_swing_radius_from_pivot_in": round(max_radius, 4),
        "max_x_reach_in": round(max_x_reach_in, 4),
        "swing_clearance_in": round(swing_clearance_in, 4),
        "clears_jamb": clears_jamb,
        "outswing_projection_in": round(outswing_projection_in, 4),
        "clears_hallway": clears_hallway,
    }


def check_appliance_passthrough(
    jamb_clear_width_in: float,
    appliance_width_in: float,
    case_depth_in: float,
    hinge_gap_in: float = 0.25,
    pivot_inset_x_in: float = 1.25,
    pivot_inset_y_in: float = 0.75,
    appliance_open_door_depth_in: float = 55.0,
    rear_clearance_in: float = 4.0,
    closet_depth_in: float = 80.0,
) -> Dict[str, Any]:
    pass_before_hanging = jamb_clear_width_in >= appliance_width_in + 0.25 - 1e-6
    intrusion_at_90_in = hinge_gap_in + pivot_inset_x_in + max(0.0, case_depth_in - pivot_inset_y_in)
    clear_width_at_90_deg_in = jamb_clear_width_in - intrusion_at_90_in
    pass_after_hanging = clear_width_at_90_deg_in >= appliance_width_in + 0.25 - 1e-6
    required_depth_in = appliance_open_door_depth_in + rear_clearance_in + case_depth_in
    closet_depth_ok = closet_depth_in >= required_depth_in - 1e-6

    return {
        "pass_before_hanging": pass_before_hanging,
        "pass_after_hanging": pass_after_hanging,
        "move_in_before_hanging_mandatory": pass_before_hanging and not pass_after_hanging,
        "clear_width_at_90_deg_in": round(clear_width_at_90_deg_in, 4),
        "required_closet_depth_in": round(required_depth_in, 4),
        "closet_depth_ok": closet_depth_ok,
    }


def check_makeup_air_louvers(
    openings: Sequence[Dict[str, Any]],
    required_net_sq_in: float = 100.0,
) -> Dict[str, Any]:
    gross_area = 0.0
    net_area = 0.0
    has_high = False
    has_low = False

    for op in openings:
        g = float(op["width_in"]) * float(op["height_in"])
        ratio = float(op.get("free_area_ratio", 0.70))
        n = g * ratio
        gross_area += g
        net_area += n
        bottom_aff = float(op.get("bottom_aff_in", 0.0))
        top_aff = float(op.get("top_aff_in", bottom_aff + float(op["height_in"])))
        if bottom_aff >= 72.0 - 1e-6 and n >= 24.0 - 1e-6:
            has_high = True
        if top_aff <= 12.0 + 1e-6 and n >= 24.0 - 1e-6:
            has_low = True

    passes_cmc = net_area >= required_net_sq_in - 1e-6
    deficit = max(0.0, required_net_sq_in - net_area)
    passes_split = has_high and has_low

    return {
        "gross_area_sq_in": round(gross_area, 2),
        "net_free_area_sq_in": round(net_area, 2),
        "passes_cmc_100_sq_in": passes_cmc,
        "cmc_deficit_sq_in": round(deficit, 2),
        "passes_lg_high_low_split": passes_split,
        "overall_pass": passes_cmc and passes_split,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Concealed bookcase door swing, pass-through & louver net-free-area checker.")
    ap.add_argument("--jamb-width", type=float, required=True)
    ap.add_argument("--case-width", type=float, required=True)
    ap.add_argument("--case-depth", type=float, required=True)
    ap.add_argument("--hinge-gap", type=float, default=0.25)
    ap.add_argument("--pivot-inset-x", type=float, default=0.0)
    ap.add_argument("--pivot-inset-y", type=float, default=0.0)
    ap.add_argument("--lock-bevel-deg", type=float, default=0.0)
    ap.add_argument("--appliance-width", type=float, default=27.0)
    ap.add_argument("--gross-cutout-sq-in", type=float, default=150.0)
    ap.add_argument("--louver-ratio", type=float, default=0.72)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    swing = check_swing_and_hinge_clearance(
        jamb_clear_width_in=args.jamb_width,
        case_width_in=args.case_width,
        case_depth_in=args.case_depth,
        hinge_gap_in=args.hinge_gap,
        pivot_inset_x_in=args.pivot_inset_x,
        pivot_inset_y_in=args.pivot_inset_y,
        lock_bevel_deg=args.lock_bevel_deg,
    )
    passthrough = check_appliance_passthrough(
        jamb_clear_width_in=args.jamb_width,
        appliance_width_in=args.appliance_width,
        case_depth_in=args.case_depth,
        hinge_gap_in=args.hinge_gap,
        pivot_inset_x_in=args.pivot_inset_x,
        pivot_inset_y_in=args.pivot_inset_y,
    )
    half_gross = args.gross_cutout_sq_in / 2.0
    makeup = check_makeup_air_louvers([
        {"id": "upper", "width_in": half_gross / 5.0, "height_in": 5.0, "free_area_ratio": args.louver_ratio, "bottom_aff_in": 73.0, "top_aff_in": 78.0},
        {"id": "lower", "width_in": half_gross / 5.0, "height_in": 5.0, "free_area_ratio": args.louver_ratio, "bottom_aff_in": 3.0, "top_aff_in": 8.0},
    ])
    print(json.dumps({"swing": swing, "passthrough": passthrough, "makeup_air": makeup}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
