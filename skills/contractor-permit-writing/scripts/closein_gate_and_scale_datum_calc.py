#!/usr/bin/env python3
"""7-Gate Pre-Drywall Rough-In Close-In Verifier & 1:1 Wall SVG Coordinate/Datum Converter."""
from __future__ import annotations
import argparse, json
from typing import Dict, Any, List

REQUIRED_GATES = (
    "framing_and_backing_verified",
    "nail_plates_at_1_25_in_verified",
    "plumbing_dwv_and_supply_pressure_verified",
    "gas_10psi_15min_gauge_verified",
    "electrical_box_fill_and_afci_gfci_verified",
    "exhaust_rigid_duct_and_fireblocking_verified",
    "scale_tape_photos_captured",
)

def evaluate_closein_gates(passed_gates: List[str], gas_in_wall: bool = True, plumbing_in_wall: bool = True) -> Dict[str, Any]:
    passed_set = {g.strip() for g in passed_gates if g.strip()}
    active_required = [
        g for g in REQUIRED_GATES
        if not (g == "gas_10psi_15min_gauge_verified" and not gas_in_wall)
        and not (g == "plumbing_dwv_and_supply_pressure_verified" and not plumbing_in_wall)
    ]
    missing = [g for g in active_required if g not in passed_set]
    return {
        "status": "RELEASE_FOR_BOARD" if not missing else "HOLD_DO_NOT_COVER",
        "active_gates_required": len(active_required),
        "gates_verified": len(active_required) - len(missing),
        "missing_blocking_gates": missing,
    }

def convert_wall_datum(wall_w_in: float, wall_h_in: float, x_in: float = None, y_aff_in: float = None, x_pct: float = None, y_top_pct: float = None) -> Dict[str, Any]:
    if wall_w_in <= 0 or wall_h_in <= 0:
        raise ValueError("Wall dimensions must be > 0")
    if x_in is not None and y_aff_in is not None:
        xp = round((x_in / wall_w_in) * 100.0, 3)
        yp = round(((wall_h_in - y_aff_in) / wall_h_in) * 100.0, 3)
        return {"status": "PASS", "wall_w_in": wall_w_in, "wall_h_in": wall_h_in, "x_in": round(x_in, 3), "y_aff_in": round(y_aff_in, 3), "x_pct": xp, "y_top_pct": yp}
    if x_pct is not None and y_top_pct is not None:
        xi = round((x_pct / 100.0) * wall_w_in, 3)
        yi = round(wall_h_in * (1.0 - y_top_pct / 100.0), 3)
        return {"status": "PASS", "wall_w_in": wall_w_in, "wall_h_in": wall_h_in, "x_in": xi, "y_aff_in": yi, "x_pct": round(x_pct, 3), "y_top_pct": round(y_top_pct, 3)}
    raise ValueError("Provide either (x_in, y_aff_in) or (x_pct, y_top_pct)")

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pre-closein rough-in gate & 1:1 SVG wall datum calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="mode", required=True)
    p_ci = sub.add_parser("closein")
    p_ci.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_ci.add_argument("--passed", type=str, default="", help="Comma-separated verified gate names")
    p_ci.add_argument("--no-gas", action="store_true")
    p_ci.add_argument("--no-plumbing", action="store_true")
    p_dt = sub.add_parser("datum")
    p_dt.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_dt.add_argument("--wall-w", type=float, required=True)
    p_dt.add_argument("--wall-h", type=float, required=True)
    p_dt.add_argument("--x-in", type=float, default=None)
    p_dt.add_argument("--y-aff", type=float, default=None)
    p_dt.add_argument("--x-pct", type=float, default=None)
    p_dt.add_argument("--y-pct", type=float, default=None)
    args = ap.parse_args(argv)
    if args.mode == "closein":
        passed = [x for x in args.passed.split(",") if x.strip()]
        res = evaluate_closein_gates(passed, gas_in_wall=not args.no_gas, plumbing_in_wall=not args.no_plumbing)
        ok = res["status"] == "RELEASE_FOR_BOARD"
    else:
        res = convert_wall_datum(args.wall_w, args.wall_h, args.x_in, args.y_aff, args.x_pct, args.y_pct)
        ok = True
    print(json.dumps(res, indent=2))
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
