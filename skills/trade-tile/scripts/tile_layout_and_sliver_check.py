#!/usr/bin/env python3
"""
Zero-dependency tile course pitch, obstacle L-cut, and anti-sliver calculator (`tile_layout_and_sliver_check.py`).
Models real-world measured tile caliber + grout joint creep (from a 10-tile dry pull) and evaluates starter-course
offsets against total span and fixed wall obstacles (recessed niche sills/heads, window sills, valve plates).
"""
from __future__ import annotations

import argparse
import json
from typing import Any


def evaluate_vertical_layout(
    span_in: float,
    tile_h_in: float,
    joint_in: float,
    starter_h_in: float | None = None,
    obstacles_from_datum_in: list[float] | None = None,
    min_edge_cut_in: float | None = None,
    min_obstacle_leg_in: float = 1.0,
) -> dict[str, Any]:
    if span_in <= 0 or tile_h_in <= 0 or joint_in < 0:
        raise ValueError("span_in and tile_h_in must be > 0 and joint_in >= 0")

    pitch = tile_h_in + joint_in
    min_edge = min_edge_cut_in if min_edge_cut_in is not None else round(tile_h_in * 0.5, 4)
    obs_list = obstacles_from_datum_in or []

    # Default to balanced starter + top cut (eliminates top/bottom slivers automatically)
    if starter_h_in is None:
        rem = span_in % pitch
        # Balanced split between bottom starter and top course (accounting for bottom expansion gap)
        raw_pair = rem if rem >= tile_h_in else rem + pitch
        starter = round(min(tile_h_in, max(min_edge, raw_pair / 2.0)), 4)
    else:
        starter = round(starter_h_in, 4)

    # Compute course joint lines from datum (0 = tub rim or floor + expansion gap)
    joints: list[float] = []
    pos = starter
    while pos < span_in - 1e-6:
        joints.append(round(pos, 4))
        pos += pitch + 0.0  # starter already ends at first tile top; add joint + tile_h
        # Wait: exact joint centers: Course 1 top = starter; Course 2 bottom = starter + joint_in; Course 2 top = starter + pitch
    # Recompute exact joint-center elevations cleanly:
    joint_centers: list[float] = []
    y = starter + joint_in / 2.0
    while y < span_in - joint_in / 2.0:
        joint_centers.append(round(y, 4))
        y += pitch

    if not joint_centers:
        top_cut = round(span_in, 4)
    else:
        last_course_bottom = joint_centers[-1] + joint_in / 2.0
        top_cut = round(max(0.0, span_in - last_course_bottom), 4)

    sliver_warnings: list[str] = []
    if starter < min_edge - 1e-4:
        sliver_warnings.append(f"Bottom starter cut ({starter:.3f}\") is smaller than minimum {min_edge:.3f}\"")
    if top_cut < min_edge - 1e-4:
        sliver_warnings.append(f"Top cap cut ({top_cut:.3f}\") is smaller than minimum {min_edge:.3f}\"")

    obstacle_checks: list[dict[str, Any]] = []
    for obs in obs_list:
        nearest = min((abs(obs - jc), jc) for jc in joint_centers) if joint_centers else (obs, 0.0)
        dist, jc = nearest
        # Landing right on a joint (<= joint_in) is ideal (zero L-cut!); landing (joint_in < dist < min_obstacle_leg_in) creates a fragile L-cut sliver!
        lands_on_joint = dist <= max(joint_in * 1.5, 0.125)
        fragile_l_cut = (not lands_on_joint) and (dist < min_obstacle_leg_in)
        status = "IDEAL_JOINT_ALIGN" if lands_on_joint else ("FRAGILE_L_SLIVER" if fragile_l_cut else "SAFE_L_CUT")
        if fragile_l_cut:
            sliver_warnings.append(
                f"Obstacle at {obs:.2f}\" lands {dist:.2f}\" from joint {jc:.2f}\" (< {min_obstacle_leg_in:.2f}\" fragile L-cut leg)"
            )
        obstacle_checks.append({
            "obstacle_in": obs,
            "nearest_joint_in": jc,
            "distance_to_joint_in": round(dist, 3),
            "status": status,
        })

    return {
        "span_in": span_in,
        "measured_tile_h_in": tile_h_in,
        "joint_in": joint_in,
        "course_pitch_in": round(pitch, 4),
        "starter_cut_in": round(starter, 3),
        "top_cut_in": round(top_cut, 3),
        "total_courses": len(joint_centers) + 1,
        "min_edge_cut_in": min_edge,
        "obstacle_checks": obstacle_checks,
        "passes_all_sliver_gates": len(sliver_warnings) == 0,
        "warnings": sliver_warnings,
    }


def find_best_starter_offset(
    span_in: float,
    tile_h_in: float,
    joint_in: float,
    obstacles_from_datum_in: list[float] | None = None,
    min_edge_cut_in: float | None = None,
    min_obstacle_leg_in: float = 1.0,
) -> dict[str, Any]:
    min_edge = min_edge_cut_in if min_edge_cut_in is not None else round(tile_h_in * 0.5, 4)
    best: dict[str, Any] | None = None
    step = 0.0625  # 1/16" increments
    cand = min_edge
    while cand <= tile_h_in + 1e-6:
        res = evaluate_vertical_layout(
            span_in=span_in,
            tile_h_in=tile_h_in,
            joint_in=joint_in,
            starter_h_in=cand,
            obstacles_from_datum_in=obstacles_from_datum_in,
            min_edge_cut_in=min_edge,
            min_obstacle_leg_in=min_obstacle_leg_in,
        )
        score = (
            (0 if res["passes_all_sliver_gates"] else 100 * len(res["warnings"]))
            + abs(res["starter_cut_in"] - res["top_cut_in"])
        )
        if best is None or score < best["_score"]:
            res["_score"] = round(score, 4)
            best = res
        cand += step
    assert best is not None
    best.pop("_score", None)
    return best


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify real-site tile course pitch, edge slivers & niche/sill L-cuts.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    ap.add_argument("--span", type=float, required=True, help="Total vertical or horizontal tile span in inches")
    ap.add_argument("--tile-h", type=float, required=True, help="Actual measured tile height/width in inches (from 10-tile pull)")
    ap.add_argument("--joint", type=float, default=0.0625, help="Actual spacer joint width in inches (default 0.0625 = 1/16\")")
    ap.add_argument("--starter", type=float, default=None, help="Explicit starter cut in inches (omit to auto-optimize)")
    ap.add_argument("--obstacles", type=str, default="", help="Comma-separated obstacle heights from datum in inches")
    args = ap.parse_args()
    obs = [float(x.strip()) for x in args.obstacles.split(",") if x.strip()]
    if args.starter is not None:
        out = evaluate_vertical_layout(args.span, args.tile_h, args.joint, starter_h_in=args.starter, obstacles_from_datum_in=obs)
    else:
        out = find_best_starter_offset(args.span, args.tile_h, args.joint, obstacles_from_datum_in=obs)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
