#!/usr/bin/env python3
"""Project-agnostic concealed bookcase (Murphy) door swing-chord, appliance pass-through and opening-area arithmetic.

Arithmetic only, on the inputs a caller supplies. A check whose physical inputs are missing is reported as
unassessed (null) with a reason; nothing is filled in. Requirements (a required net area, a high/low placement
rule) are caller-declared numbers with a caller-declared source string: the source is provenance, not proof that
the rule applies. No result is a field verification, code approval or manufacturer approval.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any, Dict, List, Optional, Sequence

BASIS = ("arithmetic on the supplied inputs only; not a field verification, code approval or manufacturer "
         "approval; requirement sources are caller-declared and not independently validated")
DEPRECATED_KEYS = {
    "passes_cmc_100_sq_in": "deprecated, always null: applicability unverified; use meets_required_net_area",
    "cmc_deficit_sq_in": "deprecated, always null: use net_area_deficit_sq_in",
    "passes_lg_high_low_split": "deprecated, always null: applicability unverified; use meets_declared_high_low_rule",
}


def _finite(name: str, value: Any, *, positive: bool = False, nonneg: bool = False) -> float:
    """Reject malformed or nonfinite numbers at the affected boundary instead of computing a verdict from them.

    Physical lengths are `positive`; clearances, insets, gaps and elevations may legitimately be zero (`nonneg`).
    """
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number, got {value!r}")
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, got {value!r}") from None
    if not math.isfinite(v):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if positive and v <= 0:
        raise ValueError(f"{name} must be > 0, got {value!r}")
    if nonneg and v < 0:
        raise ValueError(f"{name} must be >= 0, got {value!r}")
    return v


def _opt(name: str, value: Any, **kw: bool) -> Optional[float]:
    """None stays None (not supplied -> unassessed); a supplied value is validated."""
    return None if value is None else _finite(name, value, **kw)


def _missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _ratio(name: str, value: Any) -> float:
    v = _finite(name, value)
    if not 0.0 < v <= 1.0:
        raise ValueError(f"{name} must be a free-area ratio in (0, 1], got {value!r}")
    return v


def _aggregate(results: Dict[str, Optional[bool]]) -> Optional[bool]:
    """overall over the requested checks only: False if any is False, True only if all are True, else None."""
    if not results:
        return None
    vals = list(results.values())
    if any(v is False for v in vals):
        return False
    if all(v is True for v in vals):
        return True
    return None


def check_swing_and_hinge_clearance(
    jamb_clear_width_in: float,
    case_width_in: float,
    case_depth_in: float,
    hinge_gap_in: float = 0.25,
    pivot_inset_x_in: float = 0.0,
    pivot_inset_y_in: float = 0.0,
    lock_bevel_deg: float = 0.0,
    casing_projection_in: float = 0.0,
    hallway_clear_width_in: Optional[float] = None,
) -> Dict[str, Any]:
    jamb_clear_width_in = _finite("jamb_clear_width_in", jamb_clear_width_in, positive=True)
    case_width_in = _finite("case_width_in", case_width_in, positive=True)
    case_depth_in = _finite("case_depth_in", case_depth_in, positive=True)
    hinge_gap_in = _finite("hinge_gap_in", hinge_gap_in, nonneg=True)
    pivot_inset_x_in = _finite("pivot_inset_x_in", pivot_inset_x_in, nonneg=True)
    pivot_inset_y_in = _finite("pivot_inset_y_in", pivot_inset_y_in, nonneg=True)
    lock_bevel_deg = _finite("lock_bevel_deg", lock_bevel_deg, nonneg=True)
    if lock_bevel_deg >= 90.0:
        raise ValueError(f"lock_bevel_deg must be < 90, got {lock_bevel_deg!r}")
    casing_projection_in = _finite("casing_projection_in", casing_projection_in, nonneg=True)
    hallway_clear_width_in = _opt("hallway_clear_width_in", hallway_clear_width_in, positive=True)
    r_diag_raw_in = math.hypot(case_width_in, case_depth_in)
    pivot_x = hinge_gap_in + pivot_inset_x_in

    dx_front = max(0.0, case_width_in - pivot_inset_x_in)
    dy_front = pivot_inset_y_in
    r_front = math.hypot(dx_front, dy_front)

    rear_depth = max(0.0, case_depth_in - pivot_inset_y_in)
    bevel_reduction_x = rear_depth * math.tan(math.radians(max(0.0, lock_bevel_deg)))
    dx_back = max(0.0, dx_front - bevel_reduction_x)
    r_back = math.hypot(dx_back, rear_depth)

    max_radius = max(r_front, r_back)
    max_x_reach_in = pivot_x + max_radius
    effective_jamb_limit = jamb_clear_width_in - casing_projection_in
    swing_clearance_in = effective_jamb_limit - max_x_reach_in
    clears_jamb = swing_clearance_in >= 0.0625 - 1e-6

    outswing_projection_in = dx_front + pivot_inset_y_in
    unassessed: List[Dict[str, str]] = []
    if hallway_clear_width_in is None:
        clears_hallway: Optional[bool] = None
        unassessed.append({"check": "clears_hallway", "reason": "hallway clear width not supplied"})
    else:
        clears_hallway = outswing_projection_in <= hallway_clear_width_in - 6.0

    return {
        "r_diag_raw_in": round(r_diag_raw_in, 4),
        "max_swing_radius_from_pivot_in": round(max_radius, 4),
        "max_x_reach_in": round(max_x_reach_in, 4),
        "swing_clearance_in": round(swing_clearance_in, 4),
        "clears_jamb": clears_jamb,
        "outswing_projection_in": round(outswing_projection_in, 4),
        "clears_hallway": clears_hallway,
        "unassessed": unassessed,
    }


def check_appliance_passthrough(
    jamb_clear_width_in: float,
    appliance_width_in: Optional[float],
    case_depth_in: float,
    hinge_gap_in: float = 0.25,
    pivot_inset_x_in: float = 1.25,
    pivot_inset_y_in: float = 0.75,
    appliance_open_door_depth_in: Optional[float] = None,
    rear_clearance_in: Optional[float] = None,
    closet_depth_in: Optional[float] = None,
) -> Dict[str, Any]:
    jamb_clear_width_in = _finite("jamb_clear_width_in", jamb_clear_width_in, positive=True)
    appliance_width_in = _opt("appliance_width_in", appliance_width_in, positive=True)
    case_depth_in = _finite("case_depth_in", case_depth_in, positive=True)
    hinge_gap_in = _finite("hinge_gap_in", hinge_gap_in, nonneg=True)
    pivot_inset_x_in = _finite("pivot_inset_x_in", pivot_inset_x_in, nonneg=True)
    pivot_inset_y_in = _finite("pivot_inset_y_in", pivot_inset_y_in, nonneg=True)
    appliance_open_door_depth_in = _opt("appliance_open_door_depth_in", appliance_open_door_depth_in, positive=True)
    rear_clearance_in = _opt("rear_clearance_in", rear_clearance_in, nonneg=True)
    closet_depth_in = _opt("closet_depth_in", closet_depth_in, positive=True)
    intrusion_at_90_in =hinge_gap_in + pivot_inset_x_in + max(0.0, case_depth_in - pivot_inset_y_in)
    clear_width_at_90_deg_in = jamb_clear_width_in - intrusion_at_90_in
    unassessed: List[Dict[str, str]] = []

    if appliance_width_in is None:
        pass_before: Optional[bool] = None
        pass_after: Optional[bool] = None
        move_in: Optional[bool] = None
        unassessed.append({"check": "pass_before_hanging/pass_after_hanging", "reason": "appliance width not supplied"})
    else:
        pass_before = jamb_clear_width_in >= appliance_width_in + 0.25 - 1e-6
        pass_after = clear_width_at_90_deg_in >= appliance_width_in + 0.25 - 1e-6
        move_in = pass_before and not pass_after

    missing = [n for n, v in (("appliance open-door depth", appliance_open_door_depth_in),
                              ("rear clearance", rear_clearance_in)) if v is None]
    required_depth_in: Optional[float] = None
    closet_depth_ok: Optional[bool] = None
    if missing:
        unassessed.append({"check": "required_closet_depth_in/closet_depth_ok", "reason": " and ".join(missing) + " not supplied"})
    else:
        required_depth_in = appliance_open_door_depth_in + rear_clearance_in + case_depth_in
        if closet_depth_in is None:
            unassessed.append({"check": "closet_depth_ok", "reason": "closet depth not supplied"})
        else:
            closet_depth_ok = closet_depth_in >= required_depth_in - 1e-6

    return {
        "pass_before_hanging": pass_before,
        "pass_after_hanging": pass_after,
        "move_in_before_hanging_mandatory": move_in,
        "clear_width_at_90_deg_in": round(clear_width_at_90_deg_in, 4),
        "required_closet_depth_in": None if required_depth_in is None else round(required_depth_in, 4),
        "closet_depth_ok": closet_depth_ok,
        "unassessed": unassessed,
    }


def check_makeup_air_louvers(
    openings: Sequence[Dict[str, Any]],
    required_net_sq_in: Optional[float] = None,
    requirement_source: Optional[str] = None,
    high_low_rule: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Opening-area arithmetic on explicit opening records.

    Each record: `free_area_ratio` (from the grille's own data) and either `width_in` + `height_in` or
    `gross_area_sq_in`; optional `bottom_aff_in` + `top_aff_in`. A missing area, ratio or elevation leaves the
    affected value/check unassessed with a reason (nothing is defaulted); a supplied but invalid value (nonfinite,
    non-positive size, ratio outside (0, 1], negative elevation, top not above bottom) is rejected.

    `required_net_sq_in` + `requirement_source` request the net-area comparison. `high_low_rule` requests the
    placement comparison and must state its own numbers: {"high_min_bottom_aff_in", "low_max_top_aff_in",
    "min_net_each_sq_in", "source"}. Both sources are caller declarations, echoed as such. A requested comparison
    whose numbers or source are incomplete stays in `overall_pass_covers` as null with the missing fields named.
    """
    unassessed: List[Dict[str, str]] = []
    gross_area: Optional[float] = 0.0
    net_area: Optional[float] = 0.0
    placement_known = bool(openings)
    recs: List[Dict[str, Any]] = []
    for i, op in enumerate(openings):
        oid = str(op.get("id", f"opening_{i + 1}"))
        g: Optional[float]
        if not _missing(op.get("gross_area_sq_in")):
            g = _finite(f"{oid}.gross_area_sq_in", op["gross_area_sq_in"], positive=True)
        else:
            w, h = op.get("width_in"), op.get("height_in")
            wv = None if _missing(w) else _finite(f"{oid}.width_in", w, positive=True)
            hv = None if _missing(h) else _finite(f"{oid}.height_in", h, positive=True)
            absent = [n for n, v in (("width", wv), ("height", hv)) if v is None]
            if absent:
                g = None
                unassessed.append({"check": "gross_area_sq_in", "reason": f"{oid}: opening {' and '.join(absent)} not supplied"})
            else:
                g = wv * hv
        gross_area = None if (g is None or gross_area is None) else gross_area + g

        n: Optional[float] = None
        if _missing(op.get("free_area_ratio")):
            unassessed.append({"check": "net_free_area_sq_in", "reason": f"{oid}: free-area ratio not supplied"})
        else:
            r = _ratio(f"{oid}.free_area_ratio", op["free_area_ratio"])
            if g is None:
                unassessed.append({"check": "net_free_area_sq_in", "reason": f"{oid}: opening area unknown"})
            else:
                n = g * r
        net_area = None if (n is None or net_area is None) else net_area + n

        bottom = None if _missing(op.get("bottom_aff_in")) else _finite(f"{oid}.bottom_aff_in", op["bottom_aff_in"], nonneg=True)
        top = None if _missing(op.get("top_aff_in")) else _finite(f"{oid}.top_aff_in", op["top_aff_in"], nonneg=True)
        if bottom is not None and top is not None and top <= bottom:
            raise ValueError(f"{oid}: top_aff_in ({top!r}) must be greater than bottom_aff_in ({bottom!r})")
        if bottom is None or top is None:
            placement_known = False
        recs.append({"net": n, "bottom": bottom, "top": top})
    if not openings:
        unassessed.append({"check": "net_free_area_sq_in", "reason": "no opening records supplied"})
        gross_area = None
        net_area = None

    requested: Dict[str, Optional[bool]] = {}

    meets_net: Optional[bool] = None
    net_deficit: Optional[float] = None
    req_src = None if _missing(requirement_source) else str(requirement_source)
    if not _missing(required_net_sq_in) or req_src is not None:
        required_net_sq_in = (None if _missing(required_net_sq_in)
                              else _finite("required_net_sq_in", required_net_sq_in, positive=True))
        absent = [n for n, v in (("required net area", required_net_sq_in), ("requirement source", req_src)) if v is None]
        if absent:
            unassessed.append({"check": "meets_required_net_area", "reason": " and ".join(absent) + " not supplied"})
        elif net_area is None:
            unassessed.append({"check": "meets_required_net_area", "reason": "net free area unknown"})
        else:
            meets_net = net_area >= required_net_sq_in - 1e-6
            net_deficit = round(max(0.0, required_net_sq_in - net_area), 2)
        requested["meets_required_net_area"] = meets_net
    else:
        required_net_sq_in = None

    meets_hl: Optional[bool] = None
    rule_echo: Optional[Dict[str, Any]] = None
    if high_low_rule is not None:
        keys = ("high_min_bottom_aff_in", "low_max_top_aff_in", "min_net_each_sq_in")
        vals = {k: (None if _missing(high_low_rule.get(k)) else _finite(f"high_low_rule.{k}", high_low_rule[k], nonneg=True))
                for k in keys}
        src = None if _missing(high_low_rule.get("source")) else str(high_low_rule["source"])
        rule_echo = dict(vals, source=src, declared_by="caller")
        absent = [k for k in keys if vals[k] is None] + ([] if src is not None else ["source"])
        if absent:
            unassessed.append({"check": "meets_declared_high_low_rule", "reason": "high/low rule incomplete: " + ", ".join(absent) + " not supplied"})
        elif not placement_known:
            unassessed.append({"check": "meets_declared_high_low_rule", "reason": "opening elevations not supplied"})
        elif any(r["net"] is None for r in recs):
            unassessed.append({"check": "meets_declared_high_low_rule", "reason": "an opening's net area is unknown"})
        else:
            hi_min, lo_max, each_min = (vals[k] for k in keys)
            has_high = any(r["bottom"] >= hi_min - 1e-6 and r["net"] >= each_min - 1e-6 for r in recs)
            has_low = any(r["top"] <= lo_max + 1e-6 and r["net"] >= each_min - 1e-6 for r in recs)
            meets_hl = has_high and has_low
        requested["meets_declared_high_low_rule"] = meets_hl

    if not requested:
        unassessed.append({"check": "overall_pass", "reason": "no requirement or placement rule declared"})

    return {
        "gross_area_sq_in": None if gross_area is None else round(gross_area, 2),
        "net_free_area_sq_in": None if net_area is None else round(net_area, 2),
        "placement_known": placement_known,
        "required_net_sq_in": required_net_sq_in,
        "requirement_source": req_src,
        "requirement_declared_by": "caller" if req_src is not None else None,
        "meets_required_net_area": meets_net,
        "net_area_deficit_sq_in": net_deficit,
        "high_low_rule": rule_echo,
        "meets_declared_high_low_rule": meets_hl,
        "overall_pass": _aggregate(requested),
        "overall_pass_covers": sorted(requested),
        "passes_cmc_100_sq_in": None,
        "cmc_deficit_sq_in": None,
        "passes_lg_high_low_split": None,
        "deprecated_keys": DEPRECATED_KEYS,
        "unassessed": unassessed,
    }


def _parse_opening(text: str) -> Dict[str, Any]:
    """ID:WIDTH:HEIGHT:FREE_RATIO[:BOTTOM_AFF:TOP_AFF] -- an empty field means not supplied (left unassessed)."""
    parts = text.split(":")
    if len(parts) not in (4, 6):
        raise argparse.ArgumentTypeError(f"--opening expects ID:WIDTH:HEIGHT:FREE_RATIO[:BOTTOM_AFF:TOP_AFF], got {text!r}")
    rec: Dict[str, Any] = {"id": parts[0] or "opening"}
    for name, tok in zip(("width_in", "height_in", "free_area_ratio", "bottom_aff_in", "top_aff_in"), parts[1:]):
        if tok.strip() == "":
            continue
        try:
            rec[name] = _finite(name, tok)
        except ValueError as exc:
            raise argparse.ArgumentTypeError(str(exc)) from None
    return rec


def _num(positive: bool = False):
    def conv(text: str) -> float:
        try:
            return _finite("value", text, positive=positive)
        except ValueError as exc:
            raise argparse.ArgumentTypeError(str(exc)) from None
    return conv


def _ratio_arg(text: str) -> float:
    try:
        return _ratio("--louver-ratio", text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Concealed bookcase door swing, pass-through and opening-area arithmetic "
                                             "(missing inputs are reported as unassessed, never assumed).")
    ap.add_argument("--jamb-width", type=_num(True), required=True)
    ap.add_argument("--case-width", type=_num(True), required=True)
    ap.add_argument("--case-depth", type=_num(True), required=True)
    # Door hardware parameters (design assumptions with stated defaults; echoed under inputs.assumptions).
    ap.add_argument("--hinge-gap", type=_num(), default=None)
    ap.add_argument("--pivot-inset-x", type=_num(), default=None)
    ap.add_argument("--pivot-inset-y", type=_num(), default=None)
    ap.add_argument("--lock-bevel-deg", type=_num(), default=None)
    # Site and appliance measurements: no defaults.
    ap.add_argument("--hallway-clear-width", type=_num(True), default=None)
    ap.add_argument("--appliance-width", type=_num(True), default=None)
    ap.add_argument("--closet-depth", type=_num(True), default=None)
    ap.add_argument("--appliance-open-door-depth", type=_num(True), default=None)
    ap.add_argument("--rear-clearance", type=_num(), default=None)  # >= 0; zero is a legitimate clearance
    # Openings: explicit records, or an area-only scenario (placement unknown).
    ap.add_argument("--opening", type=_parse_opening, action="append", default=[],
                    help="ID:WIDTH:HEIGHT:FREE_RATIO[:BOTTOM_AFF:TOP_AFF] (repeatable)")
    ap.add_argument("--gross-cutout-sq-in", type=_num(True), default=None)
    ap.add_argument("--louver-ratio", type=_ratio_arg, default=None)
    # Caller-declared requirements (numbers + source; the source is provenance, not proof of applicability).
    ap.add_argument("--required-net-sq-in", type=_num(True), default=None)
    ap.add_argument("--requirement-source", default=None)
    ap.add_argument("--high-low-rule", default=None, help="HIGH_MIN_BOTTOM_AFF:LOW_MAX_TOP_AFF:MIN_NET_EACH_SQ_IN")
    ap.add_argument("--high-low-rule-source", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    area_only = args.gross_cutout_sq_in is not None or args.louver_ratio is not None
    if area_only and args.opening:
        ap.error("give either --opening records or --gross-cutout-sq-in/--louver-ratio, not both")
    # A partial requirement or rule is passed through: the requested check stays unassessed with the missing part named.
    rule = None
    if args.high_low_rule is not None or args.high_low_rule_source is not None:
        rule = {"source": args.high_low_rule_source}
        if args.high_low_rule is not None:
            parts = args.high_low_rule.split(":")
            if len(parts) != 3:
                ap.error("--high-low-rule expects HIGH_MIN_BOTTOM_AFF:LOW_MAX_TOP_AFF:MIN_NET_EACH_SQ_IN")
            for k, tok in zip(("high_min_bottom_aff_in", "low_max_top_aff_in", "min_net_each_sq_in"), parts):
                if tok.strip() != "":
                    try:
                        rule[k] = _finite(f"--high-low-rule {k}", tok)
                    except ValueError as exc:
                        ap.error(str(exc))

    hw_defaults = {"hinge_gap_in": 0.25, "pivot_inset_x_in": 0.0, "pivot_inset_y_in": 0.0, "lock_bevel_deg": 0.0}
    hw_given = {"hinge_gap_in": args.hinge_gap, "pivot_inset_x_in": args.pivot_inset_x,
                "pivot_inset_y_in": args.pivot_inset_y, "lock_bevel_deg": args.lock_bevel_deg}
    hw = {k: (hw_given[k] if hw_given[k] is not None else hw_defaults[k]) for k in hw_defaults}

    openings = list(args.opening)
    if area_only:
        openings = [{"id": "declared_total_cutout", "gross_area_sq_in": args.gross_cutout_sq_in,
                     "free_area_ratio": args.louver_ratio}]
    try:
        swing = check_swing_and_hinge_clearance(
            jamb_clear_width_in=args.jamb_width, case_width_in=args.case_width, case_depth_in=args.case_depth,
            hallway_clear_width_in=args.hallway_clear_width, **hw)
        passthrough = check_appliance_passthrough(
            jamb_clear_width_in=args.jamb_width, appliance_width_in=args.appliance_width,
            case_depth_in=args.case_depth, hinge_gap_in=hw["hinge_gap_in"], pivot_inset_x_in=hw["pivot_inset_x_in"],
            pivot_inset_y_in=hw["pivot_inset_y_in"], appliance_open_door_depth_in=args.appliance_open_door_depth,
            rear_clearance_in=args.rear_clearance, closet_depth_in=args.closet_depth)
        makeup = check_makeup_air_louvers(openings, required_net_sq_in=args.required_net_sq_in,
                                          requirement_source=args.requirement_source, high_low_rule=rule)
    except ValueError as exc:
        ap.error(str(exc))

    measured = {"jamb_width_in": args.jamb_width, "case_width_in": args.case_width, "case_depth_in": args.case_depth,
                "hallway_clear_width_in": args.hallway_clear_width, "appliance_width_in": args.appliance_width,
                "closet_depth_in": args.closet_depth, "appliance_open_door_depth_in": args.appliance_open_door_depth,
                "rear_clearance_in": args.rear_clearance, "openings": openings}
    out = {
        "basis": BASIS,
        "inputs": {
            "supplied": {k: v for k, v in measured.items() if v not in (None, [])},
            "not_supplied": sorted(k for k, v in measured.items() if v in (None, [])),
            "assumptions": {k: {"value": hw[k], "defaulted": hw_given[k] is None} for k in hw},
        },
        "swing": swing,
        "passthrough": passthrough,
        "makeup_air": makeup,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
