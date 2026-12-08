#!/usr/bin/env python3
"""2025 CPC Table 1215.2(1) Natural Gas Schedule 40 Metallic Pipe Longest-Length Sizing & Pressure Test Calculator."""
from __future__ import annotations
import argparse, json, math
from typing import Dict, Any, List

LENGTH_COLS_FT = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200]
CPC_1215_2_1_CFH = {
    "1/2":   [172, 118,  95,  81,  72,  65,  60,  56,  52,  50,  44,  40,  37,  34],
    "3/4":   [360, 247, 199, 170, 151, 137, 126, 117, 110, 104,  92,  83,  77,  71],
    "1":     [678, 466, 374, 320, 284, 257, 237, 220, 207, 195, 173, 157, 144, 134],
    "1-1/4": [1390, 957, 768, 657, 583, 528, 486, 452, 424, 400, 355, 322, 296, 275],
    "1-1/2": [2090, 1430, 1150, 985, 873, 791, 728, 677, 635, 600, 532, 482, 443, 412],
    "2":     [4020, 2760, 2220, 1900, 1680, 1520, 1400, 1300, 1220, 1160, 1020, 928, 854, 794],
}
PIPE_ORDER = ["1/2", "3/4", "1", "1-1/4", "1-1/2", "2"]

def size_gas_pipe(longest_developed_ft: float, demand_btu_hr: float, heating_value_btu_cf: float = 1100.0) -> Dict[str, Any]:
    if longest_developed_ft <= 0 or demand_btu_hr <= 0 or heating_value_btu_cf <= 0:
        raise ValueError("Length, BTU/hr, and heating value must be > 0")
    if longest_developed_ft > 200:
        raise ValueError("Developed length > 200 ft exceeds standard 10..200 ft table slice")
    col_idx = next(i for i, ft in enumerate(LENGTH_COLS_FT) if ft >= longest_developed_ft)
    table_ft = LENGTH_COLS_FT[col_idx]
    required_cfh = math.ceil(demand_btu_hr / heating_value_btu_cf)

    selected_pipe = None
    selected_cap = None
    for p in PIPE_ORDER:
        cap = CPC_1215_2_1_CFH[p][col_idx]
        if cap >= required_cfh:
            selected_pipe = p
            selected_cap = cap
            break

    if selected_pipe is None:
        return {
            "status": "FAIL_EXCEEDS_2IN",
            "table_column_ft": table_ft,
            "required_cfh": required_cfh,
            "selected_nominal_pipe_in": None,
        }

    return {
        "status": "PASS",
        "code_table": "2025_CPC_Table_1215.2(1)_Sch40_0.5inWC",
        "longest_developed_ft": longest_developed_ft,
        "table_column_ft": table_ft,
        "demand_btu_hr": demand_btu_hr,
        "required_cfh": required_cfh,
        "selected_nominal_pipe_in": selected_pipe,
        "pipe_capacity_cfh": selected_cap,
        "mandatory_test_gate": "CPC 1213.3: >=10 psi air test for >=15 min on gauge reading <=0.2 psi increments; sediment trap ahead of automatic gas controls (range/cooktop/dryer exempt).",
    }

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CPC Table 1215.2(1) Schedule 40 natural gas pipe sizing calculator.")
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    ap.add_argument("--longest-ft", type=float, required=True)
    ap.add_argument("--btu", type=float, required=True)
    ap.add_argument("--heating-value", type=float, default=1100.0)
    args = ap.parse_args(argv)
    res = size_gas_pipe(args.longest_ft, args.btu, args.heating_value)
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
