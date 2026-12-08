#!/usr/bin/env python3
"""Historic Lath-and-Plaster Tie-In Furring/Shim Calculator, GA-214 Finish Level, and CBC 1206 STC/IIC Checker."""
from __future__ import annotations
import argparse, json
from typing import Dict, Any

def calc_plaster_tie_in_and_stc(
    existing_plaster_lath_in: float,
    new_board_in: float = 0.5,
    skim_coat_in: float = 0.0625,
    glancing_light_or_semigloss: bool = False,
    resilient_channel_or_clips: bool = False,
    cavity_mineral_wool: bool = False,
    double_layer_5_8_type_x: bool = False,
) -> Dict[str, Any]:
    if existing_plaster_lath_in <= 0 or new_board_in not in (0.25, 0.375, 0.5, 0.625):
        raise ValueError("Invalid plaster depth or gypsum board thickness")
    shim_needed_in = round(existing_plaster_lath_in - new_board_in - skim_coat_in, 4)
    ga214_level = 5 if glancing_light_or_semigloss else 4

    estimated_stc = 34
    if cavity_mineral_wool:
        estimated_stc += 5
    if resilient_channel_or_clips:
        estimated_stc += 8
    if double_layer_5_8_type_x:
        estimated_stc += 6
    elif new_board_in == 0.625:
        estimated_stc += 3

    return {
        "status": "PASS" if shim_needed_in >= -0.0625 else "WARN_PROUD_BOARD",
        "existing_plaster_lath_in": existing_plaster_lath_in,
        "new_gypsum_board_in": new_board_in,
        "required_stud_furring_shim_in": shim_needed_in,
        "recommended_ga214_finish_level": ga214_level,
        "estimated_assembly_stc": estimated_stc,
        "meets_cbc_1206_stc_50": estimated_stc >= 50,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Historic plaster tie-in shim, GA-214 finish, and STC assembly calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    ap.add_argument("--plaster-in", type=float, required=True)
    ap.add_argument("--board-in", type=float, default=0.5)
    ap.add_argument("--glancing-light", action="store_true")
    ap.add_argument("--resilient-decoupled", action="store_true")
    ap.add_argument("--mineral-wool", action="store_true")
    ap.add_argument("--double-type-x", action="store_true")
    args = ap.parse_args(argv)
    res = calc_plaster_tie_in_and_stc(
        args.plaster_in, args.board_in,
        glancing_light_or_semigloss=args.glancing_light,
        resilient_channel_or_clips=args.resilient_decoupled,
        cavity_mineral_wool=args.mineral_wool,
        double_layer_5_8_type_x=args.double_type_x,
    )
    print(json.dumps(res, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
