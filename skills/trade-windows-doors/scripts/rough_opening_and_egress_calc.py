#!/usr/bin/env python3
"""Prehung door/window rough-opening shim calculator + CBC/CRC R310 egress & R308.4 safety-glazing check."""
from __future__ import annotations
import argparse, json
from typing import Dict, Any, List

def check_door_ro(slab_w_in: float, slab_h_in: float, jamb_thickness_in: float = 0.75, out_of_level_in: float = 0.0) -> Dict[str, Any]:
    if slab_w_in <= 0 or slab_h_in <= 0 or jamb_thickness_in <= 0:
        raise ValueError("Slab and jamb dimensions must be > 0")
    ro_w = round(slab_w_in + 2.0 * jamb_thickness_in + 0.5, 3)
    ro_h = round(slab_h_in + jamb_thickness_in + 1.75 + max(0.0, out_of_level_in), 3)
    return {
        "status": "PASS",
        "slab_width_in": slab_w_in,
        "slab_height_in": slab_h_in,
        "recommended_ro_width_in": ro_w,
        "recommended_ro_height_in": ro_h,
        "shim_gap_each_side_in": 0.25,
    }

def check_egress_and_glazing(
    clear_open_w_in: float,
    clear_open_h_in: float,
    sill_aff_in: float,
    grade_floor: bool = False,
    within_24in_door_arc: bool = False,
    wet_zone_under_60in: bool = False,
    pane_over_9sqft_under_18in_aff: bool = False,
) -> Dict[str, Any]:
    if clear_open_w_in <= 0 or clear_open_h_in <= 0 or sill_aff_in < 0:
        raise ValueError("Invalid opening dimensions")
    area_sqft = round((clear_open_w_in * clear_open_h_in) / 144.0, 3)
    min_area = 5.0 if grade_floor else 5.7
    violations: List[str] = []
    if area_sqft < min_area:
        violations.append(f"Net clear opening {area_sqft:.2f} sq ft < R310 minimum {min_area:.1f} sq ft")
    if clear_open_w_in < 20.0:
        violations.append(f"Net clear width {clear_open_w_in:.2f} in < R310 minimum 20.0 in")
    if clear_open_h_in < 24.0:
        violations.append(f"Net clear height {clear_open_h_in:.2f} in < R310 minimum 24.0 in")
    if sill_aff_in > 44.0:
        violations.append(f"Sill height {sill_aff_in:.2f} in AFF > R310 maximum 44.0 in AFF")

    tempered_reasons: List[str] = []
    if within_24in_door_arc:
        tempered_reasons.append("R308.4.2 glazing within 24-in arc of door")
    if wet_zone_under_60in:
        tempered_reasons.append("R308.4.5 glazing <60 in AFF facing tub/shower wet zone")
    if pane_over_9sqft_under_18in_aff:
        tempered_reasons.append("R308.4.3 large pane >9 sq ft with bottom edge <18 in AFF")

    return {
        "status": "PASS" if not violations else "FAIL_EGRESS",
        "net_clear_area_sqft": area_sqft,
        "min_required_area_sqft": min_area,
        "safety_tempered_required": len(tempered_reasons) > 0,
        "safety_tempered_triggers": tempered_reasons,
        "violations": violations,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Rough opening, R310 egress, and R308.4 safety glazing calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="mode", required=True)
    p_ro = sub.add_parser("door-ro")
    p_ro.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_ro.add_argument("--slab-w", type=float, required=True)
    p_ro.add_argument("--slab-h", type=float, required=True)
    p_ro.add_argument("--out-of-level", type=float, default=0.0)
    p_eg = sub.add_parser("egress")
    p_eg.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_eg.add_argument("--clear-w", type=float, required=True)
    p_eg.add_argument("--clear-h", type=float, required=True)
    p_eg.add_argument("--sill-aff", type=float, required=True)
    p_eg.add_argument("--grade-floor", action="store_true")
    p_eg.add_argument("--door-arc", action="store_true")
    p_eg.add_argument("--wet-zone", action="store_true")
    args = ap.parse_args(argv)
    if args.mode == "door-ro":
        res = check_door_ro(args.slab_w, args.slab_h, out_of_level_in=args.out_of_level)
    else:
        res = check_egress_and_glazing(
            args.clear_w, args.clear_h, args.sill_aff,
            grade_floor=args.grade_floor, within_24in_door_arc=args.door_arc, wet_zone_under_60in=args.wet_zone
        )
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
