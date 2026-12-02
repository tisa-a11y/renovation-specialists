#!/usr/bin/env python3
"""Project-agnostic finish carpentry 1D kerf bin-packing stick optimizer and symmetric wainscot/picture-frame bay solver."""
from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional, Sequence


def check_per_stick_yield(
    piece_length_in: float,
    pieces_per_stick: int,
    stock_length_in: float = 96.0,
    kerf_in: float = 0.125,
    end_trim_in: float = 0.5,
) -> Dict[str, Any]:
    usable = stock_length_in - end_trim_in
    raw_sum = piece_length_in * pieces_per_stick
    kerfs = max(0, pieces_per_stick - 1) * kerf_in
    pieces_plus_kerfs = raw_sum + kerfs
    total_consumed = pieces_plus_kerfs + end_trim_in
    max_pcs = int((usable + kerf_in) // (piece_length_in + kerf_in)) if piece_length_in > 0 else 0
    fits = total_consumed <= stock_length_in + 1e-6
    reason = (
        f"PASS: {pieces_per_stick} x {piece_length_in} in = {total_consumed:.4f} in (incl. kerfs + end trim) <= {stock_length_in:.1f} in."
        if fits
        else f"FAIL: {pieces_per_stick} x {piece_length_in} in = {raw_sum:.4f} in raw ({total_consumed:.4f} in w/ kerfs+trim) > {stock_length_in:.1f} in stock (max {max_pcs}/stick)."
    )
    return {
        "fits": fits,
        "piece_length_in": piece_length_in,
        "pieces_per_stick": pieces_per_stick,
        "stock_length_in": stock_length_in,
        "raw_pieces_sum_in": round(raw_sum, 4),
        "pieces_plus_kerfs_in": round(pieces_plus_kerfs, 4),
        "total_consumed_in": round(total_consumed, 4),
        "max_pieces_per_stick": max_pcs,
        "reason": reason,
    }


def optimize_stick_cuts(
    pieces_in: Sequence[float],
    stock_length_in: float = 96.0,
    kerf_in: float = 0.125,
    end_trim_in: float = 0.5,
    assumed_stick_count: Optional[int] = None,
) -> Dict[str, Any]:
    usable = stock_length_in - end_trim_in
    impossible: List[str] = []
    valid_pieces: List[float] = []
    for p in sorted((float(x) for x in pieces_in), reverse=True):
        if p > usable + 1e-6:
            impossible.append(
                f"Piece {p:.4f} in exceeds usable stock {usable:.4f} in ({stock_length_in:.1f} in minus {end_trim_in:.3f} in squaring trim)."
            )
        else:
            valid_pieces.append(p)

    bins: List[List[float]] = []
    for p in valid_pieces:
        placed = False
        for b in bins:
            used = sum(b) + max(0, len(b) - 1) * kerf_in
            needed = p if not b else (kerf_in + p)
            if used + needed <= usable + 1e-6:
                b.append(p)
                placed = True
                break
        if not placed:
            bins.append([p])

    sticks_out: List[Dict[str, Any]] = []
    for idx, b in enumerate(bins, start=1):
        ppk = sum(b) + max(0, len(b) - 1) * kerf_in
        sticks_out.append({
            "stick_index": idx,
            "cuts_in": [round(x, 4) for x in b],
            "pieces_plus_kerfs_in": round(ppk, 4),
            "offcut_in": round(usable - ppk, 4),
        })

    sticks_needed = len(sticks_out)
    if assumed_stick_count is not None and sticks_needed > assumed_stick_count:
        impossible.append(
            f"Assumed {assumed_stick_count} sticks of {stock_length_in:.0f} in cannot yield {len(pieces_in)} pieces; requires {sticks_needed} sticks."
        )

    total_stock = sticks_needed * stock_length_in
    sum_net_pieces = sum(valid_pieces)
    waste_pct = ((total_stock - sum_net_pieces) / total_stock * 100.0) if total_stock > 0 else 0.0

    return {
        "sticks_needed": sticks_needed,
        "stock_length_in": stock_length_in,
        "sticks": sticks_out,
        "waste_pct": round(waste_pct, 4),
        "assumption_valid": len(impossible) == 0,
        "impossible_assumptions": impossible,
    }


def _round_16th(val: float) -> float:
    return round(val * 16.0) / 16.0


def solve_symmetric_bays(
    gross_wall_in: float,
    left_deduction_in: float = 0.0,
    right_deduction_in: float = 0.0,
    wall_start_x_in: float = 0.0,
    bay_count: int = 3,
    stile_or_reveal_w_in: float = 2.5,
    outer_margin_w_in: Optional[float] = None,
    frame_moulding_w_in: float = 0.0,
    mode: str = "wainscot",
    electrical_boxes: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    net_span_in = gross_wall_in - left_deduction_in - right_deduction_in
    outer_w = stile_or_reveal_w_in if outer_margin_w_in is None else outer_margin_w_in
    total_margins = 2.0 * outer_w + max(0, bay_count - 1) * stile_or_reveal_w_in
    bay_width_in = (net_span_in - total_margins) / float(bay_count)
    inner_clear_width_in = bay_width_in - 2.0 * frame_moulding_w_in

    stiles_or_margins: List[Dict[str, Any]] = []
    bays: List[Dict[str, Any]] = []
    cursor = wall_start_x_in + left_deduction_in

    for i in range(bay_count + 1):
        w = outer_w if (i == 0 or i == bay_count) else stile_or_reveal_w_in
        stiles_or_margins.append({
            "index": i,
            "x_start_in": round(cursor, 4),
            "x_end_in": round(cursor + w, 4),
            "width_in": round(w, 4),
        })
        cursor += w
        if i < bay_count:
            bays.append({
                "index": i,
                "x_start_in": round(cursor, 4),
                "x_end_in": round(cursor + bay_width_in, 4),
                "center_x_in": round(cursor + bay_width_in / 2.0, 4),
                "width_in": round(bay_width_in, 4),
                "width_16th_in": _round_16th(bay_width_in),
            })
            cursor += bay_width_in

    rounded_sum = sum(_round_16th(s["width_in"]) for s in stiles_or_margins) + sum(b["width_16th_in"] for b in bays)
    # Adjust center bay by 1/16" if cumulative 1/16" rounding drifts > 1/16"
    drift = rounded_sum - net_span_in
    if abs(drift) > 0.0625 and bays:
        mid = len(bays) // 2
        step = -0.0625 if drift > 0 else 0.0625
        bays[mid]["width_16th_in"] = round(bays[mid]["width_16th_in"] + step, 4)
        rounded_sum = sum(_round_16th(s["width_in"]) for s in stiles_or_margins) + sum(b["width_16th_in"] for b in bays)
        drift = rounded_sum - net_span_in

    clashes: List[Dict[str, Any]] = []
    for dev in electrical_boxes or []:
        cx = float(dev["center_x_in"])
        hw = float(dev.get("cover_half_w_in", 1.5))
        d_left, d_right = cx - hw, cx + hw
        for s in stiles_or_margins:
            # Overlap with wood stile/margin (or picture-frame moulding band around bay edge)
            band_left = s["x_start_in"] - frame_moulding_w_in
            band_right = s["x_end_in"] + frame_moulding_w_in
            if d_left < band_right - 1e-6 and d_right > band_left + 1e-6:
                clashes.append({
                    "device_id": dev.get("id", "UNKNOWN"),
                    "device_span_in": [round(d_left, 4), round(d_right, 4)],
                    "stile_index": s["index"],
                    "stile_span_in": [s["x_start_in"], s["x_end_in"]],
                })

    return {
        "mode": mode,
        "gross_wall_in": gross_wall_in,
        "net_span_in": round(net_span_in, 4),
        "bay_width_in": round(bay_width_in, 4),
        "inner_clear_width_in": round(inner_clear_width_in, 4),
        "stiles_or_margins": stiles_or_margins,
        "bays": bays,
        "rounded_sum_drift_in": round(drift, 4),
        "closure_within_16th": abs(drift) <= 0.0625 + 1e-6,
        "has_clash": len(clashes) > 0,
        "clashes": clashes,
    }


def _parse_pieces_spec(spec: str) -> List[float]:
    out: List[float] = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if "x" in tok.lower():
            val_s, cnt_s = tok.lower().split("x", 1)
            out.extend([float(val_s)] * int(cnt_s))
        else:
            out.append(float(tok))
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Finish carpentry stick optimizer & symmetric bay solver.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_s = sub.add_parser("sticks")
    p_s.add_argument("--pieces", required=True, help="e.g. '29.25x12,45.5x2'")
    p_s.add_argument("--stock", type=float, default=96.0)
    p_s.add_argument("--kerf", type=float, default=0.125)
    p_s.add_argument("--end-trim", type=float, default=0.5)
    p_s.add_argument("--assumed-sticks", type=int, default=None)
    p_s.add_argument("--json", action="store_true", default=argparse.SUPPRESS)

    p_b = sub.add_parser("bays")
    p_b.add_argument("--gross-wall", type=float, required=True)
    p_b.add_argument("--left-deduct", type=float, default=0.0)
    p_b.add_argument("--right-deduct", type=float, default=0.0)
    p_b.add_argument("--bays", type=int, default=3)
    p_b.add_argument("--stile-w", type=float, default=2.5)
    p_b.add_argument("--mode", default="wainscot", choices=["wainscot", "picture_frame"])
    p_b.add_argument("--json", action="store_true", default=argparse.SUPPRESS)

    args = ap.parse_args(argv)
    if args.cmd == "sticks":
        res = optimize_stick_cuts(
            pieces_in=_parse_pieces_spec(args.pieces),
            stock_length_in=args.stock,
            kerf_in=args.kerf,
            end_trim_in=args.end_trim,
            assumed_stick_count=args.assumed_sticks,
        )
    else:
        res = solve_symmetric_bays(
            gross_wall_in=args.gross_wall,
            left_deduction_in=args.left_deduct,
            right_deduction_in=args.right_deduct,
            bay_count=args.bays,
            stile_or_reveal_w_in=args.stile_w,
            mode=args.mode,
        )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
