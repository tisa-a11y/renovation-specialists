#!/usr/bin/env python3
"""Project-agnostic CBC 2308.5.10 / R502.8.1 sawn joist & stud notch/bore and CMC 304.4 attic walkway calculator."""
from __future__ import annotations

import argparse
import json
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

JOIST_SIZES: Dict[str, Dict[str, Tuple[float, float]]] = {
    "edwardian_rough": {
        "2x4": (1.75, 3.75),
        "2x6": (2.0, 5.75),
        "2x8": (2.0, 7.75),
        "2x10": (2.0, 9.75),
        "2x12": (2.0, 11.75),
    },
    "modern_s4s": {
        "2x4": (1.5, 3.5),
        "2x6": (1.5, 5.5),
        "2x8": (1.5, 7.25),
        "2x10": (1.5, 9.25),
        "2x12": (1.5, 11.25),
    },
}


def evaluate_sawn_joist(
    nominal_size: str = "2x8",
    lumber_era: str = "modern_s4s",
    span_in: float = 144.0,
    notch_depth_in: float = 0.0,
    notch_length_in: float = 0.0,
    notch_pos_from_support_in: float = 0.0,
    is_end_bearing_notch: bool = False,
    hole_diameter_in: float = 0.0,
    hole_edge_clear_top_in: float = 99.0,
    hole_edge_clear_bottom_in: float = 99.0,
    clear_to_nearest_notch_or_hole_in: float = 99.0,
) -> Dict[str, Any]:
    violations: List[str] = []
    era_table = JOIST_SIZES.get(lumber_era, JOIST_SIZES["modern_s4s"])
    w_in, d_in = era_table.get(nominal_size, (1.5, 7.25))

    if notch_depth_in > 0.0:
        one_third = span_in / 3.0
        two_thirds = 2.0 * span_in / 3.0
        if not is_end_bearing_notch and (one_third - 1e-6 <= notch_pos_from_support_in <= two_thirds + 1e-6):
            violations.append(
                f"CBC 2308.5.10 / R502.8.1: Notching in the middle third of joist span ({one_third:.1f}..{two_thirds:.1f} in) is prohibited."
            )
        if is_end_bearing_notch:
            max_end = d_in / 4.0
            if notch_depth_in > max_end + 1e-6:
                violations.append(
                    f"CBC R502.8.1: End-bearing notch {notch_depth_in:.3f} in exceeds D/4 ({max_end:.3f} in)."
                )
        else:
            max_outer_d = d_in / 6.0
            max_outer_len = d_in / 3.0
            if notch_depth_in > max_outer_d + 1e-6:
                violations.append(
                    f"CBC R502.8.1: Outer-third notch depth {notch_depth_in:.3f} in exceeds D/6 ({max_outer_d:.3f} in for {d_in:.2f}-in actual depth)."
                )
            if notch_length_in > max_outer_len + 1e-6:
                violations.append(
                    f"CBC R502.8.1: Notch length {notch_length_in:.3f} in exceeds D/3 ({max_outer_len:.3f} in)."
                )

    if hole_diameter_in > 0.0:
        max_hole = d_in / 3.0
        if hole_diameter_in > max_hole + 1e-6:
            violations.append(
                f"CBC R502.8.1: Bored hole diameter {hole_diameter_in:.3f} in exceeds D/3 ({max_hole:.3f} in)."
            )
        if hole_edge_clear_top_in + 1e-6 < 2.0 or hole_edge_clear_bottom_in + 1e-6 < 2.0:
            violations.append(
                f"CBC R502.8.1: Joist bore requires >= 2.0 in clear to top and bottom edges (got top={hole_edge_clear_top_in:.2f}, bottom={hole_edge_clear_bottom_in:.2f})."
            )
        if clear_to_nearest_notch_or_hole_in + 1e-6 < 2.0:
            violations.append(
                f"CBC R502.8.1: Joist bore requires >= 2.0 in separation from nearest hole or notch (got {clear_to_nearest_notch_or_hole_in:.2f} in)."
            )

    return {
        "approved": len(violations) == 0,
        "nominal_size": nominal_size,
        "lumber_era": lumber_era,
        "actual_width_in": w_in,
        "actual_depth_in": d_in,
        "violations": violations,
    }


def evaluate_wall_stud(
    nominal_size: str = "2x4",
    lumber_era: str = "modern_s4s",
    is_bearing: bool = True,
    is_doubled: bool = False,
    successive_bored_studs: int = 1,
    notch_depth_in: float = 0.0,
    hole_diameter_in: float = 0.0,
    hole_edge_clear_in: float = 1.25,
) -> Dict[str, Any]:
    violations: List[str] = []
    era_table = JOIST_SIZES.get(lumber_era, JOIST_SIZES["modern_s4s"])
    w_in, d_in = era_table.get(nominal_size, (1.5, 3.5))

    max_notch_ratio = 0.25 if is_bearing else 0.40
    if is_bearing:
        max_bore_ratio = 0.60 if (is_doubled and successive_bored_studs <= 2) else 0.40
    else:
        max_bore_ratio = 0.60

    if notch_depth_in > d_in * max_notch_ratio + 1e-6:
        violations.append(
            f"CBC 2308.5.9: Stud notch {notch_depth_in:.3f} in exceeds {max_notch_ratio*100:.0f}% ({d_in*max_notch_ratio:.3f} in)."
        )
    if hole_diameter_in > 0.0:
        if hole_diameter_in > d_in * max_bore_ratio + 1e-6:
            violations.append(
                f"CBC 2308.5.10: Stud bore {hole_diameter_in:.3f} in exceeds {max_bore_ratio*100:.0f}% ({d_in*max_bore_ratio:.3f} in)."
            )
        if hole_edge_clear_in + 1e-6 < 0.625:
            violations.append(
                f"CBC 2308.5.10: Stud bore edge clearance {hole_edge_clear_in:.3f} in < 0.625 in (5/8 in) structural minimum."
            )

    requires_plate = hole_diameter_in > 0.0 and hole_edge_clear_in + 1e-6 < 1.25
    return {
        "approved": len(violations) == 0,
        "actual_width_in": w_in,
        "actual_depth_in": d_in,
        "requires_steel_nail_plate_1_16_in": requires_plate,
        "violations": violations,
    }


def evaluate_attic_walkway_and_hatch(
    hx_in: float,
    hy_in: float,
    fx_in: float,
    fy_in: float,
    cavity_headroom_in: float = 66.0,
    walkway_width_in: float = 24.0,
    sheathing_thickness_in: float = 0.71875,
    platform_width_in: float = 30.0,
    platform_depth_in: float = 30.0,
    hatch_clear_w_in: float = 24.0,
    hatch_clear_l_in: float = 36.0,
    furnace_dims_in: Sequence[float] = (33.25, 14.19, 29.0),
) -> Dict[str, Any]:
    violations: List[str] = []
    walkway_length_in = abs(fx_in - hx_in) + abs(fy_in - hy_in)
    walkway_length_ft = walkway_length_in / 12.0

    # CMC 304.4: 20 ft max passageway length in standard <6 ft headroom attics (up to 50 ft only where >=6 ft continuous headroom)
    max_walkway_ft = 50.0 if cavity_headroom_in >= 72.0 - 1e-6 else 20.0
    if walkway_length_ft > max_walkway_ft + 1e-6:
        violations.append(
            f"CMC 304.4: Attic walkway length {walkway_length_ft:.2f} ft exceeds {max_walkway_ft:.1f} ft limit for {cavity_headroom_in:.1f}-in headroom."
        )
    if cavity_headroom_in + 1e-6 < 30.0:
        violations.append(f"CMC 304.4: Attic passageway headroom {cavity_headroom_in:.1f} in < 30.0 in minimum.")
    if walkway_width_in + 1e-6 < 24.0:
        violations.append(f"CMC 304.4: Attic walkway width {walkway_width_in:.1f} in < 24.0 in continuous solid flooring minimum.")
    if sheathing_thickness_in + 1e-6 < 0.703125:
        violations.append(
            f"Walkway decking thickness {sheathing_thickness_in:.4f} in < 23/32-in (3/4-in nominal) structural OSB/plywood standard."
        )
    if platform_width_in + 1e-6 < 30.0 or platform_depth_in + 1e-6 < 30.0:
        violations.append(
            f"CMC 304.4: Service platform {platform_width_in:.1f}x{platform_depth_in:.1f} in < 30x30 in minimum."
        )

    sorted_furnace = sorted(float(x) for x in furnace_dims_in)
    hatch_short, hatch_long = sorted((float(hatch_clear_w_in), float(hatch_clear_l_in)))
    furnace_short_clear = hatch_short - sorted_furnace[0]
    furnace_long_clear = hatch_long - sorted_furnace[1]
    furnace_end_first_fits = (furnace_short_clear >= 1.0 - 1e-6) and (furnace_long_clear >= 1.0 - 1e-6)
    if not furnace_end_first_fits:
        violations.append(
            f"CMC 304.4: Hatch clear opening {hatch_short:.1f}x{hatch_long:.1f} in will not pass largest appliance cross-section {sorted_furnace[0]:.2f}x{sorted_furnace[1]:.2f} in."
        )

    # 1 true >=24" strip per 4x8 sheet (saw kerf makes 48"/2 < 24.0") + 16" OC joist-center landing (~7.0 ft usable module per sheet)
    walkway_osb_sheets = max(1, int(math.ceil(walkway_length_ft / 7.0)))
    platform_and_lid_osb_sheets = 1
    total_4x8_osb_sheets = walkway_osb_sheets + platform_and_lid_osb_sheets

    return {
        "approved": len(violations) == 0,
        "walkway_length_in": round(walkway_length_in, 2),
        "walkway_length_ft": round(walkway_length_ft, 2),
        "walkway_osb_sheets": walkway_osb_sheets,
        "platform_and_lid_osb_sheets": platform_and_lid_osb_sheets,
        "total_4x8_osb_sheets": total_4x8_osb_sheets,
        "furnace_end_first_fits": furnace_end_first_fits,
        "furnace_total_clearance_short_in": round(furnace_short_clear, 2),
        "furnace_total_clearance_long_in": round(furnace_long_clear, 2),
        "violations": violations,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="CBC 2308.5.10 framing notch/bore & CMC 304.4 attic walkway calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_j = sub.add_parser("joist")
    p_j.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_j.add_argument("--size", default="2x8")
    p_j.add_argument("--era", default="modern_s4s", choices=["modern_s4s", "edwardian_rough"])
    p_j.add_argument("--span-in", type=float, default=144.0)
    p_j.add_argument("--notch-depth", type=float, default=0.0)
    p_j.add_argument("--notch-pos", type=float, default=0.0)
    p_j.add_argument("--hole-diam", type=float, default=0.0)
    p_j.add_argument("--edge-clear", type=float, default=2.5)

    p_w = sub.add_parser("walkway")
    p_w.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_w.add_argument("--hx", type=float, required=True)
    p_w.add_argument("--hy", type=float, required=True)
    p_w.add_argument("--fx", type=float, required=True)
    p_w.add_argument("--fy", type=float, required=True)
    p_w.add_argument("--headroom-in", type=float, default=66.0)

    args = ap.parse_args(argv)
    if args.cmd == "joist":
        res = evaluate_sawn_joist(
            nominal_size=args.size,
            lumber_era=args.era,
            span_in=args.span_in,
            notch_depth_in=args.notch_depth,
            notch_pos_from_support_in=args.notch_pos,
            hole_diameter_in=args.hole_diam,
            hole_edge_clear_top_in=args.edge_clear,
            hole_edge_clear_bottom_in=args.edge_clear,
        )
    else:
        res = evaluate_attic_walkway_and_hatch(args.hx, args.hy, args.fx, args.fy, cavity_headroom_in=args.headroom_in)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
