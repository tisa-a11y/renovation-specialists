#!/usr/bin/env python3
"""CPC 408.5 Shower Receptor Preslope Screed, Curb Threshold, ANSI A118.10 Mil, and 24h Flood Test Calculator."""
from __future__ import annotations
import argparse, json, math
from typing import Dict, Any, List

def calc_shower_pan(
    width_in: float,
    length_in: float,
    drain_x_in: float,
    drain_y_in: float,
    curb_top_above_drain_in: float,
    target_dry_mils: float = 25.0,
    solids_pct: float = 60.0,
) -> Dict[str, Any]:
    if width_in <= 0 or length_in <= 0 or solids_pct <= 0 or solids_pct > 100:
        raise ValueError("Invalid shower pan dimensions or solids percentage")
    corners = [(0.0, 0.0), (width_in, 0.0), (0.0, length_in), (width_in, length_in)]
    max_dist_in = max(math.hypot(cx - drain_x_in, cy - drain_y_in) for cx, cy in corners)
    min_dist_in = min(dx for dx in [drain_x_in, width_in - drain_x_in, drain_y_in, length_in - drain_y_in] if dx > 0)

    rise_at_quarter_in_per_ft = round((max_dist_in / 12.0) * 0.25, 3)
    effective_short_slope = round(rise_at_quarter_in_per_ft / (min_dist_in / 12.0), 3) if min_dist_in > 0 else 99.0
    flood_gallons_2in = round((width_in * length_in * 2.0) / 231.0, 2)
    required_wet_mils = round(target_dry_mils / (solids_pct / 100.0), 1)

    violations: List[str] = []
    if curb_top_above_drain_in < 2.0:
        violations.append(f"Curb top {curb_top_above_drain_in:.2f} in above drain < CPC 408.5 minimum 2.0 in")
    if effective_short_slope > 0.50:
        violations.append(
            f"Level perimeter screed yields {effective_short_slope:.2f} in/ft on shortest wall (> 0.50 in/ft CPC max); center drain or use linear drain."
        )

    return {
        "status": "PASS" if not violations else "FAIL_SHOWER_PAN",
        "farthest_corner_distance_in": round(max_dist_in, 2),
        "perimeter_rise_above_drain_at_quarter_slope_in": rise_at_quarter_in_per_ft,
        "shortest_wall_slope_in_per_ft": effective_short_slope,
        "curb_top_above_drain_in": curb_top_above_drain_in,
        "flood_test_2in_depth_gallons": flood_gallons_2in,
        "flood_test_hold_hours": 24,
        "required_total_wet_film_mils": required_wet_mils,
        "violations": violations,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Shower pan preslope, curb height, flood volume, and wet-mil calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    ap.add_argument("--width-in", type=float, required=True)
    ap.add_argument("--length-in", type=float, required=True)
    ap.add_argument("--drain-x", type=float, required=True)
    ap.add_argument("--drain-y", type=float, required=True)
    ap.add_argument("--curb-above-drain", type=float, default=2.5)
    args = ap.parse_args(argv)
    res = calc_shower_pan(args.width_in, args.length_in, args.drain_x, args.drain_y, args.curb_above_drain)
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
