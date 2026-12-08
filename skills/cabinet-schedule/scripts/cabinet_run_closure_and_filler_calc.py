#!/usr/bin/env python3
"""Deterministic wall-to-wall cabinetry dimensional closure, scribe/filler, and corner clearance calculator."""
from __future__ import annotations
import argparse, json, sys
from typing import Dict, List, Any

def compute_closure(
    wall_width_in: float,
    box_widths_in: List[float],
    appliance_openings_in: List[float],
    left_against_wall: bool = True,
    right_against_wall: bool = True,
    corner_90_left: bool = False,
    corner_90_right: bool = False,
) -> Dict[str, Any]:
    if wall_width_in <= 0:
        raise ValueError("wall_width_in must be > 0")
    if any(w <= 0 for w in box_widths_in) or any(a <= 0 for a in appliance_openings_in):
        raise ValueError("All cabinet box and appliance opening widths must be > 0")

    boxes_total = round(sum(box_widths_in), 4)
    appliances_total = round(sum(appliance_openings_in), 4)
    fixed_total = round(boxes_total + appliances_total, 4)
    remaining_in = round(wall_width_in - fixed_total, 4)

    min_left = 1.75 if corner_90_left else (0.75 if left_against_wall else 0.0)
    min_right = 1.75 if corner_90_right else (0.75 if right_against_wall else 0.0)
    min_required_filler = round(min_left + min_right, 4)

    warnings: List[str] = []
    status = "PASS"
    if remaining_in < 0:
        status = "FAIL_OVERFLOW"
        warnings.append(f"Run exceeds wall width by {abs(remaining_in):.3f} in; downsize a box by 3 in.")
    elif remaining_in < min_required_filler:
        status = "FAIL_TIGHT_SCRIBE"
        warnings.append(
            f"Remaining {remaining_in:.3f} in is less than minimum {min_required_filler:.3f} in needed for out-of-plumb plaster scribe and hardware clearance."
        )
    elif remaining_in > 6.0 and (left_against_wall or right_against_wall):
        status = "WARN_WIDE_FILLER"
        warnings.append(
            f"Remaining filler total {remaining_in:.3f} in exceeds 6.0 in; consider upsizing a cabinet box by 3 in or adding a pull-out spice/tray filler."
        )

    filler_ends = int(bool(left_against_wall or corner_90_left)) + int(bool(right_against_wall or corner_90_right))
    if filler_ends == 2 and remaining_in >= min_required_filler:
        extra = remaining_in - min_required_filler
        rec_left = round(min_left + extra / 2.0, 3)
        rec_right = round(min_right + extra / 2.0, 3)
    elif filler_ends == 1 and remaining_in >= min_required_filler:
        rec_left = round(remaining_in, 3) if (left_against_wall or corner_90_left) else 0.0
        rec_right = round(remaining_in, 3) if (right_against_wall or corner_90_right) else 0.0
    else:
        rec_left = 0.0
        rec_right = round(max(remaining_in, 0.0), 3)

    return {
        "status": status,
        "wall_width_in": wall_width_in,
        "boxes_total_in": boxes_total,
        "appliances_total_in": appliances_total,
        "fixed_elements_total_in": fixed_total,
        "remaining_filler_total_in": remaining_in,
        "min_required_filler_in": min_required_filler,
        "recommended_left_filler_in": rec_left,
        "recommended_right_filler_in": rec_right,
        "closure_verified_sum_in": round(fixed_total + remaining_in, 4),
        "warnings": warnings,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Cabinet wall-to-wall dimensional closure calculator.")
    ap.add_argument("--wall-in", type=float, required=True)
    ap.add_argument("--boxes", type=str, default="", help="Comma-separated cabinet widths in inches")
    ap.add_argument("--appliances", type=str, default="", help="Comma-separated appliance opening widths in inches")
    ap.add_argument("--open-left", action="store_true")
    ap.add_argument("--open-right", action="store_true")
    ap.add_argument("--corner-left", action="store_true")
    ap.add_argument("--corner-right", action="store_true")
    ap.add_argument("--json", action="store_true", default=True)
    args = ap.parse_args(argv)
    boxes = [float(x) for x in args.boxes.split(",") if x.strip()]
    apps = [float(x) for x in args.appliances.split(",") if x.strip()]
    res = compute_closure(
        wall_width_in=args.wall_in,
        box_widths_in=boxes,
        appliance_openings_in=apps,
        left_against_wall=not args.open_left,
        right_against_wall=not args.open_right,
        corner_90_left=args.corner_left,
        corner_90_right=args.corner_right,
    )
    print(json.dumps(res, indent=2))
    return 0 if res["status"].startswith(("PASS", "WARN")) else 1

if __name__ == "__main__":
    raise SystemExit(main())
