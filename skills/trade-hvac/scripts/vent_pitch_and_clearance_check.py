#!/usr/bin/env python3
"""Project-agnostic 2025 CMC / SFMC / Title 24 sidewall flue, dryer exhaust, kitchen hood, and bath fan static-pressure checker."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional, Sequence


def evaluate_sidewall_vent(
    mode: str,
    horizontal_run_ft: float = 0.0,
    pitch_in_per_ft: float = 0.25,
    property_line_ft: float = 10.0,
    is_public_way: bool = False,
    forced_air_inlet_within_10ft_vertical_ft: float = 10.0,
    operable_opening_clearance_ft: float = 10.0,
    adjacent_building_opening_horizontal_ft: float = 15.0,
    has_condensate_disposal_and_pan: bool = True,
    cavity_height_in: float = 66.0,
    outlet_start_height_in: float = 28.0,
    vent_diameter_in: float = 4.0,
    roof_deck_clearance_in: float = 1.5,
) -> Dict[str, Any]:
    violations: List[str] = []
    m = (mode or "").strip().lower()
    total_rise_in = horizontal_run_ft * pitch_in_per_ft
    top_envelope_in = outlet_start_height_in + total_rise_in + vent_diameter_in + roof_deck_clearance_in
    fits_cavity_height = top_envelope_in <= cavity_height_in + 1e-6

    if m == "heat_pump":
        return {
            "approved": True,
            "mode": m,
            "requires_combustion_flue": False,
            "rebate_pre_purchase_guard_required": True,
            "total_rise_in": 0.0,
            "fits_cavity_height": True,
            "violations": [],
        }

    if m == "category1_gravity_sidewall":
        violations.append(
            "CMC 802.6 / NFPA 54: Category I natural-draft gravity horizontal sidewall venting without vertical B-vent stack is prohibited."
        )
    elif m == "mechanical_draft_power_venter":
        if pitch_in_per_ft + 1e-6 < 0.25:
            violations.append(f"Vent slope {pitch_in_per_ft:.3f} in/ft < 0.25 in/ft required pitch (CMC 802.10.7).")
        if not is_public_way and property_line_ft + 1e-6 < 4.0:
            violations.append(
                f"SFMC 802.8: Termination {property_line_ft:.2f} ft < 4.0 ft minimum from interior property line."
            )
        if forced_air_inlet_within_10ft_vertical_ft + 1e-6 < 3.0:
            violations.append(
                f"CMC 802.8: Termination {forced_air_inlet_within_10ft_vertical_ft:.2f} ft < 3.0 ft above forced-air inlet within 10 ft."
            )
        if operable_opening_clearance_ft + 1e-6 < 4.0:
            violations.append(
                f"CMC 802.8: Power-vent termination {operable_opening_clearance_ft:.2f} ft < 4.0 ft from operable building opening."
            )
        if not fits_cavity_height:
            violations.append(
                f"Envelope height {top_envelope_in:.2f} in exceeds {cavity_height_in:.1f}-in flat-roof cavity height (1.5-in deck clearance required)."
            )
    elif m == "direct_vent_cat_iv":
        if pitch_in_per_ft + 1e-6 < 0.25:
            violations.append(f"Cat IV condensate slope {pitch_in_per_ft:.3f} in/ft < 0.25 in/ft back to furnace trap.")
        if not is_public_way and property_line_ft + 1e-6 < 4.0:
            violations.append(
                f"SFMC 802.8: Direct-vent termination {property_line_ft:.2f} ft < 4.0 ft minimum from interior property line."
            )
        if adjacent_building_opening_horizontal_ft + 1e-6 < 10.0:
            violations.append(
                f"SFMC / Lightwell plume rule: {adjacent_building_opening_horizontal_ft:.1f} ft < 10.0 ft horizontal clearance to adjacent building opening."
            )
        if operable_opening_clearance_ft + 1e-6 < 1.0:
            violations.append(
                f"CMC 802.8: Direct-vent clearance {operable_opening_clearance_ft:.2f} ft < 1.0 ft to operable window/door."
            )
        if not has_condensate_disposal_and_pan:
            violations.append(
                "CMC 310.0 / 802.9: Category IV condensing furnace in attic requires trapped condensate drain, neutralizer, and secondary pan with float cut-off."
            )
        if not fits_cavity_height:
            violations.append(
                f"Envelope height {top_envelope_in:.2f} in exceeds {cavity_height_in:.1f}-in cavity height."
            )
    else:
        violations.append(f"Unsupported sidewall vent mode: {mode}")

    return {
        "approved": len(violations) == 0,
        "mode": m,
        "requires_combustion_flue": True,
        "rebate_pre_purchase_guard_required": True,
        "total_rise_in": round(total_rise_in, 4),
        "fits_cavity_height": fits_cavity_height,
        "violations": violations,
    }


def evaluate_dryer_duct(
    straight_run_ft: float,
    elbows_90: int = 0,
    elbows_45: int = 0,
    diameter_in: float = 4.0,
    wall_thickness_in: float = 0.016,
    material: str = "rigid_metal",
    screws_in_airstream: bool = False,
    has_screen_at_cap: bool = False,
    has_backdraft_damper: bool = True,
    property_line_clearance_ft: float = 4.0,
    opening_clearance_ft: float = 4.0,
    in_closet: bool = False,
    closet_makeup_air_sq_in: float = 100.0,
) -> Dict[str, Any]:
    violations: List[str] = []
    extra_90 = max(0, int(elbows_90) - 2)
    elbow_deduction_ft = float(extra_90 * 2.0 + int(elbows_45) * 1.0)
    max_allowed_straight_ft = max(0.0, 14.0 - elbow_deduction_ft)
    equivalent_length_cmc_ft = straight_run_ft + elbow_deduction_ft

    if straight_run_ft > max_allowed_straight_ft + 1e-6:
        violations.append(
            f"CMC 504.4.2.1: Straight run {straight_run_ft:.1f} ft exceeds max allowed {max_allowed_straight_ft:.1f} ft (14 ft base incl. two 90s, -2 ft/extra 90, -1 ft/45)."
        )
    mat_norm = (material or "").strip().lower()
    if mat_norm != "rigid_metal" or wall_thickness_in + 1e-6 < 0.016:
        violations.append(
            f"CMC 504.4: Concealed dryer exhaust must be smooth rigid metal >= 0.016 in (28 ga); '{material}' (foil/vinyl/thin) is prohibited."
        )
    if abs(diameter_in - 4.0) > 0.1:
        violations.append(f"CMC 504.4.2: Residential dryer exhaust duct must be 4.0 in diameter (got {diameter_in:.2f} in).")
    if screws_in_airstream:
        violations.append("CMC 504.4: Sheet-metal screw tips protruding into airstream catch lint (UL 181B foil tape only).")
    if has_screen_at_cap:
        violations.append("CMC 504.4: Bird/insect screen at dryer exhaust hood is prohibited (lint fire hazard).")
    if not has_backdraft_damper:
        violations.append("CMC 504.4: Exterior dryer termination requires a smooth backdraft damper.")
    if property_line_clearance_ft + 1e-6 < 3.0 or opening_clearance_ft + 1e-6 < 3.0:
        violations.append("CMC 502.2.1: Dryer exhaust termination requires >= 3.0 ft clearance from property lines and openings.")
    if in_closet and closet_makeup_air_sq_in + 1e-6 < 100.0:
        violations.append(
            f"CMC 504.4.1: Enclosed dryer closet makeup air {closet_makeup_air_sq_in:.1f} sq in < 100 sq in net free area minimum."
        )

    return {
        "approved": len(violations) == 0,
        "elbow_deduction_ft": round(elbow_deduction_ft, 3),
        "max_allowed_straight_ft": round(max_allowed_straight_ft, 3),
        "equivalent_length_cmc_ft": round(equivalent_length_cmc_ft, 3),
        "violations": violations,
    }


def evaluate_kitchen_hood_duct(
    duct_diameter_in: float = 6.0,
    hood_outlet_diameter_in: float = 6.0,
    duct_length_ft: float = 15.0,
    elbows_count: int = 2,
    material: str = "rigid_metal",
    termination_diameter_in: float = 6.0,
    hood_cfm: int = 600,
    has_natural_draft_gas_appliance: bool = False,
) -> Dict[str, Any]:
    violations: List[str] = []
    mat_norm = (material or "").strip().lower()
    if duct_diameter_in + 1e-6 < hood_outlet_diameter_in or termination_diameter_in + 1e-6 < hood_outlet_diameter_in:
        violations.append("CMC 504.3 / OEM: Never neck down kitchen range hood duct or wall cap below hood collar diameter.")
    if mat_norm not in {"rigid_metal", "galvanized_steel", "stainless_steel"}:
        violations.append("CMC 504.3: Kitchen grease/range exhaust duct must be smooth rigid metal (zero flex duct).")

    prescriptive_pass = (
        mat_norm in {"rigid_metal", "galvanized_steel", "stainless_steel"}
        and duct_diameter_in >= 6.0 - 1e-6
        and termination_diameter_in >= 6.0 - 1e-6
        and duct_length_ft <= 25.0 + 1e-6
        and int(elbows_count) <= 3
    )

    return {
        "approved": len(violations) == 0,
        "prescriptive_table_160_2_h_pass": prescriptive_pass,
        "requires_measured_airflow_ecc": not prescriptive_pass,
        "california_has_400_cfm_irc_trigger": False,
        "cmc_701_3_spillage_test_required": bool(has_natural_draft_gas_appliance),
        "hood_cfm": hood_cfm,
        "violations": violations,
    }


def evaluate_bath_fan_duct(
    duct_diameter_in: float = 6.0,
    straight_run_ft: float = 15.0,
    elbows_90: int = 2,
    target_cfm: int = 110,
    joist_bay_clear_in: float = 14.0,
    cavity_depth_in: float = 66.0,
    housing_dims_in: Sequence[float] = (10.25, 10.25, 7.375),
) -> Dict[str, Any]:
    violations: List[str] = []
    h_w, h_l, h_d = float(housing_dims_in[0]), float(housing_dims_in[1]), float(housing_dims_in[2])
    if joist_bay_clear_in + 1e-6 < h_w:
        violations.append(f"Joist bay clear width {joist_bay_clear_in:.2f} in < {h_w:.2f} in fan housing width.")
    if cavity_depth_in + 1e-6 < h_d + 1.5:
        violations.append(f"Cavity depth {cavity_depth_in:.2f} in insufficient for {h_d:.3f} in fan housing + clearance.")

    eq_ft = straight_run_ft + int(elbows_90) * (15.0 if duct_diameter_in <= 4.0 else 10.0)
    # Darcy-Weisbach scaling: static pressure ~ Q^2 / D^5
    base_iwc_per_100ft_at_6in_110cfm = 0.14
    cfm_factor = (float(target_cfm) / 110.0) ** 2
    diam_factor = (6.0 / float(duct_diameter_in)) ** 5
    cap_iwc = 0.05 * cfm_factor * ((6.0 / float(duct_diameter_in)) ** 2)
    est_sp = (eq_ft / 100.0) * base_iwc_per_100ft_at_6in_110cfm * cfm_factor * diam_factor + cap_iwc

    if est_sp > 0.25 + 1e-6:
        violations.append(
            f"Title 24 Table 160.2-H / ASHRAE 62.2: Estimated static pressure {est_sp:.3f} in. w.c. > 0.25 in. w.c. rated point; upsize to 6-in rigid duct."
        )

    return {
        "approved": len(violations) == 0,
        "housing_dims_in": [h_w, h_l, h_d],
        "equivalent_length_ft": round(eq_ft, 2),
        "estimated_static_pressure_iwc": round(est_sp, 4),
        "violations": violations,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="2025 CMC / SFMC / Title 24 venting & duct calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_sw = sub.add_parser("sidewall")
    p_sw.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_sw.add_argument("--mode", required=True)
    p_sw.add_argument("--run-ft", type=float, default=14.5)
    p_sw.add_argument("--pitch", type=float, default=0.25)
    p_sw.add_argument("--property-line-ft", type=float, default=10.0)
    p_sw.add_argument("--public-way", action="store_true")
    p_sw.add_argument("--cavity-height-in", type=float, default=66.0)

    p_dr = sub.add_parser("dryer")
    p_dr.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_dr.add_argument("--straight-ft", type=float, required=True)
    p_dr.add_argument("--elbows-90", type=int, default=2)
    p_dr.add_argument("--elbows-45", type=int, default=0)
    p_dr.add_argument("--material", default="rigid_metal")

    p_hd = sub.add_parser("hood")
    p_hd.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_hd.add_argument("--diameter-in", type=float, default=6.0)
    p_hd.add_argument("--length-ft", type=float, default=18.0)
    p_hd.add_argument("--elbows", type=int, default=2)
    p_hd.add_argument("--cfm", type=int, default=600)

    p_bf = sub.add_parser("bath-fan")
    p_bf.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_bf.add_argument("--diameter-in", type=float, default=6.0)
    p_bf.add_argument("--straight-ft", type=float, default=18.0)
    p_bf.add_argument("--elbows-90", type=int, default=2)
    p_bf.add_argument("--cfm", type=int, default=110)

    args = ap.parse_args(argv)
    if args.cmd == "sidewall":
        res = evaluate_sidewall_vent(
            mode=args.mode,
            horizontal_run_ft=args.run_ft,
            pitch_in_per_ft=args.pitch,
            property_line_ft=args.property_line_ft,
            is_public_way=args.public_way,
            cavity_height_in=args.cavity_height_in,
        )
    elif args.cmd == "dryer":
        res = evaluate_dryer_duct(args.straight_ft, args.elbows_90, args.elbows_45, material=args.material)
    elif args.cmd == "hood":
        res = evaluate_kitchen_hood_duct(args.diameter_in, args.diameter_in, args.length_ft, args.elbows, hood_cfm=args.cfm)
    else:
        res = evaluate_bath_fan_duct(args.diameter_in, args.straight_ft, args.elbows_90, args.cfm)

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
