#!/usr/bin/env python3
"""Project-agnostic 2025 CEC (NEC 2023) & 2025 SFEC box-fill (314.16), Wago 221 splice planner, and panel clearance checker."""
from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional, Sequence

CEC_TABLE_314_16_B_1_CU_IN: Dict[int, float] = {
    18: 1.50,
    16: 1.75,
    14: 2.00,
    12: 2.25,
    10: 2.50,
    8: 3.00,
    6: 5.00,
}

STANDARD_BOX_VOLUMES_CU_IN: Dict[str, float] = {
    "1g_plastic_deep_22": 22.0,
    "2g_plastic_deep_34": 34.0,
    "3g_plastic_extradeep_54": 54.0,
    "4x4x1.5_metal_square": 21.0,
    "4x4x2.125_metal_square": 30.3,
    "4_11_16x2.125_metal_square": 42.0,
}


def calculate_cec_314_16_box_fill(
    conductors_by_awg: Dict[int, int],
    device_yokes: int = 0,
    largest_yoke_awg: Optional[int] = None,
    egc_count: int = 0,
    largest_egc_awg: int = 12,
    internal_cable_clamps: int = 0,
    box_volume_cu_in: float = 42.0,
) -> Dict[str, Any]:
    """Compute exact 2025 CEC / NEC 2023 314.16(B) box fill including the 2023 >4 EGC +0.25x rule."""
    violations: List[str] = []
    conductor_vol = 0.0
    max_conductor_awg_vol = 0.0
    smallest_awg_num = 18

    for awg_raw, cnt in conductors_by_awg.items():
        awg = int(awg_raw)
        c = int(cnt)
        if c <= 0:
            continue
        if awg not in CEC_TABLE_314_16_B_1_CU_IN:
            raise ValueError(f"Unsupported AWG {awg} in CEC Table 314.16(B)(1).")
        unit_v = CEC_TABLE_314_16_B_1_CU_IN[awg]
        conductor_vol += c * unit_v
        if unit_v > max_conductor_awg_vol:
            max_conductor_awg_vol = unit_v
            smallest_awg_num = awg

    clamp_vol = max_conductor_awg_vol if internal_cable_clamps > 0 else 0.0
    yoke_unit = CEC_TABLE_314_16_B_1_CU_IN[int(largest_yoke_awg)] if largest_yoke_awg else max_conductor_awg_vol
    yoke_vol = 2.0 * int(device_yokes) * yoke_unit

    # 2023 NEC / 2025 CEC 314.16(B)(5): 1.0x up to 4 EGCs, +0.25x per EGC beyond 4
    if egc_count <= 0:
        egc_vol = 0.0
    else:
        egc_unit = CEC_TABLE_314_16_B_1_CU_IN[int(largest_egc_awg)]
        extra_egcs = max(0, int(egc_count) - 4)
        egc_vol = egc_unit * (1.0 + 0.25 * extra_egcs)

    total_cu_in = conductor_vol + clamp_vol + yoke_vol + egc_vol
    spare_cu_in = box_volume_cu_in - total_cu_in
    if total_cu_in > box_volume_cu_in + 1e-6:
        violations.append(
            f"CEC_314_16_BOX_OVERFILL: Required {total_cu_in:.2f} cu in exceeds box capacity {box_volume_cu_in:.2f} cu in."
        )

    return {
        "passes": len(violations) == 0,
        "total_required_cu_in": round(total_cu_in, 2),
        "box_volume_cu_in": round(box_volume_cu_in, 2),
        "spare_cu_in": round(spare_cu_in, 2),
        "breakdown_cu_in": {
            "conductors": round(conductor_vol, 2),
            "internal_clamps": round(clamp_vol, 2),
            "device_yokes": round(yoke_vol, 2),
            "egc_2023_rule": round(egc_vol, 2),
        },
        "largest_conductor_awg": smallest_awg_num if conductor_vol > 0 else None,
        "violations": violations,
    }


def plan_wago_221_splices(
    groups: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Select UL 486C Wago 221-412/413/415 counts (including >5-conductor jumper chaining) and enforce 20A gauge rules."""
    counts = {"221-412": 0, "221-413": 0, "221-415": 0}
    jumpers: List[Dict[str, Any]] = []
    violations: List[str] = []

    for grp in groups:
        role = str(grp.get("role", "ground")).strip().lower()
        n = int(grp.get("wire_count", 0))
        breaker_amps = int(grp.get("breaker_amps", 15))
        awgs = [int(a) for a in grp.get("awgs", [12 if breaker_amps == 20 else 14])]

        if any(a < 12 or a > 24 for a in awgs):
            violations.append(
                f"WAGO_221_4XX_AWG_OUT_OF_RANGE: group '{grp.get('id', role)}' uses {awgs}; 221-4xx rated 24-12 AWG (use 221-6xx for #10 AWG)."
            )
        if role in {"hot", "neutral", "switched_hot", "traveler"} and breaker_amps >= 20:
            # Allow #16/#18 factory fixture leads/dimmer leads only as tap leads, NEVER #14 branch NM-B on a 20A breaker!
            if 14 in awgs:
                violations.append(
                    f"CEC_240_4_D_MIXED_14AWG_ON_20A: group '{grp.get('id', role)}' mixes #14 AWG current-carrying conductor onto a 20A circuit."
                )

        if n <= 1:
            continue
        if n == 2:
            counts["221-412"] += 1
        elif n == 3:
            counts["221-413"] += 1
        elif n in (4, 5):
            counts["221-415"] += 1
        elif 6 <= n <= 8:
            counts["221-415"] += 2
            jumper_awg = 12 if (12 in awgs or breaker_amps >= 20) else 14
            jumpers.append({
                "group": grp.get("id", role),
                "connectors": "2x Wago 221-415 bridged Port 5 -> Port 1",
                "jumper_spec": f"6-in #{jumper_awg} AWG solid copper",
                "net_ports": 8,
                "used_ports": n,
            })
        else:
            violations.append(
                f"EXCESSIVE_SPLICE_COUNT: {n} conductors in '{grp.get('id', role)}' exceeds 2-chained 221-415 practical box fold limit (8)."
            )

    return {
        "passes": len(violations) == 0,
        "wago_counts": counts,
        "chained_jumpers": jumpers,
        "strip_length_mm": 11.0,
        "strip_length_in": 0.4375,
        "violations": violations,
    }


def check_panel_clearances_and_backside_zone(
    working_width_in: float = 30.0,
    working_depth_in: float = 36.0,
    working_height_in: float = 78.0,
    door_swing_deg: float = 90.0,
    top_breaker_handle_aff_in: float = 72.5,
    jurisdiction: str = "sfec_2025",
    panel_back_zone: Optional[Dict[str, float]] = None,
    proposed_backside_penetrations: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Check 2025 SFEC 110.26(A) (deleted existing-dwelling height exception -> strict 78-in), CEC 240.24(A), and backside stud bay."""
    violations: List[str] = []
    min_h = 78.0 if "sf" in (jurisdiction or "").lower() else 78.0

    if working_width_in + 1e-6 < 30.0:
        violations.append(f"CEC_110_26_A_WIDTH: Working width {working_width_in:.1f} in < 30.0 in minimum.")
    if working_depth_in + 1e-6 < 36.0:
        violations.append(f"CEC_110_26_A_DEPTH: Clear depth {working_depth_in:.1f} in < 36.0 in minimum (150V to ground).")
    if working_height_in + 1e-6 < min_h:
        violations.append(
            f"SFEC_110_26_A_HEIGHT: Headroom {working_height_in:.1f} in < 78.0 in (6.5 ft; SFEC deletes CEC Exception 2 height reduction)."
        )
    if door_swing_deg + 1e-6 < 90.0:
        violations.append(f"CEC_110_26_A_2_DOOR_SWING: Panel door opens {door_swing_deg:.1f} deg < 90.0 deg minimum.")
    if top_breaker_handle_aff_in > 79.0 + 1e-6:
        violations.append(
            f"CEC_240_24_A_HANDLE_HEIGHT: Top breaker handle {top_breaker_handle_aff_in:.2f} in AFF > 79.0 in (6 ft 7 in) max."
        )

    backside_clashes: List[Dict[str, Any]] = []
    if panel_back_zone and proposed_backside_penetrations:
        x0, x1 = float(panel_back_zone["x_min_in"]), float(panel_back_zone["x_max_in"])
        y0, y1 = float(panel_back_zone["y_min_aff_in"]), float(panel_back_zone["y_max_aff_in"])
        for pen in proposed_backside_penetrations:
            px, py = float(pen["x_in"]), float(pen["y_aff_in"])
            if (x0 - 1e-6 <= px <= x1 + 1e-6) and (y0 - 1e-6 <= py <= y1 + 1e-6):
                backside_clashes.append(dict(pen))
                violations.append(
                    f"PANEL_BACKSIDE_RED_ZONE_CLASH: '{pen.get('id', 'item')}' at ({px:.2f} in, {py:.2f} in AFF) pierces panel steel back envelope [{x0}..{x1}] x [{y0}..{y1}]."
                )

    return {
        "passes": len(violations) == 0,
        "backside_clashes": backside_clashes,
        "violations": violations,
    }



def check_attic_cable_guard_strips(
    cable_height_in: float = 0.30,
    guard_height_in: float = 0.75,
    within_scuttle_ft: float = 4.0,
    across_joist_tops: bool = True,
    along_catwalk_or_jbox_zone: bool = False,
    both_sides_guarded: bool = True,
    fastened_to_roof_deck: bool = False,
) -> Dict[str, Any]:
    """Check 2025 CEC 334.23 -> CEC 320.23(A) accessible attic 1x2 wooden cable guard strips and CEC 300.4(E) roof-deck screw ban."""
    violations: List[str] = []
    requires_guard = bool(across_joist_tops and (within_scuttle_ft <= 6.0 + 1e-6 or along_catwalk_or_jbox_zone))

    if cable_height_in <= 0.75 + 1e-6:
        rec_orientation = "1x2_flat_0.75in"
    elif cable_height_in <= 1.50 + 1e-6:
        rec_orientation = "1x2_on_edge_or_stacked_1.50in"
    else:
        rec_orientation = "2x3_or_stacked_furring_matching_bundle_height"

    if fastened_to_roof_deck:
        violations.append(
            "CEC_300_4_E_ROOF_DECK_FASTENER_FORBIDDEN: Fasten wooden guard strips exclusively into ceiling joists/framing; zero screws into roof decking."
        )

    if requires_guard:
        if guard_height_in <= 1e-6:
            violations.append(
                f"CEC_334_23_ATTIC_GUARD_MISSING: Exposed NM-B across joists within {within_scuttle_ft:.1f} ft of scuttle/hatch (or service zone) requires 1x2 wooden guard strips."
            )
        elif guard_height_in + 1e-6 < cable_height_in:
            violations.append(
                f"CEC_320_23_A_GUARD_SHORTER_THAN_CABLE: Installed guard strip height {guard_height_in:.2f} in < cable/bundle height {cable_height_in:.2f} in (use {rec_orientation})."
            )
        if not both_sides_guarded:
            violations.append(
                "CEC_320_23_A_SINGLE_SIDED_GUARD: Install wooden guard strips along BOTH sides of exposed cables to shield against feet and tools."
            )

    return {
        "passes": len(violations) == 0,
        "requires_guard_strips": requires_guard,
        "cable_height_in": round(float(cable_height_in), 3),
        "guard_height_in": round(float(guard_height_in), 3),
        "within_scuttle_ft": round(float(within_scuttle_ft), 2),
        "recommended_lumber_orientation": rec_orientation,
        "shopping_item": "ordinary 1x2 wood furring lumber (3/4 in x 1-1/2 in actual) + #8 x 1-1/2 in to 2 in wood screws into ceiling joists",
        "protection_role": "physical_barrier_only_cable_jacket_provides_electrical_insulation",
        "violations": violations,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="2025 CEC / SFEC box-fill, Wago 221 & panel clearance calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_bf = sub.add_parser("box-fill")
    p_bf.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_bf.add_argument("--c12", type=int, default=0, help="Number of #12 AWG current-carrying conductors")
    p_bf.add_argument("--c14", type=int, default=0, help="Number of #14 AWG current-carrying conductors")
    p_bf.add_argument("--yokes", type=int, default=0)
    p_bf.add_argument("--egcs", type=int, default=0)
    p_bf.add_argument("--largest-egc-awg", type=int, default=12)
    p_bf.add_argument("--clamps", type=int, default=0)
    p_bf.add_argument("--box-vol", type=float, default=42.0)

    p_pn = sub.add_parser("panel")
    p_pn.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_pn.add_argument("--width-in", type=float, default=30.0)
    p_pn.add_argument("--depth-in", type=float, default=36.0)
    p_pn.add_argument("--height-in", type=float, default=78.0)
    p_pn.add_argument("--top-handle-in", type=float, default=72.5)

    p_ag = sub.add_parser("attic-guard")
    p_ag.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_ag.add_argument("--cable-height-in", type=float, default=0.30)
    p_ag.add_argument("--guard-height-in", type=float, default=0.75)
    p_ag.add_argument("--within-scuttle-ft", type=float, default=4.0)
    p_ag.add_argument("--across-joist-tops", action="store_true", default=True)
    p_ag.add_argument("--along-catwalk", action="store_true", default=False)
    p_ag.add_argument("--single-side-only", action="store_true", default=False)
    p_ag.add_argument("--roof-deck-screws", action="store_true", default=False)

    args = ap.parse_args(argv)
    if args.cmd == "box-fill":
        res = calculate_cec_314_16_box_fill(
            conductors_by_awg={12: args.c12, 14: args.c14},
            device_yokes=args.yokes,
            egc_count=args.egcs,
            largest_egc_awg=args.largest_egc_awg,
            internal_cable_clamps=args.clamps,
            box_volume_cu_in=args.box_vol,
        )
    elif args.cmd == "attic-guard":
        res = check_attic_cable_guard_strips(
            cable_height_in=args.cable_height_in,
            guard_height_in=args.guard_height_in,
            within_scuttle_ft=args.within_scuttle_ft,
            across_joist_tops=args.across_joist_tops,
            along_catwalk_or_jbox_zone=args.along_catwalk,
            both_sides_guarded=not args.single_side_only,
            fastened_to_roof_deck=args.roof_deck_screws,
        )
    else:
        res = check_panel_clearances_and_backside_zone(
            working_width_in=args.width_in,
            working_depth_in=args.depth_in,
            working_height_in=args.height_in,
            top_breaker_handle_aff_in=args.top_handle_in,
        )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
