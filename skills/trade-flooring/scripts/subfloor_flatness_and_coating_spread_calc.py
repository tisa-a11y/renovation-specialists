#!/usr/bin/env python3
"""NWFA / ASTM F710 Subfloor Flatness, Self-Leveler Bag Count, Moisture Delta, and Architectural Paint Spread Calculator."""
from __future__ import annotations
import argparse, json, math
from typing import Dict, Any, List

def check_flooring_prep(
    area_sqft: float,
    max_dip_in_10ft_in: float,
    avg_fill_depth_in: float,
    subfloor_mc_pct: float,
    wood_mc_pct: float,
    wide_plank_5in_plus: bool = False,
) -> Dict[str, Any]:
    if area_sqft <= 0 or max_dip_in_10ft_in < 0 or avg_fill_depth_in < 0:
        raise ValueError("Invalid area or depth")
    flat_ok = max_dip_in_10ft_in <= 0.1875
    mc_delta = round(abs(subfloor_mc_pct - wood_mc_pct), 2)
    max_delta = 2.0 if wide_plank_5in_plus else 4.0
    mc_ok = subfloor_mc_pct <= 12.0 and mc_delta <= max_delta
    bags_50lb = math.ceil((area_sqft * avg_fill_depth_in) / 0.50) if avg_fill_depth_in > 0 else 0

    warnings: List[str] = []
    if not flat_ok:
        warnings.append(f"Max dip {max_dip_in_10ft_in:.3f} in over 10 ft exceeds NWFA/ASTM 3/16 in (0.1875 in) flatness limit.")
    if not mc_ok:
        warnings.append(f"Moisture check failed: subfloor={subfloor_mc_pct}% (<=12% req), delta={mc_delta}% (<={max_delta}% req).")

    return {
        "status": "PASS" if (flat_ok and mc_ok) else "HOLD_SUBFLOOR_PREP",
        "flatness_within_3_16_in_10ft": flat_ok,
        "moisture_acclimated": mc_ok,
        "moisture_delta_pct": mc_delta,
        "estimated_50lb_leveler_bags": bags_50lb,
        "warnings": warnings,
    }

def calc_paint_gallons(net_area_sqft: float, coats: int = 2, spread_sqft_per_gal: float = 350.0, porosity_loss_pct: float = 10.0) -> Dict[str, Any]:
    if net_area_sqft <= 0 or coats < 1 or spread_sqft_per_gal <= 0:
        raise ValueError("Invalid paint inputs")
    raw_gal = (net_area_sqft * coats * (1.0 + porosity_loss_pct / 100.0)) / spread_sqft_per_gal
    return {
        "status": "PASS",
        "net_area_sqft": net_area_sqft,
        "coats": coats,
        "exact_gallons": round(raw_gal, 2),
        "purchase_whole_gallons": math.ceil(raw_gal),
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Subfloor flatness/moisture and paint spread calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="mode", required=True)
    p_fl = sub.add_parser("floor")
    p_fl.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_fl.add_argument("--sqft", type=float, required=True)
    p_fl.add_argument("--dip-10ft", type=float, required=True)
    p_fl.add_argument("--fill-in", type=float, default=0.0)
    p_fl.add_argument("--subfloor-mc", type=float, default=9.5)
    p_fl.add_argument("--wood-mc", type=float, default=8.5)
    p_fl.add_argument("--wide-plank", action="store_true")
    p_pt = sub.add_parser("paint")
    p_pt.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_pt.add_argument("--sqft", type=float, required=True)
    p_pt.add_argument("--coats", type=int, default=2)
    args = ap.parse_args(argv)
    if args.mode == "floor":
        res = check_flooring_prep(args.sqft, args.dip_10ft, args.fill_in, args.subfloor_mc, args.wood_mc, args.wide_plank)
    else:
        res = calc_paint_gallons(args.sqft, args.coats)
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
