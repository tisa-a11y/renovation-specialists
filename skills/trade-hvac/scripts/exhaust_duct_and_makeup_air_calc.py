#!/usr/bin/env python3
"""CMC 504.3 Dryer Equivalent Length, IRC M1503.6 / CMC >400 CFM Hood Makeup-Air & Backdraft Calculator."""
from __future__ import annotations
import argparse, json
from typing import Dict, Any, List

def check_dryer_exhaust(straight_ft: float, elbows_90: int = 0, elbows_45: int = 0, max_allowed_ft: float = 35.0) -> Dict[str, Any]:
    if straight_ft < 0 or elbows_90 < 0 or elbows_45 < 0 or max_allowed_ft <= 0:
        raise ValueError("Negative duct inputs not allowed")
    equiv_ft = round(straight_ft + elbows_90 * 5.0 + elbows_45 * 2.5, 2)
    return {
        "status": "PASS" if equiv_ft <= max_allowed_ft else "FAIL_DRYER_EQUIV_LENGTH",
        "straight_ft": straight_ft,
        "elbows_90": elbows_90,
        "elbows_45": elbows_45,
        "equivalent_length_ft": equiv_ft,
        "max_allowed_equivalent_ft": max_allowed_ft,
        "remaining_margin_ft": round(max_allowed_ft - equiv_ft, 2),
        "code_notes": "Smooth 4-in rigid metal duct only; tape seams with UL 181B-FX foil tape; zero screws protruding >1/8 in or into lint airstream.",
    }

def check_hood_makeup_air(hood_max_cfm: float, natural_draft_appliance_present: bool = False, duct_dia_in: float = 6.0) -> Dict[str, Any]:
    if hood_max_cfm <= 0 or duct_dia_in <= 0:
        raise ValueError("CFM and duct diameter must be > 0")
    mua_required = hood_max_cfm > 400.0
    mua_cfm = round(max(0.0, hood_max_cfm - 400.0), 1) if mua_required else 0.0
    area_sqft = (3.14159265 * (duct_dia_in / 2.0) ** 2) / 144.0
    velocity_fpm = round(hood_max_cfm / area_sqft, 0)
    warnings: List[str] = []
    status = "PASS"
    if mua_required:
        status = "ACTION_MUA_REQUIRED"
        warnings.append(f"Hood max rating {hood_max_cfm:.0f} CFM > 400 CFM triggers interlocked motorized makeup-air damper (~{hood_max_cfm:.0f} CFM capacity / {mua_cfm:.0f} CFM excess).")
    if natural_draft_appliance_present and hood_max_cfm > 300.0:
        status = "HOLD_BACKDRAFT_HAZARD"
        warnings.append("Atmospherically vented fuel appliance present: verify depressurization <= -5 Pa / CO backdraft spillage test before sign-off.")
    if velocity_fpm > 2200:
        warnings.append(f"Duct velocity {velocity_fpm:.0f} FPM in {duct_dia_in:.0f}-in duct is noisy/restrictive; consider 8-in or 10-in rigid round.")
    return {
        "status": status,
        "hood_max_nameplate_cfm": hood_max_cfm,
        "makeup_air_interlock_required": mua_required,
        "excess_over_400_cfm": mua_cfm,
        "duct_velocity_fpm": velocity_fpm,
        "warnings": warnings,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Dryer equivalent length and range hood makeup-air calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="mode", required=True)
    p_dr = sub.add_parser("dryer")
    p_dr.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_dr.add_argument("--straight-ft", type=float, required=True)
    p_dr.add_argument("--elbows-90", type=int, default=0)
    p_dr.add_argument("--elbows-45", type=int, default=0)
    p_hd = sub.add_parser("hood")
    p_hd.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_hd.add_argument("--cfm", type=float, required=True)
    p_hd.add_argument("--natural-draft", action="store_true")
    p_hd.add_argument("--duct-in", type=float, default=6.0)
    args = ap.parse_args(argv)
    if args.mode == "dryer":
        res = check_dryer_exhaust(args.straight_ft, args.elbows_90, args.elbows_45)
        ok = res["status"] == "PASS"
    else:
        res = check_hood_makeup_air(args.cfm, args.natural_draft, args.duct_in)
        ok = res["status"] != "HOLD_BACKDRAFT_HAZARD"
    print(json.dumps(res, indent=2))
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
