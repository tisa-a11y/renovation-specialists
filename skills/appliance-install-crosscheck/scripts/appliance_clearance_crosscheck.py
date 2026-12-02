#!/usr/bin/env python3
"""Project-agnostic OEM appliance cutout, door-swing, hood-height, combustible-wall & subfloor-datum crosschecker.

Loads project-specific appliance catalogs dynamically from a removable project-context overlay
(<workspace>/work-control/project-context/*-appliances.json,
<bundle>/project-context/*-appliances.json, or --catalog-json) so zero project-specific
SKUs or room dimensions are hardcoded in the reusable calculator rules.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


GENERIC_BASELINE_SPECS: Dict[str, Dict[str, Any]] = {
    "STACKED-LAUNDRY-27": {
        "min_alcove_width_in": 27.0,
        "min_alcove_height_in": 74.5,
        "min_alcove_depth_in": 34.5,
        "min_door_swing_clear_in": 55.0,
    },
    "RANGE-30": {
        "min_alcove_width_in": 30.0,
        "min_alcove_height_in": 36.0,
        "min_alcove_depth_in": 24.0,
        "min_door_swing_clear_in": 30.0,
    },
    "FRIDGE-28": {
        "min_alcove_width_in": 28.0,
        "min_alcove_height_in": 67.0,
        "min_alcove_depth_in": 30.0,
        "min_door_swing_clear_in": 32.0,
    },
    "DISHWASHER-24": {
        "min_alcove_width_in": 24.0,
        "min_alcove_height_in": 34.0,
        "min_alcove_depth_in": 24.0,
        "min_door_swing_clear_in": 27.0,
    },
}

def _discover_project_appliance_catalog(explicit_path: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
    candidates: List[Path] = []
    if explicit_path:
        candidates.append(Path(explicit_path))
    # Discover removable context in either the source workspace or packaged layout.
    here = Path(__file__).resolve()
    for parent in here.parents:
        found = []
        for ctx_dir in (parent / "references", parent / "work-control" / "project-context", parent / "project-context"):
            if ctx_dir.is_dir():
                found.extend(sorted(ctx_dir.glob("*-appliances.json")))
        if found:
            candidates.extend(found)
            break
    merged: Dict[str, Dict[str, Any]] = dict(GENERIC_BASELINE_SPECS)
    for p in candidates:
        if p.is_file():
            try:
                raw = json.loads(p.read_text(encoding="utf-8"))
                apps = raw.get("appliances", raw)
                if isinstance(apps, dict):
                    for k, v in apps.items():
                        if isinstance(v, dict):
                            merged[str(k).upper()] = v
            except Exception:
                continue
    return merged


PROJECT_APPLIANCE_SPECS: Dict[str, Dict[str, Any]] = _discover_project_appliance_catalog()


def get_appliance_spec(model: str, catalog_path: Optional[str] = None) -> Dict[str, Any]:
    catalog = _discover_project_appliance_catalog(catalog_path) if catalog_path else PROJECT_APPLIANCE_SPECS
    key = (model or "").strip().upper()
    if key not in catalog:
        raise KeyError(
            f"Model '{model}' not found in active project overlay catalog. Provide --catalog-json or --spec-json."
        )
    return dict(catalog[key])


def crosscheck_alcove(
    model: str,
    width_in: float,
    height_in: float,
    depth_in: float,
    door_swing_clear_in: float = 36.0,
    rear_wall_noncombustible: bool = True,
    hood_bottom_aff_in: Optional[float] = None,
    subfloor_buildup_t_in: float = 0.0,
    spec_override: Optional[Dict[str, Any]] = None,
    catalog_path: Optional[str] = None,
) -> Dict[str, Any]:
    spec = dict(spec_override) if spec_override else get_appliance_spec(model, catalog_path=catalog_path)
    violations: List[str] = []

    min_w = float(spec.get("min_alcove_width_in", spec.get("chassis_width_in", 0.0)))
    min_h = float(spec.get("min_alcove_height_in", spec.get("chassis_height_min_in", spec.get("chassis_height_in", 0.0))))
    min_d = float(spec.get("min_alcove_depth_in", spec.get("chassis_depth_in", 0.0)))
    min_swing = float(spec.get("min_door_swing_clear_in", 0.0))

    if width_in + 1e-6 < min_w:
        violations.append(f"ALC_WIDTH_FAIL: Opening width {width_in:.3f} in < {min_w:.3f} in OEM minimum ({model}).")
    if height_in + 1e-6 < min_h:
        violations.append(f"ALC_HEIGHT_FAIL: Opening height {height_in:.3f} in < {min_h:.3f} in OEM minimum ({model}).")
    if depth_in + 1e-6 < min_d:
        violations.append(f"ALC_DEPTH_FAIL: Alcove depth {depth_in:.3f} in < {min_d:.3f} in OEM minimum ({model}).")
    if door_swing_clear_in + 1e-6 < min_swing:
        violations.append(
            f"DOOR_SWING_PINCH: Clear front/open-door swing {door_swing_clear_in:.2f} in < {min_swing:.2f} in OEM requirement ({model})."
        )
    if spec.get("requires_noncombustible_rear_wall") and not rear_wall_noncombustible:
        violations.append(
            f"COMBUSTIBLE_REAR_WALL_HAZARD: {model} requires noncombustible rear wall construction (e.g., island trim without tall riser)."
        )

    datum_conversions: Dict[str, float] = {
        "subfloor_buildup_t_in": round(subfloor_buildup_t_in, 4),
    }
    if hood_bottom_aff_in is not None:
        min_hood = spec.get("min_hood_bottom_aff_in")
        max_hood = spec.get("max_hood_bottom_aff_in")
        if min_hood is not None and hood_bottom_aff_in + 1e-6 < float(min_hood):
            violations.append(
                f"HOOD_TOO_LOW: Hood bottom {hood_bottom_aff_in:.2f} in AFF < {float(min_hood):.2f} in OEM minimum."
            )
        if max_hood is not None and hood_bottom_aff_in - 1e-6 > float(max_hood):
            violations.append(
                f"HOOD_TOO_HIGH: Hood bottom {hood_bottom_aff_in:.2f} in AFF > {float(max_hood):.2f} in OEM capture limit."
            )
        datum_conversions["hood_bottom_aff_in"] = round(hood_bottom_aff_in, 4)
        datum_conversions["hood_bottom_subfloor_in"] = round(hood_bottom_aff_in + subfloor_buildup_t_in, 4)

    return {
        "model": spec.get("model", model),
        "brand": spec.get("brand", "OEM"),
        "status": "PASS" if len(violations) == 0 else "FAIL",
        "violations": violations,
        "datum_conversions": datum_conversions,
        "source_manual": spec.get("source_manual", ""),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="OEM appliance cutout, swing, combustible-wall & datum crosschecker.")
    ap.add_argument("--model", required=True)
    ap.add_argument("--width", type=float, required=True)
    ap.add_argument("--height", type=float, required=True)
    ap.add_argument("--depth", type=float, required=True)
    ap.add_argument("--door-swing-clear", type=float, default=36.0)
    ap.add_argument("--noncombustible-rear", action="store_true")
    ap.add_argument("--hood-aff", type=float, default=None)
    ap.add_argument("--subfloor-t", type=float, default=0.0)
    ap.add_argument("--catalog-json", default=None)
    ap.add_argument("--spec-json", default=None, help="Inline JSON spec dict for arbitrary models without an overlay")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    spec_override = json.loads(args.spec_json) if args.spec_json else None
    res = crosscheck_alcove(
        model=args.model,
        width_in=args.width,
        height_in=args.height,
        depth_in=args.depth,
        door_swing_clear_in=args.door_swing_clear,
        rear_wall_noncombustible=args.noncombustible_rear,
        hood_bottom_aff_in=args.hood_aff,
        subfloor_buildup_t_in=args.subfloor_t,
        spec_override=spec_override,
        catalog_path=args.catalog_json,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
