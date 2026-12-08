#!/usr/bin/env python3
"""CEC/NEC 220.82 Optional Dwelling Load, Single-Phase Voltage Drop, and Multi-Gang Dimmer Derating Calculator."""
from __future__ import annotations
import argparse, json
from typing import Dict, Any, List

AWG_CMIL = {14: 4110, 12: 6530, 10: 10380, 8: 16510, 6: 26240, 4: 41740, 2: 66360, 1: 83690}

def calc_dwelling_load_220_82(
    floor_sqft: float,
    appliance_loads_va: List[float],
    largest_hvac_va: float = 0.0,
    sabc_circuits: int = 2,
    laundry_circuits: int = 1,
    voltage: int = 240,
) -> Dict[str, Any]:
    if floor_sqft <= 0 or sabc_circuits < 2 or laundry_circuits < 1 or voltage <= 0:
        raise ValueError("floor_sqft > 0, sabc_circuits >= 2, laundry_circuits >= 1 required by CEC 220.82")
    general_va = floor_sqft * 3.0 + sabc_circuits * 1500.0 + laundry_circuits * 1500.0 + sum(appliance_loads_va)
    demand_general_va = general_va if general_va <= 10000.0 else 10000.0 + 0.40 * (general_va - 10000.0)
    total_demand_va = round(demand_general_va + max(0.0, largest_hvac_va), 2)
    amps = round(total_demand_va / float(voltage), 2)
    std_services = [100, 125, 150, 200, 225, 400]
    min_service = next((s for s in std_services if s >= amps), 400)
    return {
        "status": "PASS",
        "method": "CEC_220_82_OPTIONAL",
        "connected_general_va": round(general_va, 2),
        "demand_general_va": round(demand_general_va, 2),
        "hvac_demand_va": round(max(0.0, largest_hvac_va), 2),
        "total_demand_va": total_demand_va,
        "calculated_amps_at_240v": amps,
        "minimum_standard_feeder_or_service_amps": min_service,
    }

def calc_voltage_drop_and_dimmer(
    awg: int,
    amps: float,
    one_way_ft: float,
    voltage: float = 120.0,
    conductor: str = "copper",
    max_pct: float = 3.0,
    dimmer_rated_led_w: float = 150.0,
    fins_removed_sides: int = 0,
) -> Dict[str, Any]:
    if awg not in AWG_CMIL:
        raise ValueError(f"Unsupported AWG {awg}; supported: {sorted(AWG_CMIL.keys())}")
    if amps < 0 or one_way_ft < 0 or voltage <= 0 or fins_removed_sides not in (0, 1, 2):
        raise ValueError("Invalid electrical parameters")
    k = 12.9 if conductor.lower() == "copper" else 21.2
    vd = (2.0 * k * amps * one_way_ft) / AWG_CMIL[awg]
    vd_pct = round((vd / voltage) * 100.0, 2)
    derate_factor = {0: 1.0, 1: 0.80, 2: 0.65}[fins_removed_sides]
    derated_led_w = round(dimmer_rated_led_w * derate_factor, 1)
    return {
        "status": "PASS" if vd_pct <= max_pct else "FAIL_VOLTAGE_DROP",
        "awg": awg,
        "conductor": conductor.lower(),
        "voltage_drop_volts": round(vd, 2),
        "voltage_drop_pct": vd_pct,
        "max_allowed_pct": max_pct,
        "dimmer_derated_max_led_watts": derated_led_w,
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CEC 220.82 load, voltage drop, and dimmer ganging calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_ld = sub.add_parser("load")
    p_ld.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_ld.add_argument("--sqft", type=float, required=True)
    p_ld.add_argument("--appliances-va", type=str, default="")
    p_ld.add_argument("--hvac-va", type=float, default=0.0)
    p_vd = sub.add_parser("vdrop")
    p_vd.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_vd.add_argument("--awg", type=int, required=True)
    p_vd.add_argument("--amps", type=float, required=True)
    p_vd.add_argument("--feet", type=float, required=True)
    p_vd.add_argument("--voltage", type=float, default=120.0)
    p_vd.add_argument("--fins-removed", type=int, default=0, choices=[0, 1, 2])
    args = ap.parse_args(argv)
    if args.cmd == "load":
        apps = [float(x) for x in args.appliances_va.split(",") if x.strip()]
        res = calc_dwelling_load_220_82(args.sqft, apps, largest_hvac_va=args.hvac_va)
    else:
        res = calc_voltage_drop_and_dimmer(args.awg, args.amps, args.feet, voltage=args.voltage, fins_removed_sides=args.fins_removed)
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
