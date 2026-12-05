#!/usr/bin/env python3
"""Backward-compatible entrypoint delegating to canonical `renovation_accounting.py`.

Preserves all `r1` imports and CLI subcommands (`stick-yield`, `surface-takeoff`,
`orthogonal-run`, `reconcile-stock`, `private-accounting`, `export-public-bom`) plus
all `r2` unified payroll/subcontract/airlock subcommands without duplicating logic.
"""
from __future__ import annotations

from pathlib import Path
import sys

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from renovation_accounting import (  # noqa: E402, F401
    ALLOWED_PUBLIC_STOCK_STATUSES,
    ALLOWED_STOCK_STATES,
    CANONICAL_TAX_CATEGORIES,
    FORBIDDEN_PUBLIC_KEYS,
    PUBLIC_STATUS_MAP,
    PublicFirewallViolation,
    assess_material_policy,
    compute_1d_stick_yield,
    compute_2d_surface_takeoff,
    compute_orthogonal_run_footage,
    export_public_bom,
    format_and_validate_payment_memo,
    main,
    parse_json_strict,
    reconcile_inventory_and_returns,
    summarize_private_rental_accounting,
    summarize_unified_renovation_ledger,
    validate_public_airlock_payload,
)

if __name__ == "__main__":
    raise SystemExit(main())
