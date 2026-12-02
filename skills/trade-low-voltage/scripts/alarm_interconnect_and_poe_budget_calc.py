#!/usr/bin/env python3
"""CRC R314/R315 Smoke/CO/520Hz placement, PoE switch wattage budget, and CEC 800.133 Class 2 separation calculator."""
from __future__ import annotations
import argparse, json
from typing import Dict, Any, List

POE_CLASS_WATTS = {"af": 15.4, "at": 30.0, "bt": 60.0}

def evaluate_low_voltage(
    bedrooms: int,
    hallways_outside_bedrooms: int,
    stories: int,
    fuel_burning_or_garage: bool,
    poe_devices: List[str],
    switch_poe_budget_w: float,
    max_cat6_run_ft: float = 150.0,
    parallel_power_sep_in: float = 2.0,
) -> Dict[str, Any]:
    if bedrooms < 0 or hallways_outside_bedrooms < 0 or stories < 1 or switch_poe_budget_w < 0:
        raise ValueError("Invalid counts or negative switch budget")
    smoke_total = bedrooms + max(stories, hallways_outside_bedrooms)
    co_total = (max(stories, hallways_outside_bedrooms)) if fuel_burning_or_garage else 0
    low_freq_520hz_sounders = bedrooms

    raw_poe_w = round(sum(POE_CLASS_WATTS[c] for c in poe_devices), 2)
    design_poe_w = round(raw_poe_w * 1.15, 2)

    violations: List[str] = []
    if design_poe_w > switch_poe_budget_w and raw_poe_w > 0:
        violations.append(f"PoE design load {design_poe_w} W (incl. 15% headroom) exceeds switch budget {switch_poe_budget_w} W")
    if max_cat6_run_ft > 295.0:
        violations.append(f"Cat6 permanent link {max_cat6_run_ft} ft exceeds TIA-568 295 ft (90m) limit")
    if parallel_power_sep_in < 2.0:
        violations.append(f"Parallel separation {parallel_power_sep_in} in < CEC 800.133 minimum 2.0 in from unshielded 120V/240V NM")

    return {
        "status": "PASS" if not violations else "FAIL_LV_CHECK",
        "required_smoke_alarms": smoke_total,
        "required_co_alarms": co_total,
        "required_520hz_pillow_zone_alarms": low_freq_520hz_sounders,
        "poe_connected_watts": raw_poe_w,
        "poe_design_watts_with_15pct_margin": design_poe_w,
        "switch_poe_budget_watts": switch_poe_budget_w,
        "violations": violations,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Smoke/CO/520Hz, PoE budget, and Cat6 separation calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    ap.add_argument("--bedrooms", type=int, required=True)
    ap.add_argument("--hallways", type=int, default=1)
    ap.add_argument("--stories", type=int, default=1)
    ap.add_argument("--fuel-gas", action="store_true")
    ap.add_argument("--poe-classes", type=str, default="", help="Comma-separated af,at,bt")
    ap.add_argument("--switch-watts", type=float, default=120.0)
    ap.add_argument("--max-run-ft", type=float, default=120.0)
    ap.add_argument("--power-sep-in", type=float, default=6.0)
    args = ap.parse_args(argv)
    devs = [x.strip().lower() for x in args.poe_classes.split(",") if x.strip()]
    res = evaluate_low_voltage(
        args.bedrooms, args.hallways, args.stories, args.fuel_gas,
        devs, args.switch_watts, args.max_run_ft, args.power_sep_in
    )
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
