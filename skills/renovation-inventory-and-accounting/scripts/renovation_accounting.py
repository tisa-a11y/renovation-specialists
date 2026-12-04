#!/usr/bin/env python3
"""Unified Renovation Accounting, Payroll, Subcontractor Milestones, Physical Inventory,
Deterministic 1D/2D/3D Takeoffs, and Fail-Closed Public Crew Airlock (`renovation_accounting.py`).

Cross-host compatible with Python 3.9+ and Python 3.14+ (standard library only).
Uses `decimal.Decimal` for cent-exact accounting and never initiates payments or exposes
Private financial figures to shared/crew outputs.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import html
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple, Union

CENTS = Decimal("0.01")

UNKNOWN_TOKENS = frozenset({"", "unknown", "tbd", "n/a", "na", "unverified", "none", "null"})

KNOWN_UOMS = frozenset({
    "ea", "pc", "pcs", "box", "boxes", "ctn", "carton", "sheet", "sheets",
    "ft", "lf", "in", "sqft", "sq_ft", "roll", "roll_250ft", "tube", "tubes",
    "bag", "bags", "pk", "pack", "packs", "breaker", "breakers", "appliance",
    "appliances", "gal", "lb", "kit",
})

UOM_CANONICAL_MAP: Dict[str, str] = {
    "pcs": "pc",
    "boxes": "box",
    "carton": "ctn",
    "sheets": "sheet",
    "lf": "ft",
    "sq_ft": "sqft",
    "tubes": "tube",
    "bags": "bag",
    "pk": "pack",
    "packs": "pack",
    "breakers": "breaker",
    "appliances": "appliance",
}

STOCK_STATE_ALIASES: Dict[str, str] = {
    "installed_or_cut": "installed_in_room",
    "reusable_surplus": "surplus_reusable",
}

ALLOWED_STOCK_STATES = frozenset({
    "purchased",
    "verified_on_site",
    "installed_in_room",
    "surplus_reusable",
    "return_pending",
    "unknown",
})

ALLOWED_PUBLIC_STOCK_STATUSES = frozenset({
    "on_site",
    "verify_stock",
    "to_buy",
    "return_pending",
})

PUBLIC_STATUS_MAP: Dict[str, str] = {
    "verified_on_site": "on_site",
    "surplus_reusable": "on_site",
    "installed_in_room": "on_site",
    "purchased": "verify_stock",
    "unknown": "verify_stock",
    "return_pending": "return_pending",
}

TAX_CATEGORY_ALIASES: Dict[str, str] = {
    "appliance_or_carpet_5yr": "appliances_equipment_5yr",
    "current_year_repair": "current_year_repair_maintenance",
}

CANONICAL_TAX_CATEGORIES = (
    "capital_improvement_27_5yr",
    "appliances_equipment_5yr",
    "current_year_repair_maintenance",
    "building_common_area_split",
    "de_minimis_safe_harbor",
    "tools_and_consumables",
    "non_deductible_owner_sweat_equity",
)

ALLOWED_PAYROLL_KINDS = frozenset({
    "hourly_shift",
    "draw_or_advance",
    "lump_sum_fee",
    "bonus",
    "material_reimbursement",
    "owner_sweat_equity",
})

PAYMENT_STATUS_MAP: Dict[str, str] = {
    "bank_confirmed_paid": "bank_confirmed_paid",
    "bank-confirmed paid": "bank_confirmed_paid",
    "notes_reported_paid": "notes_reported_paid",
    "notes-reported paid": "notes_reported_paid",
    "payment_in_process": "payment_in_process",
    "payment in process": "payment_in_process",
    "owed": "owed",
    "unverified": "unverified",
    "unknown": "unverified",
    "": "unverified",
}

# Strict public schema whitelists
ALLOWED_BOM_TOP_KEYS = frozenset({"schema", "items"})
ALLOWED_BOM_ITEM_KEYS = frozenset({
    "sku", "item", "room", "qty_needed", "unit", "uom", "stock_status",
    "notes_en", "notes_es", "notes_ru",
})
ALLOWED_LEDGER_TOP_KEYS = frozenset({
    "schema", "tier", "project", "bead_id", "updated_at", "policy",
    "governing_triage_and_plan_sources", "drywall_dec7_allocation_pool",
    "items", "shortfalls", "return_watch",
})
ALLOWED_LEDGER_ITEM_KEYS = ALLOWED_BOM_ITEM_KEYS | frozenset({"delivery_window"})
ALLOWED_SHORTFALL_KEYS = frozenset({
    "sku", "item", "room", "delivered_qty", "needed_qty", "shortfall_qty",
    "unit", "uom", "stock_status", "notes_en", "notes_es",
})
ALLOWED_RETURN_WATCH_KEYS = frozenset({
    "sku", "item", "room", "qty", "unit", "uom", "delivered_date", "ordered_date",
    "return_by_date", "return_deadline_status", "todoist_id", "stock_status",
    "notes_en", "notes_es",
})
ALLOWED_DRYWALL_POOL_KEYS = frozenset({
    "delivery_status", "locked_thickness_rule", "total_sheets_ordered",
    "regular_half_inch_sheets_240891", "mold_guard_half_inch_sheets_313288",
    "room_allocations",
})
ALLOWED_DRYWALL_ALLOC_KEYS = frozenset({
    "room", "mold_guard_sheets", "regular_sheets", "scope",
})
ALLOWED_ROOM_PLAN_BOM_ITEM_KEYS = ALLOWED_BOM_ITEM_KEYS | frozenset({
    "id", "category", "name_en", "name_es", "name_ru", "sku_or_model",
    "qty_net", "qty_gross", "status",
})
ALLOWED_ROOM_PLAN_TOP_KEYS = frozenset({
    "accessible_attic_jboxes", "actionable_shop_schedules", "active_holds",
    "appliance_and_vent_requirements", "appliances", "author", "base_rev",
    "bead_id", "cabinets", "canonical_walls_and_sections",
    "case_and_hardware_parameters", "circuit_pull_cut_tag_schedule", "circuits",
    "co_authors", "cold_start_playbook", "collision_cutaways", "companion_docs",
    "companion_interactive_plans", "companion_mockup_guide",
    "companion_specialist_plan", "coordinate_system", "default_nodes_in",
    "devices_by_room_and_elevation", "dimensions", "display_policy",
    "electrical_circuit_13", "electrical_rules", "element_id", "enclosure_rules",
    "equipment_basis", "exclusion_and_hold_zones", "existing_original_trim",
    "existing_panel_reused_circuits", "field_overrides", "fixtures_and_zones",
    "flagged_clashes", "gallery_buckets", "governing_sources", "governing_spec",
    "history", "horizontal_bore_bands_aff_in", "insulation_dam",
    "interactive_controls_contract", "interactive_option_toggles",
    "key_fact_cards", "key_landmarks_in", "kitchen_devices",
    "lead_owner_on_site", "lid_insulation", "lid_spec_en", "lid_spec_es",
    "life_safety_smoke_co", "master_plan_r4_sha256",
    "material_takeoff_baseline_zero_prices", "materials_bom", "module_id",
    "movable_nodes", "nine_point_measurements_b7_b15", "options", "orientation",
    "osb_kerf_and_platform_note", "owner_update", "owner_update_2026_11_22",
    "photo", "pins", "plan_id", "planned_attic_wire_routes",
    "planned_hvac_wire_routes", "planned_laundry_wire_route",
    "planned_wire_routes", "planned_wire_routes_circuit_13",
    "planned_wire_routes_kitchen", "planned_wire_routes_whole_unit",
    "planning_visit_status", "platform_sheets_4x8", "points",
    "privacy_and_policy", "programmatic_svg_shop_geometry", "project",
    "rectangles", "registered_live", "resolved_field_pins",
    "rev_r3_working_plans", "rev_r9_hardware_bom_zero_prices", "revision",
    "revision_label", "room", "room_electrical", "room_geometry",
    "room_geometry_in", "room_id", "room_model", "scale_and_datum_rules",
    "schema_version", "sheets_index_b01_to_b06", "sheets_index_e01_to_e06",
    "site_state", "sources", "status", "status_sync", "steps_8_phase",
    "subpanel_dining", "subpanel_schedule_20_spaces", "takeoff_settings",
    "target_delivery_date", "temp_bedroom_closet_niche_in",
    "temp_bedroom_closet_opening", "tile_and_wainscot_specs",
    "tile_installer_status", "title", "title_en", "title_es",
    "total_osb_sheets_4x8_net", "trade_packets_rev_r4", "trade_slices", "tub",
    "ui_chrome_i18n", "units", "unknowns", "unplaced_references", "updated_at",
    "vibration_pads_tbd_with_next", "walkway_sheets_4x8", "wall_id",
    "wall_sections", "wall_segments", "wall_substrate", "walls",
    "whole_unit_room_polygons_in",
})

MONTH_NAME_TO_INT: Dict[str, int] = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

ISO_PERIOD_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})(?:\s*(?:to|[-–—])\s*(\d{4})-(\d{2})-(\d{2}))?$",
    re.IGNORECASE,
)
SLASH_PERIOD_RE = re.compile(
    r"^(\d{1,2})/(\d{1,2})/(\d{4})(?:\s*(?:to|[-–—])\s*(\d{1,2})/(\d{1,2})/(\d{4}))?$",
    re.IGNORECASE,
)
MONTH_SAME_RANGE_RE = re.compile(
    r"^([A-Za-z]+)\.?\s+(\d{1,2})(?:\s*(?:to|[-–—])\s*(\d{1,2}))?,?\s+(\d{4})$"
)
MONTH_CROSS_RANGE_RE = re.compile(
    r"^([A-Za-z]+)\.?\s+(\d{1,2})(?:,\s*(\d{4}))?\s*(?:to|[-–—])\s*([A-Za-z]+)\.?\s+(\d{1,2}),?\s+(\d{4})$"
)

INLINE_HTML_TAG_RE = re.compile(r"<[^>]+>")
UNKNOWN_WORD_IN_PERIOD_RE = re.compile(
    r"\b(?:unknown|tbd|unverified|pending|none|null|n/?a)\b",
    re.IGNORECASE,
)
ROOM_PLAN_SCHEMA_VERSION_RE = re.compile(r"^\d+\.\d+(?:\.\d+|-[a-z0-9._-]+)?$", re.IGNORECASE)
STRICT_ISO_DATE_OR_TS_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)?$"
)
DAY_ONLY_SPAN_RE = re.compile(r"^(\d{1,2})(?:\s*(?:to|[-–—])\s*(\d{1,2}))?$")

# High-sensitivity public airlock patterns (raw strings for Python 3.9 + 3.14 safety)
CURRENCY_RE = re.compile(
    r"(?:\$|\bUSD\s*[:=-]?\s*[-+]?(?:\d|\.\d)|\b\d[\d,]*(?:\.\d+)?\s*USD\b)",
    re.IGNORECASE,
)
FINANCIAL_KEY_TOKEN_RE = re.compile(
    r"(?:^|[^a-z0-9])(?:price|prices|cost|costs|invoice|invoices|receipt|receipts|refund|refunds"
    r"|wage|wages|salary|salaries|hourly|billable|owed|paid|payment|payments|retainer|retention"
    r"|dollar|dollars|usd|budget|budgets|bid|bids|fee|fees|reimbursement|reimbursements"
    r"|payroll|timesheet|zelle|venmo|ach|rate|rates|pay|margin|profit|credit|credits|debit"
    r"|loan|apr|acct|iban|bank_routing|ssn|ein|tin|amount|amounts|balance|balances"
    r"|liability|bonus|bonuses|commission|deposit|deposits|charge|charges)(?:$|[^a-z0-9])",
    re.IGNORECASE,
)
EXACT_ZERO_PRICE_POLICY_KEYS = frozenset({
    "material_takeoff_baseline_zero_prices",
    "rev_r9_hardware_bom_zero_prices",
    "cable_takeoff_plan_derived_zero_prices",
    "zero_prices_enforced",
})
SAFE_HIDDEN_BRIEF_STYLE_RE = re.compile(r"^\s*display\s*:\s*none(?:\s*!important)?\s*;?\s*$", re.IGNORECASE)
STYLE_TAG_RE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.IGNORECASE | re.DOTALL)
UNCLOSED_STYLE_TAG_RE = re.compile(r"<style\b", re.IGNORECASE)
MARKDOWN_FENCE_LINE_RE = re.compile(r"^(?:[ \t>]|(?:[-*+]|\d+[.)])[ \t])*(`{3,}|~{3,})")
WAGE_LEAK_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:/\s*hr\b|/\s*hour\b|\bper\s+hour\b)"
    r"|\bhourly_rate\b|\bbillable_hours\b|\bamount_owed\b|\bspeer\s+timesheet\b"
    r"|\bbank_confirmed_paid\b|\bnotes_reported_paid\b|\bsalary\b|\bwages?\b"
    r"|\bhourly_shift\b|\bdraw_or_advance\b|\blump_sum_fee\b"
    r"|\bmaterial_reimbursement\b|\bowner_sweat_equity\b)",
    re.IGNORECASE,
)
PAYMENT_CONFIRM_LEAK_RE = re.compile(
    r"(?:\bzelle\b|\bvenmo\b|\bach\s+trace\b|\bwire\s+confirmation\b|\bcheck\s*#\s*\d+|\bcard-\d+\b)",
    re.IGNORECASE,
)
RETIRED_SUBPANEL_RE = re.compile(r"\bD04\b")
PRIVATE_DRIVE_IDS_RE = re.compile(
    r"(?:DRIVE_FILE_ID|PRIVATE_PAYROLL_LEDGER_ID)"
)
PAID_CONFLICT_TITLE_RE = re.compile(r"\bpaid\b", re.IGNORECASE)
INTENDED_PAYMENT_BODY_RE = re.compile(
    r"\b(?:intend(?:ed)?|will\s+send|will\s+pay|to\s+be\s+paid|pending\s+check|not\s+yet\s+sent|tomorrow)\b",
    re.IGNORECASE,
)
_THICKNESS_ONLY_NOT_ASSESSED = ("material_identity", "other_material_requirements",
                                "assembly_suitability", "policy_source_verification")

FORBIDDEN_PUBLIC_KEYS = frozenset({
    "unit_price", "price", "cost", "line_total", "total_cost", "tax_and_delivery",
    "payment_method", "order_or_receipt_id", "private_folder_id", "refund_amount",
    "expected_refund_amount", "actual_refund_amount", "hourly_rate", "billable_hours",
    "recorded_hours", "paid_amount", "agreed_amount", "reimbursement_amount",
    "amount_owed", "worker", "salary", "wage", "contract_total",
    "base_contract_amount", "retention_pct", "retention_held", "milestone_id",
})


class PublicFirewallViolation(ValueError):
    """Raised when public crew output contains '$', wages, payment confirmations, or Private IDs."""


def _reject_duplicate_json_keys(pairs: Sequence[Tuple[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(
                f"Duplicate JSON key {k!r} detected; use 'property_unit' for apartment unit and 'uom' for quantity unit"
            )
        out[k] = v
    return out


def _reject_json_nan_inf(token: str) -> Any:
    raise ValueError(f"Non-finite JSON constant {token!r} is forbidden")


def _parse_finite_json_float(num_str: str) -> float:
    val = float(num_str)
    if not math.isfinite(val):
        raise ValueError(f"JSON numeric overflow / non-finite float {num_str!r} is forbidden")
    return val


def parse_json_strict(raw_text: str) -> Any:
    """Parse JSON while rejecting duplicate keys, NaN/Infinity constants, and float overflow (1e309)."""
    return json.loads(
        raw_text,
        object_pairs_hook=_reject_duplicate_json_keys,
        parse_constant=_reject_json_nan_inf,
        parse_float=_parse_finite_json_float,
    )


def _is_unknown_token(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, str) and val.strip().lower() in UNKNOWN_TOKENS:
        return True
    return False


def _finite_float(val: Any, field_name: str) -> float:
    if isinstance(val, bool) or val is None:
        raise ValueError(f"{field_name} must be a finite number (got {val!r})")
    if isinstance(val, str) and _is_unknown_token(val):
        raise ValueError(f"{field_name} cannot be unknown/blank (got {val!r})")
    try:
        f = float(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be numeric (got {val!r})") from exc
    if not math.isfinite(f):
        raise ValueError(f"{field_name} must be finite (got {val!r})")
    return f


def _dec(val: Any, default: Optional[Decimal] = Decimal("0.00")) -> Optional[Decimal]:
    """Parse finite exact Decimal from string/int/float; returns default on None/unknown."""
    if isinstance(val, bool):
        raise ValueError(f"Boolean {val!r} is not a valid numeric value")
    if _is_unknown_token(val):
        return default
    if isinstance(val, Decimal):
        if not val.is_finite():
            raise ValueError(f"Non-finite Decimal value {val!r} is forbidden")
        return val
    if isinstance(val, float) and not math.isfinite(val):
        raise ValueError(f"Non-finite float value {val!r} is forbidden")
    s = str(val).strip()
    try:
        d = Decimal(s)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid numeric value {val!r}") from exc
    if not d.is_finite():
        raise ValueError(f"Non-finite numeric value {val!r} is forbidden")
    return d


def _q2(val: Decimal) -> Decimal:
    return val.quantize(CENTS, rounding=ROUND_HALF_UP)


def _f2(val: Decimal) -> float:
    return float(_q2(val))


def _valid_ymd(y: int, m: int, d: int) -> bool:
    if y < 1900 or y > 2100:
        return False
    try:
        date(y, m, d)
        return True
    except ValueError:
        return False


def _is_valid_single_calendar_span(s: str) -> bool:
    if not s or _is_unknown_token(s) or UNKNOWN_WORD_IN_PERIOD_RE.search(s):
        return False

    m_iso = ISO_PERIOD_RE.match(s)
    if m_iso:
        y1, m1, d1, y2, m2, d2 = m_iso.groups()
        if not _valid_ymd(int(y1), int(m1), int(d1)):
            return False
        if y2 is not None:
            if not _valid_ymd(int(y2), int(m2), int(d2)):
                return False
            if date(int(y2), int(m2), int(d2)) < date(int(y1), int(m1), int(d1)):
                return False
        return True

    m_sl = SLASH_PERIOD_RE.match(s)
    if m_sl:
        mo1, d1, y1, mo2, d2, y2 = m_sl.groups()
        if not _valid_ymd(int(y1), int(mo1), int(d1)):
            return False
        if y2 is not None:
            if not _valid_ymd(int(y2), int(mo2), int(d2)):
                return False
            if date(int(y2), int(mo2), int(d2)) < date(int(y1), int(mo1), int(d1)):
                return False
        return True

    m_same = MONTH_SAME_RANGE_RE.match(s)
    if m_same:
        mon_s, d1_s, d2_s, y_s = m_same.groups()
        mo = MONTH_NAME_TO_INT.get(mon_s.lower())
        if mo is None or not _valid_ymd(int(y_s), mo, int(d1_s)):
            return False
        if d2_s is not None:
            if not _valid_ymd(int(y_s), mo, int(d2_s)) or int(d2_s) < int(d1_s):
                return False
        return True

    m_cross = MONTH_CROSS_RANGE_RE.match(s)
    if m_cross:
        mon1_s, d1_s, y1_opt, mon2_s, d2_s, y2_s = m_cross.groups()
        mo1 = MONTH_NAME_TO_INT.get(mon1_s.lower())
        mo2 = MONTH_NAME_TO_INT.get(mon2_s.lower())
        y2_i = int(y2_s)
        y1_i = int(y1_opt) if y1_opt is not None else y2_i
        if mo1 is None or mo2 is None:
            return False
        if not (_valid_ymd(y1_i, mo1, int(d1_s)) and _valid_ymd(y2_i, mo2, int(d2_s))):
            return False
        return date(y2_i, mo2, int(d2_s)) >= date(y1_i, mo1, int(d1_s))

    return False


def _is_valid_calendar_period(period_str: str) -> bool:
    s = " ".join(period_str.strip().split())
    if not s or _is_unknown_token(s) or UNKNOWN_WORD_IN_PERIOD_RE.search(s):
        return False

    if _is_valid_single_calendar_span(s):
        return True

    # First check explicit conjunctions where each clause already carries its own year (e.g. "Dec 30, 2025 & Jan 2, 2026")
    conj_parts = [p.strip() for p in re.split(r"\s*(?:&|\band\b|\+|;)\s*", s) if p.strip()]
    if len(conj_parts) >= 2 and all(_is_valid_single_calendar_span(part) for part in conj_parts):
        return True

    # Support discontinuous verified date spans sharing a trailing year:
    # e.g. "2026-11-14, 2026-11-16", "Nov 14-16 & Nov 19, 2026", "Nov 14, 16 & 19, 2026"
    m_trailing_year = re.match(r"^(.+?),\s*(\d{4})$", s)
    if m_trailing_year and re.search(r"[A-Za-z]", m_trailing_year.group(1)):
        body, year_str = m_trailing_year.groups()
        raw_parts = [p.strip() for p in re.split(r"\s*(?:,|&|\band\b|\+|;)\s*", body) if p.strip()]
        if len(raw_parts) < 2:
            return False
        current_month: Optional[str] = None
        for part in raw_parts:
            m_lead_mon = re.match(r"^([A-Za-z]+)\.?\s+(.+)$", part)
            if m_lead_mon:
                current_month = m_lead_mon.group(1)
                candidate = f"{part}, {year_str}"
            elif current_month and DAY_ONLY_SPAN_RE.match(part):
                candidate = f"{current_month} {part}, {year_str}"
            else:
                candidate = f"{part}, {year_str}"
            if not _is_valid_single_calendar_span(candidate):
                return False
        return True

    raw_full_parts = [p.strip() for p in re.split(r"\s*(?:,|&|\band\b|\+|;)\s*", s) if p.strip()]
    if len(raw_full_parts) >= 2:
        return all(_is_valid_single_calendar_span(part) for part in raw_full_parts)

    return False


def _get_property_unit(row: Mapping[str, Any]) -> str:
    """Extract apartment/building unit ('the project', 'Common Area') without colliding with measurement 'uom'."""
    if "property_unit" in row:
        return str(row.get("property_unit") or "").strip()
    raw_u = str(row.get("unit") or "").strip()
    if raw_u and raw_u.lower() not in KNOWN_UOMS:
        return raw_u
    return ""


def _get_uom(row: Mapping[str, Any], default: str = "ea") -> str:
    """Extract physical measurement unit ('box', 'sheet', 'ft', 'ea') cleanly."""
    for k in ("uom", "qty_unit"):
        if k in row and str(row.get(k) or "").strip():
            raw = str(row[k]).strip().lower()
            return UOM_CANONICAL_MAP.get(raw, raw)
    if "unit" in row:
        raw_u = str(row.get("unit") or "").strip()
        if raw_u and ("property_unit" in row or raw_u.lower() in KNOWN_UOMS or "property_address" not in row):
            low = raw_u.lower()
            return UOM_CANONICAL_MAP.get(low, low)
    return UOM_CANONICAL_MAP.get(default.lower(), default.lower())


def _normalize_stock_state(raw: Any) -> str:
    s = str(raw or "unknown").strip().lower()
    s = STOCK_STATE_ALIASES.get(s, s)
    if s not in ALLOWED_STOCK_STATES:
        raise ValueError(f"Invalid stock_state {raw!r}; expected {sorted(ALLOWED_STOCK_STATES)}")
    return s


def _normalize_tax_category(raw: Any, *, row_label: str = "entry") -> str:
    s = str(raw or "").strip()
    s = TAX_CATEGORY_ALIASES.get(s, s)
    if s not in CANONICAL_TAX_CATEGORIES:
        raise ValueError(
            f"{row_label} has invalid tax_category {raw!r}; expected {list(CANONICAL_TAX_CATEGORIES)}"
        )
    return s


def _normalize_payment_status(raw: Any) -> str:
    s = str(raw or "").strip().lower()
    if s not in PAYMENT_STATUS_MAP:
        raise ValueError(f"Invalid payment_status {raw!r}; expected {sorted(set(PAYMENT_STATUS_MAP.values()))}")
    return PAYMENT_STATUS_MAP[s]


def _property_unit_bucket(
    prop_raw: Any,
    unit_raw: Any,
    *,
    entry_id: str,
    kind: str,
    amount: Decimal,
    unassigned_out: List[Dict[str, Any]],
) -> str:
    prop = str(prop_raw or "").strip()
    unit = str(unit_raw or "").strip()
    if not prop or prop.lower() in {"mixed", "mixed / unassigned", "unassigned", "unknown", "tbd"}:
        unassigned_out.append({
            "id": entry_id,
            "kind": kind,
            "reason": "missing_or_mixed_property_address",
            "amount": _f2(amount),
        })
        return "Mixed / Unassigned"
    if not unit or unit.lower() in {"mixed", "unassigned", "unknown", "unverified", "tbd"}:
        unassigned_out.append({
            "id": entry_id,
            "kind": kind,
            "property_address": prop,
            "reason": "missing_or_unverified_unit_split",
            "amount": _f2(amount),
        })
        return f"{prop} (unit unverified — needs split)"
    return f"{prop} — {unit}"


# ---------------------------------------------------------------------------
# Pillar 2: Deterministic 1D / 2D / 3D Takeoff Engine (Zero LLM Mental Math)
# ---------------------------------------------------------------------------


def compute_1d_stick_yield(
    *,
    stock_length_in: float,
    cuts: Sequence[Mapping[str, Any]],
    kerf_in: float = 0.125,
    end_trim_allowance_in: float = 0.0,
    min_reusable_offcut_in: float = 12.0,
) -> Dict[str, Any]:
    """Deterministic First-Fit-Decreasing (FFD) heuristic for 1D stick cut yield & offcuts."""
    stock_len = _finite_float(stock_length_in, "stock_length_in")
    kerf = _finite_float(kerf_in, "kerf_in")
    end_trim = _finite_float(end_trim_allowance_in, "end_trim_allowance_in")
    min_offcut = _finite_float(min_reusable_offcut_in, "min_reusable_offcut_in")

    if stock_len <= 0:
        raise ValueError(f"stock_length_in must be > 0 (got {stock_len})")
    if kerf < 0:
        raise ValueError(f"kerf_in must be >= 0 (got {kerf})")
    if end_trim < 0 or end_trim >= stock_len:
        raise ValueError(f"Invalid end_trim_allowance_in={end_trim} for stock={stock_len}")
    if min_offcut < 0:
        raise ValueError(f"min_reusable_offcut_in must be >= 0 (got {min_offcut})")

    usable_stock_in = stock_len - end_trim
    expanded: List[Tuple[float, str]] = []
    for item in cuts:
        label = str(item.get("label") or "cut")
        raw_len = _finite_float(item.get("length_in"), f"cut[{label!r}].length_in")
        miter_allow = _finite_float(item.get("miter_allowance_in", 0.0), f"cut[{label!r}].miter_allowance_in")
        qty_raw = item.get("qty", 1)
        if isinstance(qty_raw, bool):
            raise ValueError(f"Invalid boolean qty on cut {label!r}")
        qty = int(_finite_float(qty_raw, f"cut[{label!r}].qty"))
        eff_len = raw_len + miter_allow
        if eff_len <= 0 or qty < 0:
            raise ValueError(f"Invalid cut {label!r}: length={eff_len}, qty={qty}")
        if eff_len > usable_stock_in + 1e-9:
            raise ValueError(
                f"Cut {label!r} ({eff_len:.3f} in) exceeds usable stock length ({usable_stock_in:.3f} in)"
            )
        for _ in range(qty):
            expanded.append((eff_len, label))

    expanded.sort(key=lambda x: x[0], reverse=True)
    sticks: List[Dict[str, Any]] = []
    for length_in, label in expanded:
        placed = False
        for st in sticks:
            needed = length_in + (kerf if st["cuts"] else 0.0)
            if st["remaining_in"] + 1e-9 >= needed:
                st["cuts"].append({"label": label, "length_in": round(length_in, 4)})
                st["used_in"] = round(st["used_in"] + needed, 4)
                raw_rem = max(0.0, usable_stock_in - st["used_in"])
                st["remaining_in"] = round(raw_rem, 4)
                st["physical_offcut_in"] = round(max(0.0, raw_rem - kerf), 4) if raw_rem > 1e-9 else 0.0
                placed = True
                break
        if not placed:
            raw_rem = max(0.0, usable_stock_in - length_in)
            sticks.append({
                "stick_index": len(sticks) + 1,
                "cuts": [{"label": label, "length_in": round(length_in, 4)}],
                "used_in": round(length_in, 4),
                "remaining_in": round(raw_rem, 4),
                "physical_offcut_in": round(max(0.0, raw_rem - kerf), 4) if raw_rem > 1e-9 else 0.0,
            })

    reusable = sorted(
        [st["physical_offcut_in"] for st in sticks if st["physical_offcut_in"] + 1e-9 >= min_offcut],
        reverse=True,
    )
    total_stock_in = len(sticks) * stock_len
    net_cut_in = sum(c[0] for c in expanded)
    waste_pct = (
        round(((total_stock_in - net_cut_in) / total_stock_in * 100.0), 2) if total_stock_in else 0.0
    )

    return {
        "algorithm": "first_fit_decreasing_heuristic",
        "stock_length_in": stock_len,
        "usable_stock_length_in": round(usable_stock_in, 4),
        "kerf_in": kerf,
        "end_trim_allowance_in": end_trim,
        "total_pieces": len(expanded),
        "sticks_needed": len(sticks),
        "net_linear_ft": round(net_cut_in / 12.0, 2),
        "gross_linear_ft": round(total_stock_in / 12.0, 2),
        "effective_waste_pct": waste_pct,
        "reusable_offcuts_in": reusable,
        "stick_cut_map": sticks,
    }


def compute_2d_surface_takeoff(
    *,
    surfaces: Sequence[Mapping[str, Any]],
    openings: Sequence[Mapping[str, Any]] = (),
    waste_pct: float = 10.0,
    unit_coverage_sqft: float = 32.0,
    unit_name: str = "unit",
    material_spec: str = "",
) -> Dict[str, Any]:
    """Deterministic 2D tile/slab/drywall area & box/sheet rounding.

    Pure quantity arithmetic: any otherwise valid material input is computed, and no project material rule is
    inferred from its label. A selected-material thickness is compared by the caller (`assess_material_policy`) with
    explicit project/assembly scope and source/revision.
    """
    waste = _finite_float(waste_pct, "waste_pct")
    coverage = _finite_float(unit_coverage_sqft, "unit_coverage_sqft")
    if waste < 0 or coverage <= 0:
        raise ValueError("waste_pct must be >= 0 and unit_coverage_sqft must be > 0")

    def _area_sqft(row: Mapping[str, Any]) -> float:
        if "area_sqft" in row and row["area_sqft"] is not None:
            area = _finite_float(row["area_sqft"], "area_sqft")
            if area < 0:
                raise ValueError(f"area_sqft must be >= 0 (got {area})")
            return area
        w = _finite_float(row.get("width_in"), "width_in")
        h = _finite_float(row.get("height_in"), "height_in")
        if w < 0 or h < 0:
            raise ValueError(f"Surface dimensions must be >= 0 (got {w} x {h})")
        return (w * h) / 144.0

    gross_surface = sum(_area_sqft(s) for s in surfaces)
    deducted = sum(_area_sqft(o) for o in openings)
    net_sqft = max(0.0, gross_surface - deducted)
    with_waste_sqft = net_sqft * (1.0 + waste / 100.0)
    units_needed = (
        int(math.ceil(with_waste_sqft / coverage - 1e-9)) if with_waste_sqft > 0 else 0
    )

    return {
        "gross_surface_sqft": round(gross_surface, 2),
        "openings_deducted_sqft": round(deducted, 2),
        "net_sqft": round(net_sqft, 2),
        "waste_pct": waste,
        "gross_with_waste_sqft": round(with_waste_sqft, 2),
        "unit_coverage_sqft": coverage,
        "unit_name": unit_name,
        "units_needed": units_needed,
    }


def _explicit_thickness_in(value: Any) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) and value > 0 else None


def assess_material_policy(
    material_spec: str,
    *,
    scope: Optional[Mapping[str, Any]] = None,
    policy: Optional[Mapping[str, Any]] = None,
    material_thickness_in: Any = None,
) -> Dict[str, Any]:
    """Caller-boundary THICKNESS-ONLY check of a takeoff material against a selected-material policy.

    Applies only when the caller states the takeoff `scope` (project + assembly) and the policy names the same
    project + assembly with `selected_material`, `source` and `revision`; anything missing or out of scope is
    `unassessed` (never a PASS and never a blanket rule). Only the explicit positive finite numbers
    `material_thickness_in` and policy `selected_thickness_in` are compared; material labels are kept verbatim as
    metadata and no thickness is ever derived from them. A missing or invalid number is `unassessed`. The result is
    `thickness_match` / `thickness_mismatch` only: material identity, other requirements, assembly suitability and
    the caller-supplied source/revision are NOT assessed (`not_assessed`), and no result approves a material,
    assembly or construction step.
    """
    out: Dict[str, Any] = {"state": "unassessed", "assessment_scope": "thickness_only",
                           "not_assessed": list(_THICKNESS_ONLY_NOT_ASSESSED),
                           "material_spec": material_spec or "",
                           "scope": dict(scope) if isinstance(scope, Mapping) else None,
                           "policy": dict(policy) if isinstance(policy, Mapping) else None}
    if not isinstance(policy, Mapping):
        out["reason"] = "no selected material policy supplied by the caller"
        return out
    if not isinstance(scope, Mapping) or not str(scope.get("project") or "").strip() or not str(scope.get("assembly") or "").strip():
        out["reason"] = "takeoff scope (project + assembly) not stated by the caller"
        return out
    missing = [k for k in ("project", "assembly", "selected_material", "source", "revision") if not str(policy.get(k) or "").strip()]
    if missing:
        out["reason"] = "selected material policy lacks " + ", ".join(missing) + " (needs explicit scope and source/revision)"
        return out
    same = all(str(scope[k]).strip().lower() == str(policy[k]).strip().lower() for k in ("project", "assembly"))
    if not same:
        out["reason"] = (f"policy for {policy['project']}/{policy['assembly']} is not applicable to "
                         f"{scope['project']}/{scope['assembly']}")
        return out
    out["basis"] = "explicit thickness"
    sides: Dict[str, float] = {}
    for side, field, raw in (("material", "material_thickness_in", material_thickness_in),
                             ("selected", "selected_thickness_in", policy.get("selected_thickness_in"))):
        value = _explicit_thickness_in(raw)
        if value is None:
            out["reason"] = (f"{field} is {'missing' if raw is None else 'not a positive finite number of inches'}; "
                             "thickness is compared only from explicit numbers, never from a material label")
            return out
        sides[side] = value
    out["thickness_in"] = sides
    limits = "material identity, other requirements and assembly suitability are not assessed"
    if abs(sides["material"] - sides["selected"]) < 1e-9:
        out["state"] = "thickness_match"
        out["reason"] = f"thickness only: matches the selected {policy['selected_material']!s}; {limits}"
    else:
        out["state"] = "thickness_mismatch"
        out["reason"] = (f"thickness only: {material_spec!s} differs from the selected {policy['selected_material']!s} "
                         f"({policy['source']}, {policy['revision']}, caller-supplied); {limits}")
    return out


def compute_orthogonal_run_footage(
    *,
    waypoints_in: Sequence[Sequence[float]],
    panel_tail_in: float = 36.0,
    box_tail_in: float = 10.0,
    intermediate_boxes: int = 0,
    slack_pct: float = 10.0,
    allow_3d_jog: bool = False,
) -> Dict[str, Any]:
    """Compute orthogonal stud-bore / joist-bay cable or pipe cut length (`|dx|+|dy|+|dz|`)."""
    if len(waypoints_in) < 2:
        raise ValueError("waypoints_in requires at least 2 (x, y, z) coordinates")
    p_tail = _finite_float(panel_tail_in, "panel_tail_in")
    b_tail = _finite_float(box_tail_in, "box_tail_in")
    slack = _finite_float(slack_pct, "slack_pct")
    inter_boxes = int(_finite_float(intermediate_boxes, "intermediate_boxes"))
    if p_tail < 0 or b_tail < 0 or slack < 0 or inter_boxes < 0:
        raise ValueError("Tail allowances, intermediate_boxes, and slack_pct must be >= 0")

    path_in = 0.0
    for idx in range(1, len(waypoints_in)):
        p0 = waypoints_in[idx - 1]
        p1 = waypoints_in[idx]
        if len(p0) != 3 or len(p1) != 3:
            raise ValueError(f"Waypoint #{idx} must have 3 coordinates (x_in, y_in, z_in)")
        x0 = _finite_float(p0[0], f"waypoints_in[{idx - 1}][0]")
        y0 = _finite_float(p0[1], f"waypoints_in[{idx - 1}][1]")
        z0 = _finite_float(p0[2], f"waypoints_in[{idx - 1}][2]")
        x1 = _finite_float(p1[0], f"waypoints_in[{idx}][0]")
        y1 = _finite_float(p1[1], f"waypoints_in[{idx}][1]")
        z1 = _finite_float(p1[2], f"waypoints_in[{idx}][2]")
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        dz = abs(z1 - z0)
        non_zero_axes = sum(1 for d in (dx, dy, dz) if d > 0.6)
        if non_zero_axes > 1 and not allow_3d_jog:
            raise ValueError(
                f"Segment #{idx} moves diagonally across {non_zero_axes} axes "
                f"(dx={dx:.2f}, dy={dy:.2f}, dz={dz:.2f}); specify explicit stud-bore / joist-bay corners"
            )
        path_in += dx + dy + dz

    tails_in = p_tail + b_tail * (1 + 2 * inter_boxes)
    subtotal_ft = (path_in + tails_in) / 12.0
    with_slack_ft = subtotal_ft * (1.0 + slack / 100.0)
    return {
        "orthogonal_path_in": round(path_in, 2),
        "tails_allowance_in": round(tails_in, 2),
        "subtotal_ft": round(subtotal_ft, 2),
        "slack_pct": slack,
        "cut_length_ft": int(math.ceil(with_slack_ft - 1e-9)) if with_slack_ft > 0 else 0,
    }


# ---------------------------------------------------------------------------
# Pillar 1C: 5-State Physical Stock & Return-By Deadline Reconciliation
# ---------------------------------------------------------------------------


def _parse_iso_date(val: str) -> date:
    if not isinstance(val, str):
        raise ValueError(f"ISO date must be a string (got {val!r})")
    clean = val.strip()
    m = STRICT_ISO_DATE_OR_TS_RE.match(clean)
    if not m:
        raise ValueError(f"Invalid ISO date format {val!r}; expected YYYY-MM-DD")
    y_s, mo_s, d_s, hh_s, mm_s, ss_s = m.groups()
    if hh_s is not None and not (0 <= int(hh_s) <= 23 and 0 <= int(mm_s) <= 59 and 0 <= int(ss_s) <= 59):
        raise ValueError(f"Invalid ISO timestamp {val!r}")
    return date(int(y_s), int(mo_s), int(d_s))


def reconcile_inventory_and_returns(
    *,
    ledger: Sequence[Mapping[str, Any]],
    requirements: Sequence[Mapping[str, Any]],
    as_of_date: Optional[str] = None,
) -> Dict[str, Any]:
    """Reconcile 5-state cross-room stock pools with lot isolation, strict UOM parity, and returns."""
    ref_day = _parse_iso_date(as_of_date) if as_of_date else date.today()

    verified_by_key_lot: Dict[str, Dict[str, float]] = {}
    installed_by_key_lot: Dict[str, Dict[str, float]] = {}
    purchased_by_key: Dict[str, float] = {}
    ledger_uoms_by_key: Dict[str, Set[str]] = {}
    unknown_keys: Set[str] = set()
    return_alerts: List[Dict[str, Any]] = []

    for row in ledger:
        state = _normalize_stock_state(row.get("stock_state"))
        key = str(row.get("shared_pool") or row.get("sku") or row.get("item_id") or "").strip()
        lot_id = str(row.get("lot_id") or "__default_pool__").strip()
        qty_raw = row.get("qty")

        pack_size_dec = _dec(row.get("pack_size"), None)
        pack_mult = float(pack_size_dec) if pack_size_dec is not None else 1.0
        if pack_mult <= 0:
            raise ValueError(f"pack_size must be > 0 for {key!r}")

        has_explicit_uom = any(k in row and str(row.get(k) or "").strip() for k in ("uom", "qty_unit", "pack_uom")) or (
            "unit" in row and ("property_unit" in row or str(row.get("unit") or "").strip().lower() in KNOWN_UOMS or "property_address" not in row)
        )
        if has_explicit_uom and key and state != "return_pending":
            eff_uom_raw = str(row.get("pack_uom") or "").strip()
            eff_uom = UOM_CANONICAL_MAP.get(eff_uom_raw.lower(), eff_uom_raw.lower()) if eff_uom_raw else _get_uom(row)
            if eff_uom:
                ledger_uoms_by_key.setdefault(key, set()).add(eff_uom)

        if state == "unknown" or _is_unknown_token(qty_raw):
            if key and state != "return_pending":
                unknown_keys.add(key)
        elif key:
            q_dec = _dec(qty_raw, None)
            if q_dec is None or q_dec < Decimal("0"):
                raise ValueError(f"Invalid inventory qty {qty_raw!r} for {key!r}")
            q_val = float(q_dec) * pack_mult
            if state in {"verified_on_site", "surplus_reusable"}:
                lot_map = verified_by_key_lot.setdefault(key, {})
                lot_map[lot_id] = lot_map.get(lot_id, 0.0) + q_val
            elif state == "installed_in_room":
                lot_map = installed_by_key_lot.setdefault(key, {})
                lot_map[lot_id] = lot_map.get(lot_id, 0.0) + q_val
            elif state == "purchased":
                purchased_by_key[key] = purchased_by_key.get(key, 0.0) + q_val

        ret_date_str = str(row.get("return_by_date") or "").strip()
        if state == "return_pending" or ret_date_str:
            days_left: Optional[int] = None
            if not ret_date_str or _is_unknown_token(ret_date_str):
                urgency = "MISSING_DEADLINE"
                ret_date_clean: Optional[str] = None
            else:
                ret_date_clean = ret_date_str
                days_left = (_parse_iso_date(ret_date_str) - ref_day).days
                if days_left < 0:
                    urgency = "OVERDUE"
                elif days_left <= 7:
                    urgency = "URGENT_7D"
                elif days_left <= 14:
                    urgency = "UPCOMING_14D"
                else:
                    urgency = "TRACKED"
            return_alerts.append({
                "sku": str(row.get("sku") or ""),
                "item": str(row.get("item") or ""),
                "room": str(row.get("room") or "general"),
                "qty": qty_raw,
                "return_by_date": ret_date_clean,
                "days_remaining": days_left,
                "urgency": urgency,
                "refund_status": str(row.get("refund_status") or "pending_return"),
            })

    grouped_reqs: Dict[str, Dict[str, Any]] = {}
    for req in requirements:
        k = str(req["pool_or_sku"]).strip()
        req_uom = _get_uom(req, default="ea")
        if k in ledger_uoms_by_key:
            seen_uoms = ledger_uoms_by_key[k]
            # Every contributing ledger row for key k MUST match req_uom (never mix roll + ft!)
            if seen_uoms != {req_uom}:
                raise ValueError(
                    f"Measurement unit mismatch for {k!r}: ledger has {sorted(seen_uoms)} vs requirement {req_uom!r} "
                    "(specify pack_size + pack_uom on roll/pack rows so all contributing rows match)"
                )
        g = grouped_reqs.setdefault(k, {"total_required": 0.0, "unit": req_uom, "rooms": []})
        if g["unit"] != req_uom:
            raise ValueError(f"Conflicting requirement units for {k!r}: {g['unit']!r} vs {req_uom!r}")
        raw_q_req = req.get("qty_required")
        if _is_unknown_token(raw_q_req):
            raise ValueError(f"qty_required for {k!r} cannot be missing or 'unknown'")
        q_req_dec = _dec(raw_q_req, None)
        if q_req_dec is None or q_req_dec < Decimal("0"):
            raise ValueError(f"qty_required must be finite and >= 0 for {k!r}")
        q_req = float(q_req_dec)
        g["total_required"] += q_req
        g["rooms"].append({"room": str(req.get("room") or "general"), "qty_required": q_req})

    reconciled: Dict[str, Any] = {}
    for k, g in grouped_reqs.items():
        req_total = g["total_required"]
        v_lots = verified_by_key_lot.get(k, {})
        i_lots = installed_by_key_lot.get(k, {})
        named_lots = (set(v_lots.keys()) | set(i_lots.keys())) - {"__default_pool__"}
        net_named = sum(
            max(0.0, v_lots.get(lid, 0.0) - i_lots.get(lid, 0.0)) for lid in named_lots
        )
        v_default = v_lots.get("__default_pool__", 0.0)
        i_default = i_lots.get("__default_pool__", 0.0)
        if v_default >= i_default:
            net_verified_on_site = net_named + (v_default - i_default)
        else:
            # Un-lotted installed_in_room consumption draws down available on-site stock across general/named lots
            net_verified_on_site = max(0.0, net_named - (i_default - v_default))
        total_installed = sum(i_lots.values())
        incoming_purchased = purchased_by_key.get(k, 0.0)
        total_covered = net_verified_on_site + incoming_purchased
        has_unknown = k in unknown_keys

        if has_unknown and total_covered == 0.0 and req_total > 0:
            reconciled[k] = {
                "total_required": req_total,
                "unit": g["unit"],
                "verified_on_site_qty": 0.0,
                "incoming_purchased_qty": 0.0,
                "installed_in_room_qty": round(total_installed, 2),
                "usable_stock_counted": None,
                "net_to_buy": int(math.ceil(req_total - 1e-9)),
                "unallocated_surplus": 0.0,
                "verify_stock_first": True,
                "incoming_verify_on_arrival": False,
                "public_status": "verify_stock",
                "rooms": g["rooms"],
            }
        else:
            net_buy = max(0.0, req_total - total_covered)
            surplus = max(0.0, total_covered - req_total)
            # Invariant: verify_stock_first == True iff public_status == "verify_stock"
            # (either uncounted unknown stock exists below on-site requirement, OR incoming purchased covers 100% of requirement awaiting arrival count)
            verify_first = (has_unknown and net_verified_on_site < req_total) or (
                net_buy <= 0 and net_verified_on_site < req_total
            )
            if verify_first:
                pub_status = "verify_stock"
            elif net_buy <= 0:
                pub_status = "on_site"
            else:
                pub_status = "to_buy"

            reconciled[k] = {
                "total_required": req_total,
                "unit": g["unit"],
                "verified_on_site_qty": round(net_verified_on_site, 2),
                "incoming_purchased_qty": round(incoming_purchased, 2),
                "installed_in_room_qty": round(total_installed, 2),
                "usable_stock_counted": round(total_covered, 2),
                "net_to_buy": int(math.ceil(net_buy - 1e-9)) if net_buy > 0 else 0,
                "unallocated_surplus": round(surplus, 2),
                "verify_stock_first": verify_first,
                "incoming_verify_on_arrival": incoming_purchased > 0,
                "public_status": pub_status,
                "rooms": g["rooms"],
            }

    return {
        "as_of_date": ref_day.isoformat(),
        "reconciled_requirements": reconciled,
        "return_alerts": return_alerts,
    }


# ---------------------------------------------------------------------------
# Pillar 1A: Payroll Payment Memo Validator & Formatter (@payroll Nov 29 Rule)
# ---------------------------------------------------------------------------


def format_and_validate_payment_memo(
    *,
    payee: str,
    service_period: str,
    property_splits: Sequence[Mapping[str, Any]],
    work_description: str,
    transfer_date: str = "",
    max_chars: int = 140,
) -> Dict[str, Any]:
    """Validate & format property-tagged payment memos per the project owner's Nov 29, 2026 rule."""
    errors: List[str] = []
    payee_clean = str(payee or "").strip()
    period_clean = str(service_period or "").strip()
    transfer_clean = str(transfer_date or "").strip()
    desc_clean = " ".join(str(work_description or "").strip().split())

    if _is_unknown_token(payee_clean):
        errors.append("payee is required")
    if not _is_valid_calendar_period(period_clean):
        errors.append("service_period must contain verified calendar service dates (never 'unknown' or undated text)")
    if transfer_clean and period_clean == transfer_clean:
        errors.append("service_period matches transfer_date; must specify actual work service dates")
    if not property_splits:
        errors.append("at least one verified property_address split is required")

    is_multi = len(property_splits) > 1
    split_parts: List[str] = []
    compact_split_parts: List[str] = []
    single_hours_suffix = ""

    for idx, sp in enumerate(property_splits):
        prop = str(sp.get("property_address") or "").strip()
        unit = _get_property_unit(sp)
        hrs = str(sp.get("hours") or "").strip()
        amt = str(sp.get("amount") or "").strip()
        is_lump = bool(sp.get("lump_sum", False)) or hrs.lower() == "lump sum"

        if _is_unknown_token(prop):
            errors.append(f"split[{idx}] missing verified property_address (never guess or omit property)")
            continue

        if not is_lump:
            if _is_unknown_token(hrs):
                errors.append(f"split[{idx}] ({prop}) missing verified hours or lump_sum=True")
            else:
                try:
                    hrs_dec = _dec(hrs, None)
                    if hrs_dec is None or hrs_dec <= Decimal("0"):
                        errors.append(f"split[{idx}] ({prop}) hours must be finite and > 0 (got {hrs!r})")
                except ValueError:
                    errors.append(f"split[{idx}] ({prop}) hours is not a valid finite number ({hrs!r})")

        if is_multi:
            amt_num_str = amt.lstrip("$").strip()
            if _is_unknown_token(amt_num_str):
                errors.append(f"multi-property split[{idx}] ({prop}) requires a verified positive split amount")
            else:
                try:
                    amt_dec = _dec(amt_num_str, None)
                    if amt_dec is None or amt_dec <= Decimal("0"):
                        errors.append(f"multi-property split[{idx}] ({prop}) amount must be finite and > 0 (got {amt!r})")
                except ValueError:
                    errors.append(f"multi-property split[{idx}] ({prop}) amount is not a valid finite number ({amt!r})")

        addr_label = f"{prop}, {unit}" if unit else prop
        if not is_multi:
            split_parts.append(addr_label)
            compact_split_parts.append(addr_label)
            if is_lump:
                single_hours_suffix = "lump sum"
            elif hrs:
                single_hours_suffix = f"{hrs} hrs"
        else:
            hrs_lbl = "lump sum" if is_lump else (f"{hrs} hrs" if hrs else "")
            detail_bits = [b for b in (hrs_lbl, amt) if b]
            detail_str = f" ({', '.join(detail_bits)})" if detail_bits else ""
            split_parts.append(f"{addr_label}{detail_str}")

            compact_hrs = "LS" if is_lump else (f"{hrs}h" if hrs else "")
            compact_bits = [b for b in (compact_hrs, amt) if b]
            compact_str = f" ({' '.join(compact_bits)})" if compact_bits else ""
            compact_split_parts.append(f"{addr_label}{compact_str}")

    payee_low = payee_clean.lower()
    if len(payee_clean.split()) < 2:
        errors.append(
            f"Payee {payee_clean!r} is disallowed: provide full personal or legal payee name (no single-word partial names)"
        )
    prefix_service = "Property Services"
    sheet_title = f"{payee_clean} Timesheet"

    prop_segment = "; ".join(split_parts) if split_parts else "UNVERIFIED_PROPERTY"
    compact_prop_segment = "; ".join(compact_split_parts) if compact_split_parts else "UNVERIFIED_PROPERTY"
    head = f"{prefix_service} - {period_clean} - {prop_segment}"
    compact_head = f"{prefix_service} - {period_clean} - {compact_prop_segment}"
    tail = f" - {single_hours_suffix}" if single_hours_suffix else ""

    candidate = f"{head} - {desc_clean}{tail}" if desc_clean else f"{head}{tail}"

    if max_chars > 0 and len(candidate) > max_chars:
        active_head = head if (len(head) + len(tail) <= max_chars) else compact_head
        mandatory_len = len(active_head) + len(tail)
        if mandatory_len > max_chars:
            errors.append(
                f"Mandatory service_period + property_splits ({mandatory_len} chars) exceed max_chars={max_chars}; "
                "refusing to truncate property addresses or verified splits"
            )
            memo_out = f"{active_head}{tail}"
        else:
            avail_for_desc = max_chars - mandatory_len - 3
            if avail_for_desc >= 4 and desc_clean:
                short_desc = desc_clean[: avail_for_desc - 1].rstrip(" ,;-") + "…"
                memo_out = f"{active_head} - {short_desc}{tail}"
            else:
                memo_out = f"{active_head}{tail}"
    else:
        memo_out = candidate

    return {
        "ready_to_send": len(errors) == 0,
        "payee": payee_clean,
        "official_sheet_title": sheet_title,
        "service_period": period_clean,
        "memo": memo_out,
        "char_length": len(memo_out),
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Pillar 1: Unified Private Renovation Cost, Payroll, Subcontract & Tax Model
# ---------------------------------------------------------------------------


def _check_rebate_guard(
    *,
    entry_id: str,
    item_label: str,
    rebate_program: str,
    reservation_status: str,
    is_committed_or_paid: bool,
    out_flags: List[Dict[str, Any]],
) -> None:
    prog = rebate_program.strip()
    if prog.lower() in {"", "none", "false", "no", "not_applicable"}:
        return
    res_state = reservation_status.strip().lower() or "unclear_check_rules"
    if res_state == "reservation_approved":
        return
    risk = "EARLY_COMMIT_RISK" if is_committed_or_paid else "HOLD_UNTIL_RESERVATION_APPROVED"
    out_flags.append({
        "id": entry_id,
        "item": item_label,
        "rebate_program": prog,
        "rebate_reservation_status": res_state,
        "risk_level": risk,
    })


def _apply_cpa_and_common_split_guards(
    *,
    row: Mapping[str, Any],
    entry_id: str,
    item_label: str,
    stream_name: str,
    tax_cat: str,
    prop_unit_str: str,
    net_amount: Decimal,
    cpa_flags_out: List[Dict[str, Any]],
    unverified_splits_out: List[Dict[str, Any]],
    common_allocations_out: Dict[str, Decimal],
) -> None:
    """Apply CPA repair-in-remodel and common-area allocation guards uniformly across ALL streams."""
    is_remodel_unit = bool(row.get("is_active_gut_remodel_unit", prop_unit_str.lower() == "the project"))
    if tax_cat == "current_year_repair_maintenance" and is_remodel_unit:
        cpa_flags_out.append({
            "id": entry_id,
            "stream": stream_name,
            "item": item_label,
            "issue": "current_year_repair_on_active_gut_remodel_unit_check_irc_263a_plan_of_rehab",
            "amount": _f2(net_amount),
        })

    if tax_cat == "building_common_area_split":
        alloc_pct = _dec(row.get("allocation_pct"), None)
        if alloc_pct is not None and (alloc_pct <= Decimal("0") or alloc_pct > Decimal("100")):
            raise ValueError(
                f"{stream_name} {entry_id}: allocation_pct must be > 0 and <= 100 (got {alloc_pct})"
            )
        target_u = str(row.get("allocated_target_unit") or "").strip()
        if alloc_pct is None or _is_unknown_token(target_u):
            unverified_splits_out.append({
                "id": entry_id,
                "stream": stream_name,
                "item": item_label,
                "amount": _f2(net_amount),
                "reason": "missing_verified_unit_allocation_pct_or_target_unit",
            })
        else:
            allocated_amt = _q2(net_amount * alloc_pct / Decimal("100.0"))
            common_allocations_out[target_u] = _q2(
                common_allocations_out.get(target_u, Decimal("0.00")) + allocated_amt
            )


def _validate_settled_payment_amount(
    *,
    entry_id: str,
    stream: str,
    pay_status: str,
    paid_raw: Any,
    unknown_out: List[Dict[str, Any]],
    conflicts_out: List[Dict[str, Any]],
    already_conflicted: bool = False,
) -> Tuple[str, Decimal]:
    """Ensure paid statuses NEVER fabricate settlement and unsettled statuses NEVER hide partial paid_amount."""
    if pay_status not in {"bank_confirmed_paid", "notes_reported_paid", "payment_in_process"}:
        if not _is_unknown_token(paid_raw):
            parsed = _q2(_dec(paid_raw, Decimal("0.00")) or Decimal("0.00"))
            if parsed < Decimal("0.00"):
                raise ValueError(f"{stream} {entry_id}: negative paid_amount {paid_raw!r} is invalid")
            if parsed > Decimal("0.00"):
                if not already_conflicted:
                    conflicts_out.append({
                        "period_id": entry_id,
                        "id": entry_id,
                        "stream": stream,
                        "claimed_status": pay_status,
                        "paid_amount": _f2(parsed),
                        "reason": "non_zero_paid_amount_with_unsettled_or_owed_status",
                    })
                return "unverified", Decimal("0.00")
        return pay_status, Decimal("0.00")

    if _is_unknown_token(paid_raw):
        unknown_out.append({
            "id": entry_id,
            "stream": stream,
            "reason": f"{pay_status}_missing_or_unknown_paid_amount",
        })
        return "unverified", Decimal("0.00")

    paid_dec = _q2(_dec(paid_raw, Decimal("0.00")) or Decimal("0.00"))
    if paid_dec <= Decimal("0.00"):
        conflicts_out.append({
            "period_id": entry_id,
            "id": entry_id,
            "stream": stream,
            "claimed_status": pay_status,
            "paid_amount": _f2(paid_dec),
            "reason": "claimed_paid_status_with_zero_or_negative_paid_amount",
        })
        return "unverified", Decimal("0.00")

    return pay_status, paid_dec


def _flag_incomplete_row_payment_conflict(
    *,
    entry_id: str,
    stream: str,
    worker_or_vendor: str,
    pay_status: str,
    paid_raw: Any,
    conflicts_out: List[Dict[str, Any]],
) -> None:
    paid_dec = Decimal("0.00")
    if not _is_unknown_token(paid_raw):
        paid_dec = _q2(_dec(paid_raw, Decimal("0.00")) or Decimal("0.00"))
    if paid_dec > Decimal("0.00") or pay_status in {"bank_confirmed_paid", "notes_reported_paid", "payment_in_process"}:
        conflicts_out.append({
            "period_id": entry_id,
            "id": entry_id,
            "stream": stream,
            "worker_or_vendor": worker_or_vendor,
            "claimed_status": pay_status,
            "paid_amount": _f2(paid_dec),
            "reason": "paid_amount_or_paid_status_on_incomplete_unknown_entry",
        })


def summarize_unified_renovation_ledger(
    payload: Mapping[str, Any],
    *,
    as_of_date: Optional[str] = None,
) -> Dict[str, Any]:
    """Compute unified Private-only renovation accounting across Payroll, Subcontracts, and Materials."""
    payroll_rows = payload.get("payroll_entries") or []
    sub_contracts = payload.get("subcontractor_contracts") or []
    material_rows = payload.get("material_receipts") or []

    existing_receipt_ids: Set[str] = {
        str(mr.get("receipt_id") or mr.get("order_or_receipt_id") or "").strip()
        for mr in material_rows
        if str(mr.get("receipt_id") or mr.get("order_or_receipt_id") or "").strip()
    }

    by_tax: Dict[str, Decimal] = {k: Decimal("0.00") for k in CANONICAL_TAX_CATEGORIES}
    by_prop_unit: Dict[str, Decimal] = {}
    by_room: Dict[str, Decimal] = {}
    by_trade: Dict[str, Decimal] = {}
    common_allocations: Dict[str, Decimal] = {}

    unknown_entries: List[Dict[str, Any]] = []
    unassigned_entries: List[Dict[str, Any]] = []
    payment_conflicts: List[Dict[str, Any]] = []
    lien_permit_flags: List[Dict[str, Any]] = []
    rebate_flags: List[Dict[str, Any]] = []
    cpa_flags: List[Dict[str, Any]] = []
    unverified_common_splits: List[Dict[str, Any]] = []
    refunds_pending: List[Dict[str, Any]] = []

    # --- Stream A: Payroll & Crew Labor ---
    gross_earned_labor = Decimal("0.00")
    reimb_to_materials = Decimal("0.00")
    reimb_linked_deduped = Decimal("0.00")
    bank_paid_labor = Decimal("0.00")
    notes_paid_labor = Decimal("0.00")
    in_process_labor = Decimal("0.00")
    excluded_sweat_count = 0
    by_worker_prop: Dict[Tuple[str, str], Dict[str, Decimal]] = {}

    for idx, row in enumerate(payroll_rows):
        pid = str(row.get("period_id") or f"payroll_{idx}")
        worker = str(row.get("worker") or "Unidentified Worker").strip()
        kind = str(row.get("entry_kind") or "hourly_shift").strip().lower()
        if kind not in ALLOWED_PAYROLL_KINDS:
            raise ValueError(f"Payroll {pid}: invalid entry_kind {kind!r}")

        tax_cat = _normalize_tax_category(
            row.get("tax_category")
            or ("non_deductible_owner_sweat_equity" if kind == "owner_sweat_equity" else "capital_improvement_27_5yr"),
            row_label=f"Payroll {pid}",
        )
        pay_status = _normalize_payment_status(row.get("payment_status"))

        note_title = str(row.get("note_title") or "")
        note_body = str(row.get("note_body") or "")
        note_conflict_flagged = False
        if (
            (PAID_CONFLICT_TITLE_RE.search(note_title) is not None or pay_status in {"bank_confirmed_paid", "notes_reported_paid"})
            and INTENDED_PAYMENT_BODY_RE.search(note_body) is not None
        ):
            payment_conflicts.append({
                "period_id": pid,
                "id": pid,
                "worker": worker,
                "claimed_status": pay_status,
                "note_title": note_title,
                "note_body": note_body,
            })
            pay_status = "unverified"
            note_conflict_flagged = True

        if kind == "owner_sweat_equity":
            excluded_sweat_count += 1
            continue

        service_period = str(row.get("service_period") or "").strip()
        if not _is_valid_calendar_period(service_period):
            unknown_entries.append({
                "id": pid,
                "stream": "payroll",
                "worker": worker,
                "reason": "missing_or_unknown_service_period",
            })
            _flag_incomplete_row_payment_conflict(
                entry_id=pid,
                stream="payroll",
                worker_or_vendor=worker,
                pay_status=pay_status,
                paid_raw=row.get("paid_amount"),
                conflicts_out=payment_conflicts,
            )
            continue

        prop_unit_val = _get_property_unit(row)

        if kind == "draw_or_advance":
            # Draws require an explicit paid_amount (never substitute agreed_amount!)
            if "paid_amount" not in row or _is_unknown_token(row.get("paid_amount")):
                unknown_entries.append({
                    "id": pid,
                    "stream": "payroll",
                    "worker": worker,
                    "reason": "draw_missing_or_unknown_paid_amount",
                })
                continue
            eff_status, draw_amt = _validate_settled_payment_amount(
                entry_id=pid,
                stream="payroll",
                pay_status=pay_status,
                paid_raw=row.get("paid_amount"),
                unknown_out=unknown_entries,
                conflicts_out=payment_conflicts,
                already_conflicted=note_conflict_flagged,
            )
            prop_key = _property_unit_bucket(
                row.get("property_address"),
                prop_unit_val,
                entry_id=pid,
                kind="payroll:draw_or_advance",
                amount=draw_amt,
                unassigned_out=unassigned_entries,
            )
            wp_bucket = by_worker_prop.setdefault(
                (worker, prop_key),
                {
                    "earned_labor": Decimal("0.00"),
                    "draws_and_payments": Decimal("0.00"),
                    "reimbursements_total": Decimal("0.00"),
                    "reimbursements_paid": Decimal("0.00"),
                },
            )
            if eff_status == "bank_confirmed_paid":
                bank_paid_labor += draw_amt
                wp_bucket["draws_and_payments"] += draw_amt
            elif eff_status == "notes_reported_paid":
                notes_paid_labor += draw_amt
                wp_bucket["draws_and_payments"] += draw_amt
            elif eff_status == "payment_in_process":
                in_process_labor += draw_amt
            continue

        if kind == "hourly_shift":
            hrs = _dec(row.get("billable_hours"), None)
            rate = _dec(row.get("hourly_rate"), None)
            if hrs is None or rate is None or hrs < Decimal("0") or rate < Decimal("0"):
                unknown_entries.append({
                    "id": pid,
                    "stream": "payroll",
                    "worker": worker,
                    "reason": "missing_or_invalid_hours_or_rate",
                })
                _flag_incomplete_row_payment_conflict(
                    entry_id=pid,
                    stream="payroll",
                    worker_or_vendor=worker,
                    pay_status=pay_status,
                    paid_raw=row.get("paid_amount"),
                    conflicts_out=payment_conflicts,
                )
                continue
            earned = _q2(hrs * rate)
        elif kind == "material_reimbursement":
            reimb_raw = row.get("reimbursement_amount") if "reimbursement_amount" in row else row.get("agreed_amount")
            reimb_dec = _dec(reimb_raw, None)
            if reimb_dec is None or reimb_dec < Decimal("0"):
                unknown_entries.append({
                    "id": pid,
                    "stream": "payroll",
                    "worker": worker,
                    "reason": "missing_or_unknown_reimbursement_amount",
                })
                _flag_incomplete_row_payment_conflict(
                    entry_id=pid,
                    stream="payroll",
                    worker_or_vendor=worker,
                    pay_status=pay_status,
                    paid_raw=row.get("paid_amount"),
                    conflicts_out=payment_conflicts,
                )
                continue
            earned = _q2(reimb_dec)
        else:
            agreed = _dec(row.get("agreed_amount"), None)
            if agreed is None or agreed < Decimal("0"):
                unknown_entries.append({
                    "id": pid,
                    "stream": "payroll",
                    "worker": worker,
                    "reason": "missing_or_unknown_agreed_amount",
                })
                _flag_incomplete_row_payment_conflict(
                    entry_id=pid,
                    stream="payroll",
                    worker_or_vendor=worker,
                    pay_status=pay_status,
                    paid_raw=row.get("paid_amount"),
                    conflicts_out=payment_conflicts,
                )
                continue
            earned = _q2(agreed)

        eff_status, settled_paid = _validate_settled_payment_amount(
            entry_id=pid,
            stream="payroll",
            pay_status=pay_status,
            paid_raw=row.get("paid_amount"),
            unknown_out=unknown_entries,
            conflicts_out=payment_conflicts,
            already_conflicted=note_conflict_flagged,
        )

        prop_key = _property_unit_bucket(
            row.get("property_address"),
            prop_unit_val,
            entry_id=pid,
            kind=f"payroll:{kind}",
            amount=earned,
            unassigned_out=unassigned_entries,
        )
        wp_bucket = by_worker_prop.setdefault(
            (worker, prop_key),
            {
                "earned_labor": Decimal("0.00"),
                "draws_and_payments": Decimal("0.00"),
                "reimbursements_total": Decimal("0.00"),
                "reimbursements_paid": Decimal("0.00"),
            },
        )

        room = str(row.get("room") or "general").strip()
        trade = str(row.get("trade") or "general_labor").strip()

        if kind == "material_reimbursement":
            wp_bucket["reimbursements_total"] += earned
            if eff_status in {"bank_confirmed_paid", "notes_reported_paid"}:
                wp_bucket["reimbursements_paid"] += settled_paid
            linked_id = str(row.get("linked_receipt_id") or "").strip()
            if linked_id and linked_id in existing_receipt_ids:
                reimb_linked_deduped += earned
            else:
                reimb_to_materials += earned
                by_prop_unit[prop_key] = _q2(by_prop_unit.get(prop_key, Decimal("0.00")) + earned)
                by_room[room] = _q2(by_room.get(room, Decimal("0.00")) + earned)
                by_trade[trade] = _q2(by_trade.get(trade, Decimal("0.00")) + earned)
                by_tax[tax_cat] = _q2(by_tax[tax_cat] + earned)
                _apply_cpa_and_common_split_guards(
                    row=row,
                    entry_id=pid,
                    item_label=f"{worker} reimbursement ({trade})",
                    stream_name="payroll",
                    tax_cat=tax_cat,
                    prop_unit_str=prop_unit_val,
                    net_amount=earned,
                    cpa_flags_out=cpa_flags,
                    unverified_splits_out=unverified_common_splits,
                    common_allocations_out=common_allocations,
                )
        else:
            gross_earned_labor += earned
            wp_bucket["earned_labor"] += earned
            by_prop_unit[prop_key] = _q2(by_prop_unit.get(prop_key, Decimal("0.00")) + earned)
            by_room[room] = _q2(by_room.get(room, Decimal("0.00")) + earned)
            by_trade[trade] = _q2(by_trade.get(trade, Decimal("0.00")) + earned)
            by_tax[tax_cat] = _q2(by_tax[tax_cat] + earned)
            _apply_cpa_and_common_split_guards(
                row=row,
                entry_id=pid,
                item_label=f"{worker} ({kind})",
                stream_name="payroll",
                tax_cat=tax_cat,
                prop_unit_str=prop_unit_val,
                net_amount=earned,
                cpa_flags_out=cpa_flags,
                unverified_splits_out=unverified_common_splits,
                common_allocations_out=common_allocations,
            )
            if eff_status == "bank_confirmed_paid":
                bank_paid_labor += settled_paid
                wp_bucket["draws_and_payments"] += settled_paid
            elif eff_status == "notes_reported_paid":
                notes_paid_labor += settled_paid
                wp_bucket["draws_and_payments"] += settled_paid
            elif eff_status == "payment_in_process":
                in_process_labor += settled_paid

    by_worker_prop_out: Dict[str, Any] = {}
    worker_agg: Dict[str, Dict[str, Decimal]] = {}
    net_unpaid_labor = Decimal("0.00")

    for (w_name, p_key), wb in by_worker_prop.items():
        scope_labor_owed = max(Decimal("0.00"), _q2(wb["earned_labor"] - wb["draws_and_payments"]))
        scope_advance_credit = max(Decimal("0.00"), _q2(wb["draws_and_payments"] - wb["earned_labor"]))
        scope_reimb_owed = max(Decimal("0.00"), _q2(wb["reimbursements_total"] - wb["reimbursements_paid"]))
        scope_total_owed = _q2(scope_labor_owed + scope_reimb_owed)
        net_unpaid_labor += scope_labor_owed

        by_worker_prop_out[f"{w_name} | {p_key}"] = {
            "worker": w_name,
            "property_scope": p_key,
            "earned_labor": _f2(wb["earned_labor"]),
            "draws_and_payments": _f2(wb["draws_and_payments"]),
            "net_labor_owed": _f2(scope_labor_owed),
            "unapplied_advance_credit": _f2(scope_advance_credit),
            "reimbursements": _f2(wb["reimbursements_total"]),
            "unpaid_reimbursements": _f2(scope_reimb_owed),
            "total_owed_to_worker": _f2(scope_total_owed),
        }

        wa = worker_agg.setdefault(
            w_name,
            {
                "earned_labor": Decimal("0.00"),
                "draws_and_payments": Decimal("0.00"),
                "reimbursements": Decimal("0.00"),
                "unpaid_reimbursements": Decimal("0.00"),
                "net_owed": Decimal("0.00"),
            },
        )
        wa["earned_labor"] += wb["earned_labor"]
        wa["draws_and_payments"] += wb["draws_and_payments"]
        wa["reimbursements"] += wb["reimbursements_total"]
        wa["unpaid_reimbursements"] += scope_reimb_owed
        wa["net_owed"] += scope_total_owed

    worker_out = {
        w_name: {
            "earned_labor": _f2(wa["earned_labor"]),
            "draws_and_payments": _f2(wa["draws_and_payments"]),
            "reimbursements": _f2(wa["reimbursements"]),
            "unpaid_reimbursements": _f2(wa["unpaid_reimbursements"]),
            "net_owed": _f2(wa["net_owed"]),
        }
        for w_name, wa in worker_agg.items()
    }

    # --- Stream B: Licensed Subcontractor / Lump-Sum Contracts ---
    approved_contracts_total = Decimal("0.00")
    pending_co_total = Decimal("0.00")
    sub_bank_paid = Decimal("0.00")
    sub_notes_paid = Decimal("0.00")
    sub_owed_now = Decimal("0.00")
    sub_unbilled_remaining = Decimal("0.00")
    sub_retention_target_held = Decimal("0.00")
    sub_retention_withheld_to_date = Decimal("0.00")

    for idx, sc in enumerate(sub_contracts):
        cid = str(sc.get("contract_id") or f"sub_{idx}")
        vendor = str(sc.get("vendor") or "Subcontractor").strip()
        trade = str(sc.get("trade") or "subcontractor").strip()
        base_dec = _dec(sc.get("base_contract_amount"), None)
        if base_dec is None or base_dec < Decimal("0"):
            unknown_entries.append({
                "id": cid,
                "stream": "subcontractor",
                "vendor": vendor,
                "reason": "missing_or_unknown_base_contract_amount",
            })
            has_paid_ms = False
            for ms in sc.get("milestones") or ():
                m_st = _normalize_payment_status(ms.get("payment_status"))
                _flag_incomplete_row_payment_conflict(
                    entry_id=f"{cid}:{ms.get('milestone_id', 'milestone')}",
                    stream="subcontractor_milestone",
                    worker_or_vendor=vendor,
                    pay_status=m_st,
                    paid_raw=ms.get("paid_amount"),
                    conflicts_out=payment_conflicts,
                )
                if m_st in {"bank_confirmed_paid", "notes_reported_paid", "payment_in_process"}:
                    has_paid_ms = True
            _check_rebate_guard(
                entry_id=cid,
                item_label=f"{vendor} ({trade})",
                rebate_program=str(sc.get("rebate_program") or sc.get("rebate_program_flag") or "none"),
                reservation_status=str(sc.get("rebate_reservation_status") or "unclear_check_rules"),
                is_committed_or_paid=has_paid_ms,
                out_flags=rebate_flags,
            )
            continue
        base_amt = _q2(base_dec)

        app_co = Decimal("0.00")
        pend_co = Decimal("0.00")
        for c_idx, co in enumerate(sc.get("change_orders") or []):
            co_amt = _dec(co.get("amount"), None)
            if co_amt is None or co_amt < Decimal("0"):
                unknown_entries.append({
                    "id": f"{cid}:{co.get('id', c_idx)}",
                    "stream": "subcontractor_change_order",
                    "reason": "missing_or_unknown_change_order_amount",
                })
                continue
            if co.get("approved_by_tisa") is True:
                app_co += _q2(co_amt)
            else:
                pend_co += _q2(co_amt)

        contract_total = _q2(base_amt + app_co)
        approved_contracts_total += contract_total
        pending_co_total += pend_co

        ret_pct = _dec(sc.get("retention_pct"), Decimal("0.00")) or Decimal("0.00")
        if ret_pct < Decimal("0") or ret_pct >= Decimal("100"):
            raise ValueError(f"Subcontract {cid}: invalid retention_pct={ret_pct}")
        target_retention = _q2(contract_total * ret_pct / Decimal("100.0"))
        permit_req = bool(sc.get("permit_required", False))
        permit_stat = str(sc.get("permit_status") or ("pending" if permit_req else "not_required")).strip().lower()

        tax_cat = _normalize_tax_category(
            sc.get("tax_category") or "capital_improvement_27_5yr",
            row_label=f"Subcontract {cid}",
        )
        prop_unit_val = _get_property_unit(sc)
        prop_key = _property_unit_bucket(
            sc.get("property_address"),
            prop_unit_val,
            entry_id=cid,
            kind="subcontractor_contract",
            amount=contract_total,
            unassigned_out=unassigned_entries,
        )
        by_prop_unit[prop_key] = _q2(by_prop_unit.get(prop_key, Decimal("0.00")) + contract_total)
        room = str(sc.get("room") or "general").strip()
        trade = str(sc.get("trade") or "subcontractor").strip()
        by_room[room] = _q2(by_room.get(room, Decimal("0.00")) + contract_total)
        by_trade[trade] = _q2(by_trade.get(trade, Decimal("0.00")) + contract_total)
        by_tax[tax_cat] = _q2(by_tax[tax_cat] + contract_total)

        _apply_cpa_and_common_split_guards(
            row=sc,
            entry_id=cid,
            item_label=f"{vendor} ({trade})",
            stream_name="subcontractor",
            tax_cat=tax_cat,
            prop_unit_str=prop_unit_val,
            net_amount=contract_total,
            cpa_flags_out=cpa_flags,
            unverified_splits_out=unverified_common_splits,
            common_allocations_out=common_allocations,
        )

        c_effective_billed_or_paid = Decimal("0.00")
        c_non_ret_billed = Decimal("0.00")
        retention_released = Decimal("0.00")

        milestones = list(sc.get("milestones") or [])
        for ms in milestones:
            mid = str(ms.get("milestone_id") or "milestone")
            m_kind = str(ms.get("kind") or "progress_draw").strip().lower()
            m_sched_dec = _dec(ms.get("scheduled_amount"), None)
            raw_m_stat = _normalize_payment_status(ms.get("payment_status"))
            if m_sched_dec is None or m_sched_dec < Decimal("0"):
                unknown_entries.append({
                    "id": f"{cid}:{mid}",
                    "stream": "subcontractor_milestone",
                    "reason": "missing_or_unknown_scheduled_amount",
                })
                _flag_incomplete_row_payment_conflict(
                    entry_id=f"{cid}:{mid}",
                    stream="subcontractor_milestone",
                    worker_or_vendor=vendor,
                    pay_status=raw_m_stat,
                    paid_raw=ms.get("paid_amount"),
                    conflicts_out=payment_conflicts,
                )
                continue
            m_sched = _q2(m_sched_dec)
            eff_m_stat, eff_m_paid = _validate_settled_payment_amount(
                entry_id=f"{cid}:{mid}",
                stream="subcontractor_milestone",
                pay_status=raw_m_stat,
                paid_raw=ms.get("paid_amount"),
                unknown_out=unknown_entries,
                conflicts_out=payment_conflicts,
            )

            c_effective_billed_or_paid += max(m_sched, eff_m_paid)
            if m_kind != "retention_release":
                c_non_ret_billed += max(m_sched, eff_m_paid)

            settled_on_ms = Decimal("0.00")
            if eff_m_stat == "bank_confirmed_paid":
                sub_bank_paid += eff_m_paid
                settled_on_ms = eff_m_paid
                if m_kind == "retention_release":
                    retention_released += eff_m_paid
            elif eff_m_stat == "notes_reported_paid":
                sub_notes_paid += eff_m_paid
                settled_on_ms = eff_m_paid

            # Always preserve unpaid billed balance on partially paid or unpaid scheduled milestones!
            sub_owed_now += max(Decimal("0.00"), m_sched - settled_on_ms)

            is_final_closeout = (
                m_kind in {"retention_release", "final_payment"}
                or bool(ms.get("is_final_payment", False))
                or (m_kind == "substantial_completion" and (ret_pct == Decimal("0.00") or c_effective_billed_or_paid >= contract_total))
            )

            if m_kind in {"progress_draw", "substantial_completion"} and (m_sched > settled_on_ms or raw_m_stat in {"owed", "payment_in_process"}):
                if not ms.get("conditional_progress_waiver", False):
                    lien_permit_flags.append({
                        "contract_id": cid,
                        "milestone_id": mid,
                        "vendor": vendor,
                        "issue": "missing_conditional_progress_lien_waiver",
                    })
            if is_final_closeout and raw_m_stat in {"owed", "payment_in_process", "bank_confirmed_paid", "notes_reported_paid"}:
                if permit_req and permit_stat != "finaled":
                    lien_permit_flags.append({
                        "contract_id": cid,
                        "milestone_id": mid,
                        "vendor": vendor,
                        "issue": f"final_or_retention_release_blocked_permit_status_{permit_stat}",
                    })
                if not ms.get("conditional_final_waiver", False) and not ms.get("unconditional_final_waiver", False):
                    lien_permit_flags.append({
                        "contract_id": cid,
                        "milestone_id": mid,
                        "vendor": vendor,
                        "issue": "missing_final_lien_waiver",
                    })

        if c_effective_billed_or_paid > contract_total:
            lien_permit_flags.append({
                "contract_id": cid,
                "vendor": vendor,
                "issue": "OVERBILLING_ALERT_exceeds_approved_contract_total",
            })

        sub_unbilled_remaining += max(Decimal("0.00"), contract_total - c_effective_billed_or_paid)
        sub_retention_target_held += max(Decimal("0.00"), target_retention - retention_released)
        withheld_so_far = _q2(min(contract_total, c_non_ret_billed) * ret_pct / Decimal("100.0"))
        sub_retention_withheld_to_date += max(Decimal("0.00"), withheld_so_far - retention_released)

        _check_rebate_guard(
            entry_id=cid,
            item_label=f"{vendor} ({trade})",
            rebate_program=str(sc.get("rebate_program") or sc.get("rebate_program_flag") or "none"),
            reservation_status=str(sc.get("rebate_reservation_status") or "unclear_check_rules"),
            is_committed_or_paid=(contract_total > Decimal("0.00")),
            out_flags=rebate_flags,
        )

    sub_remaining_liability = _q2(approved_contracts_total - sub_bank_paid - sub_notes_paid)

    # --- Stream C: Material Receipts, Refunds & Rebate Flags ---
    gross_material_spend = Decimal("0.00")
    verified_refunds_total = Decimal("0.00")
    pending_refunds_total = Decimal("0.00")

    for idx, mr in enumerate(material_rows):
        rid = str(mr.get("receipt_id") or mr.get("order_or_receipt_id") or mr.get("sku") or f"mat_{idx}")
        tax_cat = _normalize_tax_category(mr.get("tax_category"), row_label=f"Material {rid}")

        if (
            "qty" not in mr
            or "unit_price" not in mr
            or _is_unknown_token(mr.get("qty"))
            or _is_unknown_token(mr.get("unit_price"))
            or _is_unknown_token(mr.get("tax_and_delivery", "0.00"))
        ):
            unknown_entries.append({
                "id": rid,
                "stream": "materials",
                "sku": mr.get("sku"),
                "reason": "missing_or_unknown_qty_or_unit_price",
            })
            p_stat_unk = _normalize_payment_status(mr.get("payment_status") or "unverified")
            reb_prog_unk = str(mr.get("rebate_program") or mr.get("rebate_program_flag") or "none")
            reb_res_unk = str(
                mr.get("rebate_reservation_status")
                or ("unclear_check_rules" if "check" in reb_prog_unk.lower() else "not_applicable")
            )
            _check_rebate_guard(
                entry_id=rid,
                item_label=str(mr.get("item") or rid),
                rebate_program=reb_prog_unk,
                reservation_status=reb_res_unk,
                is_committed_or_paid=(p_stat_unk in {"bank_confirmed_paid", "notes_reported_paid", "payment_in_process"}),
                out_flags=rebate_flags,
            )
            continue

        qty = _dec(mr.get("qty"), None)
        unit_price = _dec(mr.get("unit_price"), None)
        extra = _dec(mr.get("tax_and_delivery", "0.00"), Decimal("0.00")) or Decimal("0.00")
        if qty is None or unit_price is None or qty < Decimal("0") or unit_price < Decimal("0") or extra < Decimal("0"):
            raise ValueError(f"Material {rid}: qty, unit_price, and tax_and_delivery must be finite and >= 0")

        gross_line = _q2(qty * unit_price + extra)
        gross_material_spend += gross_line

        ref_status = str(mr.get("refund_status") or "none").strip().lower()
        verified_credit = Decimal("0.00")
        if ref_status in {"refund_verified", "settled"}:
            raw_act = mr.get("actual_refund_amount")
            if _is_unknown_token(raw_act):
                unknown_entries.append({
                    "id": rid,
                    "stream": "materials_refund",
                    "reason": "refund_verified_missing_actual_refund_amount",
                })
                pending_refunds_total += gross_line
                refunds_pending.append({
                    "receipt_id": rid,
                    "sku": mr.get("sku"),
                    "item": mr.get("item"),
                    "refund_status": "refund_amount_unverified",
                    "open_refund_amount": _f2(gross_line),
                })
            else:
                act_dec = _q2(_dec(raw_act, Decimal("0.00")) or Decimal("0.00"))
                if act_dec < Decimal("0") or act_dec > gross_line:
                    raise ValueError(f"Material {rid}: actual_refund_amount {act_dec} out of range [0, {gross_line}]")
                verified_credit = act_dec
                verified_refunds_total += verified_credit
        elif ref_status not in {"", "none"}:
            exp_ref = _q2(_dec(mr.get("expected_refund_amount"), gross_line) or gross_line)
            pending_refunds_total += exp_ref
            refunds_pending.append({
                "receipt_id": rid,
                "sku": mr.get("sku"),
                "item": mr.get("item"),
                "refund_status": ref_status,
                "open_refund_amount": _f2(exp_ref),
            })

        net_line = _q2(gross_line - verified_credit)
        prop_unit_val = _get_property_unit(mr)
        prop_key = _property_unit_bucket(
            mr.get("property_address"),
            prop_unit_val,
            entry_id=rid,
            kind="material_receipt",
            amount=net_line,
            unassigned_out=unassigned_entries,
        )
        by_prop_unit[prop_key] = _q2(by_prop_unit.get(prop_key, Decimal("0.00")) + net_line)
        room = str(mr.get("room") or "general").strip()
        by_room[room] = _q2(by_room.get(room, Decimal("0.00")) + net_line)
        by_tax[tax_cat] = _q2(by_tax[tax_cat] + net_line)

        _apply_cpa_and_common_split_guards(
            row=mr,
            entry_id=rid,
            item_label=str(mr.get("item") or rid),
            stream_name="materials",
            tax_cat=tax_cat,
            prop_unit_str=prop_unit_val,
            net_amount=net_line,
            cpa_flags_out=cpa_flags,
            unverified_splits_out=unverified_common_splits,
            common_allocations_out=common_allocations,
        )

        p_stat = _normalize_payment_status(mr.get("payment_status") or "bank_confirmed_paid")
        reb_prog = str(mr.get("rebate_program") or mr.get("rebate_program_flag") or "none")
        reb_res = str(
            mr.get("rebate_reservation_status")
            or ("unclear_check_rules" if "check" in reb_prog.lower() else "not_applicable")
        )
        _check_rebate_guard(
            entry_id=rid,
            item_label=str(mr.get("item") or rid),
            rebate_program=reb_prog,
            reservation_status=reb_res,
            is_committed_or_paid=(p_stat in {"bank_confirmed_paid", "notes_reported_paid", "payment_in_process"}),
            out_flags=rebate_flags,
        )

    inv_check = reconcile_inventory_and_returns(ledger=material_rows, requirements=[], as_of_date=as_of_date)
    net_materials = _q2(gross_material_spend - verified_refunds_total)
    total_net_basis = _q2(sum(by_tax.values(), Decimal("0.00")))

    return {
        "privacy_scope": "PRIVATE_ONLY_NEVER_SHARE_WITH_CREW",
        "action_capabilities": {"sends_money": False, "places_orders": False},
        "has_incomplete_unknown_entries": len(unknown_entries) > 0,
        "payroll_summary": {
            "gross_earned_labor": _f2(gross_earned_labor),
            "reimbursements_routed_to_materials": _f2(reimb_to_materials),
            "reimbursements_deduped_against_receipts": _f2(reimb_linked_deduped),
            "bank_confirmed_paid_labor": _f2(bank_paid_labor),
            "notes_reported_unconfirmed_labor": _f2(notes_paid_labor),
            "payment_in_process_labor": _f2(in_process_labor),
            "net_unpaid_labor_balance": _f2(net_unpaid_labor),
            "excluded_owner_sweat_equity_entries": excluded_sweat_count,
            "by_worker": worker_out,
            "by_worker_and_property": by_worker_prop_out,
        },
        "subcontractor_summary": {
            "approved_contracts_total": _f2(approved_contracts_total),
            "pending_unapproved_change_orders_total": _f2(pending_co_total),
            "bank_confirmed_paid_total": _f2(sub_bank_paid),
            "notes_reported_paid_total": _f2(sub_notes_paid),
            "owed_now_total": _f2(sub_owed_now),
            "unbilled_remaining_total": _f2(sub_unbilled_remaining),
            "retention_held_total": _f2(sub_retention_target_held),
            "retention_withheld_to_date_total": _f2(sub_retention_withheld_to_date),
            "remaining_committed_liability": _f2(sub_remaining_liability),
        },
        "materials_summary": {
            "gross_material_spend": _f2(gross_material_spend),
            "verified_refunds_credited": _f2(verified_refunds_total),
            "net_material_spend": _f2(net_materials),
            "pending_unverified_refunds": _f2(pending_refunds_total),
        },
        "net_project_tax_basis_total": _f2(total_net_basis),
        "by_tax_category": {k: _f2(v) for k, v in by_tax.items()},
        "common_area_allocations": {k: _f2(v) for k, v in common_allocations.items()},
        "by_property_and_unit": {k: _f2(v) for k, v in by_prop_unit.items()},
        "by_room": {k: _f2(v) for k, v in by_room.items()},
        "by_trade": {k: _f2(v) for k, v in by_trade.items()},
        "return_alerts": inv_check["return_alerts"],
        "refunds_pending": refunds_pending,
        "exceptions": {
            "unknown_or_unverified_entries": unknown_entries,
            "unassigned_property_or_unit_entries": unassigned_entries,
            "payment_status_conflicts": payment_conflicts,
            "missing_lien_waiver_or_permit_flags": lien_permit_flags,
            "rebate_guard_flags": rebate_flags,
            "cpa_review_flags": cpa_flags,
            "unverified_common_splits": unverified_common_splits,
        },
    }


def summarize_private_rental_accounting(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """Backward-compatible material-only wrapper preserving v1 Schedule E keys."""
    unified = summarize_unified_renovation_ledger(
        {"payroll_entries": [], "subcontractor_contracts": [], "material_receipts": list(rows)}
    )
    by_tax = dict(unified["by_tax_category"])
    by_tax["appliance_or_carpet_5yr"] = by_tax["appliances_equipment_5yr"]
    by_tax["current_year_repair"] = by_tax["current_year_repair_maintenance"]

    unassigned_v1 = [
        e for e in unified["exceptions"]["unassigned_property_or_unit_entries"]
        if e.get("reason") == "missing_or_mixed_property_address"
    ]
    return {
        "privacy_scope": unified["privacy_scope"],
        "has_incomplete_unknown_entries": unified["has_incomplete_unknown_entries"],
        "by_tax_category": by_tax,
        "by_property_and_unit": unified["by_property_and_unit"],
        "unassigned_property_rows": unassigned_v1,
        "rebate_guard_flags": unified["exceptions"]["rebate_guard_flags"],
        "refunds_pending": unified["refunds_pending"],
    }


# ---------------------------------------------------------------------------
# Pillar 3: One-Way Private -> Public Crew Airlock & Symmetric Validator
# ---------------------------------------------------------------------------


class _SymmetricCommentAndHiddenBriefStripper(HTMLParser):
    """Strip ONLY genuine HTML comments (`<!-- ... -->`) and `<div id="agent-brief" hidden>` blocks."""

    SAFE_BRIEF_ATTRS = frozenset({"id", "hidden", "style", "lang", "data-lang", "aria-hidden"})
    VISIBLE_CODE_CONTAINERS = frozenset({"pre", "code", "textarea", "title", "xmp", "script", "style"})

    def __init__(self, *, allow_hidden_brief: bool = True) -> None:
        super().__init__(convert_charrefs=False)
        self._allow_hidden_brief = allow_hidden_brief
        self._hidden_div_depth = 0
        self._code_container_depth = 0
        self._chunks: List[str] = []

    def _is_truly_hidden_agent_brief(self, tag: str, attrs: Sequence[Tuple[str, Optional[str]]]) -> bool:
        if not self._allow_hidden_brief or self._code_container_depth > 0 or tag.lower() != "div":
            return False
        attr_names = [k.lower() for k, _ in attrs]
        # Reject duplicate attributes (HTML5 keeps first, dict overwrites!) and unknown/class attributes
        if len(attr_names) != len(set(attr_names)):
            return False
        if any(k not in self.SAFE_BRIEF_ATTRS for k in attr_names):
            return False
        attr_map = {k.lower(): v for k, v in attrs}
        if (attr_map.get("id") or "").strip().lower() != "agent-brief":
            return False
        if "hidden" not in attr_map:
            return False
        h_val = (attr_map["hidden"] or "").strip().lower()
        if h_val not in {"", "hidden", "true"}:
            return False
        if "style" in attr_map:
            style_raw = attr_map["style"] or ""
            if "/*" in style_raw or "\\" in style_raw:
                return False
            if not SAFE_HIDDEN_BRIEF_STYLE_RE.match(style_raw):
                return False
        return True

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t_low = tag.lower()
        if self._hidden_div_depth > 0:
            if t_low == "div":
                self._hidden_div_depth += 1
            return
        if self._is_truly_hidden_agent_brief(tag, attrs):
            self._hidden_div_depth = 1
            return
        if t_low in self.VISIBLE_CODE_CONTAINERS:
            self._code_container_depth += 1
        self._chunks.append(self.get_starttag_text() or f"<{tag}>")

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        if self._hidden_div_depth > 0 or self._is_truly_hidden_agent_brief(tag, attrs):
            return
        self._chunks.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_endtag(self, tag: str) -> None:
        t_low = tag.lower()
        if self._hidden_div_depth > 0:
            if t_low == "div":
                self._hidden_div_depth -= 1
            return
        if t_low in self.VISIBLE_CODE_CONTAINERS and self._code_container_depth > 0:
            self._code_container_depth -= 1
        self._chunks.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self._hidden_div_depth == 0:
            self._chunks.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._hidden_div_depth == 0:
            self._chunks.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self._hidden_div_depth == 0:
            self._chunks.append(f"&#{name};")

    def handle_comment(self, data: str) -> None:
        if self._code_container_depth > 0:
            self._chunks.append(f"<!--{data}-->")
            return
        # Genuine HTML comments outside code blocks stripped symmetrically
        return

    def get_cleaned_text(self) -> str:
        return "".join(self._chunks)


def _split_markdown_code_fences(text: str) -> Tuple[str, List[str]]:
    """Separate Markdown fenced/indented code blocks so displayed code is NEVER treated as hidden HTML."""
    non_code_lines: List[str] = []
    code_blocks: List[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    cur_code: List[str] = []
    is_full_html_doc = bool(re.match(r"^\s*<(?:!doctype\b|html\b)", text, re.IGNORECASE))
    prev_blank_or_indented = True

    for line in text.splitlines(keepends=True):
        if not in_fence:
            m = MARKDOWN_FENCE_LINE_RE.match(line)
            if m:
                marker = m.group(1)
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                cur_code = [line]
            elif (
                not is_full_html_doc
                and prev_blank_or_indented
                and (line.startswith("    ") or line.startswith("\t"))
                and ("<!--" in line or "agent-brief" in line.lower())
            ):
                code_blocks.append(line)
                prev_blank_or_indented = True
            else:
                non_code_lines.append(line)
                prev_blank_or_indented = (line.strip() == "") or line.startswith("    ") or line.startswith("\t")
        else:
            cur_code.append(line)
            stripped = re.sub(r"^[ \t>]*", "", line)
            if stripped.startswith(fence_char * fence_len):
                rest = stripped.lstrip(fence_char).strip()
                if rest == "":
                    in_fence = False
                    code_blocks.append("".join(cur_code))
                    cur_code = []
                    prev_blank_or_indented = False
    if cur_code:
        code_blocks.append("".join(cur_code))
    return "".join(non_code_lines), code_blocks


def _extract_commonmark_inline_code_spans(text: str) -> Tuple[str, List[str]]:
    """Extract CommonMark §6.1 backtick code spans of any delimiter run length n >= 1."""
    out_chars: List[str] = []
    preserved_spans: List[str] = []
    n_len = len(text)
    i = 0
    while i < n_len:
        if text[i] != "`":
            out_chars.append(text[i])
            i += 1
            continue
        run_start = i
        while i < n_len and text[i] == "`":
            i += 1
        delim_len = i - run_start
        # Scan forward for matching exact run of delim_len backticks (not crossing paragraph blank line)
        j = i
        matched_end = -1
        while j < n_len:
            if text[j] == "\n" and j + 1 < n_len and text[j + 1] == "\n":
                break
            if text[j] == "`":
                c_start = j
                while j < n_len and text[j] == "`":
                    j += 1
                if (j - c_start) == delim_len:
                    matched_end = j
                    break
            else:
                j += 1
        if matched_end != -1:
            span = text[run_start:matched_end]
            if "<!--" in span or "agent-brief" in span.lower():
                preserved_spans.append(span)
                out_chars.append(" ")
            else:
                out_chars.append(span)
            i = matched_end
        else:
            out_chars.append(text[run_start:i])
    return "".join(out_chars), preserved_spans


class _ExternalStylesheetLinkDetector(HTMLParser):
    """Detect <link> stylesheet/import/preload relationships after HTML entity decoding."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.has_stylesheet_link = False

    def _check_link(self, tag: str, attrs: Sequence[Tuple[str, Optional[str]]]) -> None:
        if tag.lower() != "link":
            return
        names = [k.lower() for k, _ in attrs]
        if len(names) != len(set(names)):
            self.has_stylesheet_link = True
            return
        for k, v in attrs:
            if k.lower() == "rel":
                tokens = html.unescape(v or "").lower().split()
                if any(t in {"stylesheet", "import", "preload"} for t in tokens):
                    self.has_stylesheet_link = True
                    return

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self._check_link(tag, attrs)

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self._check_link(tag, attrs)


def _stylesheets_allow_hidden_agent_brief(html_text: str) -> bool:
    """Return False if any <style> or external <link> stylesheet could override `#agent-brief` or `[hidden]`."""
    link_det = _ExternalStylesheetLinkDetector()
    link_det.feed(html_text)
    link_det.close()
    if link_det.has_stylesheet_link:
        return False
    if re.search(r"<link\b(?![^>]*>)", html_text, flags=re.IGNORECASE):
        return False
    style_bodies = STYLE_TAG_RE.findall(html_text)
    if len(UNCLOSED_STYLE_TAG_RE.findall(html_text)) != len(style_bodies):
        return False
    for body in style_bodies:
        no_comments = re.sub(r"/\*.*?\*/", "", body, flags=re.DOTALL).lower()
        # Any author CSS touching display/visibility/hidden/agent-brief/div/* or CSS escapes can override UA [hidden]
        if any(tok in no_comments for tok in ("\\", "agent-brief", "hidden", "display", "visibility", "@import")):
            return False
    return True


def _strip_comments_symmetrically(text: str) -> str:
    """Strip ONLY closed HTML comments and balanced, truly `hidden` #agent-brief divs outside Markdown code."""
    non_code_text, visible_code_blocks = _split_markdown_code_fences(text)
    non_code_text, inline_code_spans = _extract_commonmark_inline_code_spans(non_code_text)

    idx = 0
    while True:
        start = non_code_text.find("<!--", idx)
        if start == -1:
            break
        end = non_code_text.find("-->", start + 4)
        if end == -1:
            raise PublicFirewallViolation("Unclosed HTML comment '<!--' in public document")
        idx = end + 3

    allow_brief = _stylesheets_allow_hidden_agent_brief(non_code_text)
    parser = _SymmetricCommentAndHiddenBriefStripper(allow_hidden_brief=allow_brief)
    parser.feed(non_code_text)
    parser.close()
    if parser._hidden_div_depth != 0:
        raise PublicFirewallViolation("Unclosed hidden #agent-brief div in public document")

    parts = [parser.get_cleaned_text()] + visible_code_blocks + inline_code_spans
    return "\n".join(parts)


def _scan_dict_for_forbidden_keys_and_strings(obj: Any) -> None:
    """Recursively scan all keys and decoded string values (catches '$\\n50' and camelCase keys)."""
    if isinstance(obj, Mapping):
        for k, v in obj.items():
            k_str = str(k)
            if k_str in FORBIDDEN_PUBLIC_KEYS:
                raise PublicFirewallViolation(f"Forbidden private/financial key {k_str!r} in public payload")
            k_camel_split = re.sub(
                r"([a-z0-9])([A-Z])",
                r"\1_\2",
                re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", k_str),
            )
            if k_str not in EXACT_ZERO_PRICE_POLICY_KEYS and (
                FINANCIAL_KEY_TOKEN_RE.search(k_str) or FINANCIAL_KEY_TOKEN_RE.search(k_camel_split)
            ):
                raise PublicFirewallViolation(f"Forbidden financial key pattern {k_str!r} in public payload")
            if k_str == "entry_kind" and isinstance(v, str) and v.strip().lower() in ALLOWED_PAYROLL_KINDS:
                raise PublicFirewallViolation(
                    f"Forbidden private payroll entry_kind {v!r} in public payload"
                )
            _scan_text_against_airlock_regexes(k_str)
            _scan_dict_for_forbidden_keys_and_strings(v)
    elif isinstance(obj, (list, tuple)):
        for elem in obj:
            _scan_dict_for_forbidden_keys_and_strings(elem)
    elif isinstance(obj, str):
        _scan_text_against_airlock_regexes(obj)
    elif isinstance(obj, float) and not math.isfinite(obj):
        raise PublicFirewallViolation(f"Non-finite float {obj!r} in public payload")


def _assert_allowed_keys(obj: Mapping[str, Any], allowed: Set[str], context: str) -> None:
    extra = set(str(k) for k in obj.keys()) - set(allowed)
    if extra:
        raise PublicFirewallViolation(
            f"{context} contains unapproved/non-whitelisted key(s): {sorted(extra)}"
        )


def _assert_scalar_string(val: Any, context: str, *, allow_none: bool = False) -> None:
    if val is None and allow_none:
        return
    if not isinstance(val, str):
        raise PublicFirewallViolation(f"{context} must be a scalar string (got {type(val).__name__})")


def _assert_non_negative_number(val: Any, context: str, *, allow_none: bool = False) -> None:
    if val is None and allow_none:
        return
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise PublicFirewallViolation(f"{context} must be a finite number (got {val!r})")
    if not math.isfinite(float(val)) or float(val) < 0:
        raise PublicFirewallViolation(f"{context} must be finite and >= 0 (got {val!r})")


FORBIDDEN_KEY_IN_TEXT_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(k) for k in sorted(FORBIDDEN_PUBLIC_KEYS) if "_" in k) + r")\b",
    re.IGNORECASE,
)


def _scan_text_against_airlock_regexes(raw_or_cleaned_text: str) -> None:
    unescaped = html.unescape(raw_or_cleaned_text)
    tag_stripped = INLINE_HTML_TAG_RE.sub("", unescaped)
    for variant in (unescaped, tag_stripped):
        if CURRENCY_RE.search(variant):
            raise PublicFirewallViolation("Public airlock blocked '$' / USD currency figure")
        if WAGE_LEAK_RE.search(variant) or FORBIDDEN_KEY_IN_TEXT_RE.search(variant):
            raise PublicFirewallViolation("Public airlock blocked wage rate, salary, or private financial field leak")
        if PAYMENT_CONFIRM_LEAK_RE.search(variant):
            raise PublicFirewallViolation("Public airlock blocked payment transfer/card/confirmation string")
        if RETIRED_SUBPANEL_RE.search(variant):
            raise PublicFirewallViolation("Public airlock blocked retired subpanel label")
        if PRIVATE_DRIVE_IDS_RE.search(variant):
            raise PublicFirewallViolation("Public airlock blocked Private Google Drive / Labor Sheet ID")


def validate_public_airlock_payload(
    payload_or_text: Union[str, Mapping[str, Any]],
    *,
    strip_comments: bool = True,
) -> Dict[str, Any]:
    """Symmetric whitelist + scalar-type + decoded-string airlock validator."""
    parsed_mapping: Optional[Mapping[str, Any]] = None
    if isinstance(payload_or_text, Mapping):
        parsed_mapping = payload_or_text
    else:
        raw_str = str(payload_or_text)
        stripped_lead = raw_str.lstrip()
        if stripped_lead.startswith("{") or stripped_lead.startswith("["):
            try:
                candidate = parse_json_strict(raw_str)
            except Exception as exc:
                raise PublicFirewallViolation(f"Invalid or non-finite JSON in public airlock: {exc}") from exc
            if not isinstance(candidate, Mapping):
                raise PublicFirewallViolation("Top-level public JSON payload must be a schema-tagged object")
            parsed_mapping = candidate

    if parsed_mapping is not None:
        _scan_dict_for_forbidden_keys_and_strings(parsed_mapping)
        schema = parsed_mapping.get("schema")
        schema_ver = parsed_mapping.get("schema_version")

        # Canonical the project room plan / schedule / master seed JSONs (`schema_version` + whitelisted top & BOM keys)
        if schema is None and isinstance(schema_ver, str) and ROOM_PLAN_SCHEMA_VERSION_RE.match(schema_ver.strip()):
            if not any(
                k in parsed_mapping
                for k in ("room_id", "room", "plan_id", "module_id", "circuits", "cabinets", "subpanel_schedule_20_spaces")
            ):
                raise PublicFirewallViolation(
                    "Room plan JSON with schema_version must identify room_id, room, plan_id, module_id, circuits, or cabinets"
                )
            _assert_allowed_keys(parsed_mapping, set(ALLOWED_ROOM_PLAN_TOP_KEYS), "Room plan JSON root")
            if "materials_bom" in parsed_mapping:
                mbom = parsed_mapping["materials_bom"]
                if not isinstance(mbom, list):
                    raise PublicFirewallViolation("room plan materials_bom must be a list")
                for m_idx, m_row in enumerate(mbom):
                    if not isinstance(m_row, Mapping):
                        raise PublicFirewallViolation(f"materials_bom[{m_idx}] must be an object")
                    _assert_allowed_keys(m_row, set(ALLOWED_ROOM_PLAN_BOM_ITEM_KEYS), f"materials_bom[{m_idx}]")
                    for m_sk in ("id", "category", "sku", "sku_or_model", "item", "name_en", "name_es", "name_ru", "room", "unit", "uom", "qty_net", "qty_gross", "notes_en", "notes_es", "notes_ru"):
                        if m_sk in m_row:
                            _assert_scalar_string(m_row[m_sk], f"materials_bom[{m_idx}].{m_sk}")
                    has_st = "status" in m_row and m_row["status"] is not None
                    has_stock_st = "stock_status" in m_row and m_row["stock_status"] is not None
                    if not has_st and not has_stock_st:
                        raise PublicFirewallViolation(
                            f"materials_bom[{m_idx}] must include non-empty 'status' or 'stock_status'"
                        )
                    for st_key in ("status", "stock_status"):
                        if st_key in m_row:
                            _assert_scalar_string(m_row[st_key], f"materials_bom[{m_idx}].{st_key}")
                            if m_row[st_key].strip() not in ALLOWED_PUBLIC_STOCK_STATUSES:
                                raise PublicFirewallViolation(
                                    f"materials_bom[{m_idx}] has invalid or drifted {st_key} {m_row[st_key]!r}; "
                                    f"expected {sorted(ALLOWED_PUBLIC_STOCK_STATUSES)}"
                                )
                    if has_st and has_stock_st and m_row["status"].strip() != m_row["stock_status"].strip():
                        raise PublicFirewallViolation(
                            f"materials_bom[{m_idx}] conflicting status ({m_row['status']!r}) vs stock_status ({m_row['stock_status']!r})"
                        )
                    eff_m_st = (m_row["stock_status"] if has_stock_st else m_row["status"]).strip()
                    if "qty_needed" in m_row:
                        _assert_non_negative_number(
                            m_row.get("qty_needed"),
                            f"materials_bom[{m_idx}].qty_needed",
                            allow_none=(eff_m_st in {"verify_stock", "return_pending"}),
                        )
            text_to_scan = json.dumps(parsed_mapping, ensure_ascii=False, allow_nan=False)
            _scan_text_against_airlock_regexes(text_to_scan)
            return {"ok": True, "airlock_verified": True}

        _assert_scalar_string(schema, "root.schema")
        schema_str = str(schema).strip()

        if schema_str in {"the project-public-zero-price-bom-v1", "the project-public-zero-price-bom-v2"}:
            _assert_allowed_keys(parsed_mapping, set(ALLOWED_BOM_TOP_KEYS), "Public BOM root")
            item_whitelist = set(ALLOWED_BOM_ITEM_KEYS)
        elif schema_str == "the project-physical-inventory-ledger-v1":
            _assert_allowed_keys(parsed_mapping, set(ALLOWED_LEDGER_TOP_KEYS), "Tier A Ledger root")
            item_whitelist = set(ALLOWED_LEDGER_ITEM_KEYS)
            for top_str_k in ("tier", "project", "bead_id", "updated_at", "policy"):
                if top_str_k in parsed_mapping:
                    _assert_scalar_string(parsed_mapping[top_str_k], f"root.{top_str_k}")
            if "governing_triage_and_plan_sources" in parsed_mapping:
                srcs = parsed_mapping["governing_triage_and_plan_sources"]
                if not isinstance(srcs, list):
                    raise PublicFirewallViolation("governing_triage_and_plan_sources must be a list of strings")
                for s_idx, s_val in enumerate(srcs):
                    _assert_scalar_string(s_val, f"governing_triage_and_plan_sources[{s_idx}]")
            if "drywall_dec7_allocation_pool" in parsed_mapping:
                pool = parsed_mapping["drywall_dec7_allocation_pool"]
                if not isinstance(pool, Mapping):
                    raise PublicFirewallViolation("drywall_dec7_allocation_pool must be an object")
                _assert_allowed_keys(pool, set(ALLOWED_DRYWALL_POOL_KEYS), "drywall_dec7_allocation_pool")
                for ps_k in ("delivery_status", "locked_thickness_rule"):
                    if ps_k in pool:
                        _assert_scalar_string(pool[ps_k], f"drywall_dec7_allocation_pool.{ps_k}")
                for pn_k in ("total_sheets_ordered", "regular_half_inch_sheets_240891", "mold_guard_half_inch_sheets_313288"):
                    if pn_k not in pool:
                        raise PublicFirewallViolation(f"drywall_dec7_allocation_pool missing required count {pn_k!r}")
                    _assert_non_negative_number(pool[pn_k], f"drywall_dec7_allocation_pool.{pn_k}")
                if abs((float(pool["regular_half_inch_sheets_240891"]) + float(pool["mold_guard_half_inch_sheets_313288"])) - float(pool["total_sheets_ordered"])) > 1e-6:
                    raise PublicFirewallViolation("drywall_dec7_allocation_pool sheet counts do not sum to total_sheets_ordered")
                allocs = pool.get("room_allocations", [])
                if not isinstance(allocs, list):
                    raise PublicFirewallViolation("room_allocations must be a list")
                sum_reg = 0.0
                sum_mg = 0.0
                for a_idx, alloc in enumerate(allocs):
                    if not isinstance(alloc, Mapping):
                        raise PublicFirewallViolation(f"room_allocations[{a_idx}] must be an object")
                    _assert_allowed_keys(alloc, set(ALLOWED_DRYWALL_ALLOC_KEYS), f"room_allocations[{a_idx}]")
                    for as_k in ("room", "scope"):
                        if as_k in alloc:
                            _assert_scalar_string(alloc[as_k], f"room_allocations[{a_idx}].{as_k}")
                    for an_k in ("mold_guard_sheets", "regular_sheets"):
                        if an_k not in alloc:
                            raise PublicFirewallViolation(f"room_allocations[{a_idx}] missing required count {an_k!r}")
                        _assert_non_negative_number(alloc[an_k], f"room_allocations[{a_idx}].{an_k}")
                    sum_reg += float(alloc["regular_sheets"])
                    sum_mg += float(alloc["mold_guard_sheets"])
                if allocs:
                    if abs(sum_reg - float(pool["regular_half_inch_sheets_240891"])) > 1e-6:
                        raise PublicFirewallViolation("room_allocations regular_sheets do not sum to regular_half_inch_sheets_240891")
                    if abs(sum_mg - float(pool["mold_guard_half_inch_sheets_313288"])) > 1e-6:
                        raise PublicFirewallViolation("room_allocations mold_guard_sheets do not sum to mold_guard_half_inch_sheets_313288")
        else:
            raise PublicFirewallViolation(f"Missing or invalid public BOM/ledger schema tag {schema_str!r}")

        items = parsed_mapping.get("items")
        if not isinstance(items, list):
            raise PublicFirewallViolation("Public BOM/ledger must contain an 'items' list")
        for idx, row in enumerate(items):
            if not isinstance(row, Mapping):
                raise PublicFirewallViolation(f"items[{idx}] must be an object")
            _assert_allowed_keys(row, item_whitelist, f"items[{idx}]")
            for sk in ("sku", "item", "room", "unit", "uom", "stock_status", "notes_en", "notes_es", "notes_ru", "delivery_window"):
                if sk in row:
                    _assert_scalar_string(row[sk], f"items[{idx}].{sk}")
            if not str(row.get("item") or "").strip():
                raise PublicFirewallViolation(f"items[{idx}] missing non-empty 'item' description")
            st = str(row.get("stock_status") or "").strip()
            if st not in ALLOWED_PUBLIC_STOCK_STATUSES:
                raise PublicFirewallViolation(
                    f"items[{idx}] has invalid or drifted stock_status {st!r}; "
                    f"expected {sorted(ALLOWED_PUBLIC_STOCK_STATUSES)}"
                )
            if "qty_needed" in row:
                _assert_non_negative_number(
                    row.get("qty_needed"),
                    f"items[{idx}].qty_needed",
                    allow_none=(st in {"verify_stock", "return_pending"}),
                )

        if schema_str == "the project-physical-inventory-ledger-v1":
            shortfalls = parsed_mapping.get("shortfalls", [])
            if not isinstance(shortfalls, list):
                raise PublicFirewallViolation("shortfalls must be a list")
            for idx, s_row in enumerate(shortfalls):
                if not isinstance(s_row, Mapping):
                    raise PublicFirewallViolation(f"shortfalls[{idx}] must be an object")
                _assert_allowed_keys(s_row, set(ALLOWED_SHORTFALL_KEYS), f"shortfalls[{idx}]")
                for sk in ("sku", "item", "room", "unit", "uom", "stock_status", "notes_en", "notes_es"):
                    if sk in s_row:
                        _assert_scalar_string(s_row[sk], f"shortfalls[{idx}].{sk}")
                st = str(s_row.get("stock_status") or "").strip()
                if st not in ALLOWED_PUBLIC_STOCK_STATUSES:
                    raise PublicFirewallViolation(f"shortfalls[{idx}] invalid stock_status {st!r}")
                for qk in ("delivered_qty", "needed_qty", "shortfall_qty"):
                    if qk not in s_row:
                        raise PublicFirewallViolation(f"shortfalls[{idx}] missing required quantity operand {qk!r}")
                    _assert_non_negative_number(s_row[qk], f"shortfalls[{idx}].{qk}")
                expected_sf = float(s_row["needed_qty"]) - float(s_row["delivered_qty"])
                if expected_sf < -1e-6 or abs(expected_sf - float(s_row["shortfall_qty"])) > 1e-6:
                    raise PublicFirewallViolation(
                        f"shortfalls[{idx}] arithmetic mismatch: needed_qty ({s_row['needed_qty']}) - "
                        f"delivered_qty ({s_row['delivered_qty']}) != shortfall_qty ({s_row['shortfall_qty']})"
                    )

            ret_watch = parsed_mapping.get("return_watch", [])
            if not isinstance(ret_watch, list):
                raise PublicFirewallViolation("return_watch must be a list")
            for idx, r_row in enumerate(ret_watch):
                if not isinstance(r_row, Mapping):
                    raise PublicFirewallViolation(f"return_watch[{idx}] must be an object")
                _assert_allowed_keys(r_row, set(ALLOWED_RETURN_WATCH_KEYS), f"return_watch[{idx}]")
                for sk in ("sku", "item", "room", "unit", "uom", "delivered_date", "ordered_date", "return_deadline_status", "todoist_id", "stock_status", "notes_en", "notes_es"):
                    if sk in r_row:
                        _assert_scalar_string(r_row[sk], f"return_watch[{idx}].{sk}")
                if "return_by_date" in r_row:
                    _assert_scalar_string(r_row["return_by_date"], f"return_watch[{idx}].return_by_date", allow_none=True)
                st = str(r_row.get("stock_status") or "").strip()
                if st not in ALLOWED_PUBLIC_STOCK_STATUSES:
                    raise PublicFirewallViolation(f"return_watch[{idx}] invalid stock_status {st!r}")
                if "qty" in r_row:
                    _assert_non_negative_number(r_row["qty"], f"return_watch[{idx}].qty", allow_none=True)

        text_to_scan = json.dumps(parsed_mapping, ensure_ascii=False, allow_nan=False)
        _scan_text_against_airlock_regexes(text_to_scan)
    else:
        raw_text = str(payload_or_text)
        cleaned = _strip_comments_symmetrically(raw_text) if strip_comments else raw_text
        _scan_text_against_airlock_regexes(cleaned)

    return {"ok": True, "airlock_verified": True}


def export_public_bom(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """Export ONLY zero-price physical stock quantities & statuses; fail closed on any leak."""
    if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes)):
        raise PublicFirewallViolation("rows must be a list/sequence of item objects")
    sanitized: List[Dict[str, Any]] = []
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise PublicFirewallViolation(f"Row #{idx} must be an object")
        if any(
            k in row
            for k in (
                "entry_kind", "worker", "hourly_rate", "billable_hours",
                "reimbursement_amount", "milestone_id", "base_contract_amount",
            )
        ):
            raise PublicFirewallViolation(
                f"Row #{idx} is a Private payroll or subcontractor record and cannot enter public crew BOM"
            )
        # Enforce exact positive scalar allowlists on ALL string & quantity fields BEFORE precedence or conversion!
        for str_field in ("sku", "item", "room", "unit", "uom", "qty_unit", "stock_state", "stock_status", "notes_en", "notes_es", "notes_ru"):
            if str_field in row and row[str_field] is not None and type(row[str_field]) is not str:
                raise PublicFirewallViolation(
                    f"rows[{idx}].{str_field} must be a plain str (got {type(row[str_field]).__name__})"
                )

        for q_field in ("qty_needed", "qty"):
            if q_field in row and row[q_field] is not None:
                qv = row[q_field]
                if type(qv) not in (int, float, str, Decimal):
                    raise PublicFirewallViolation(
                        f"rows[{idx}].{q_field} must be int, float, str, or Decimal (got {type(qv).__name__})"
                    )
                try:
                    qd_check = _dec(qv, None)
                except ValueError as exc:
                    raise PublicFirewallViolation(f"rows[{idx}].{q_field} invalid numeric value {qv!r}") from exc
                if qd_check is None or qd_check < Decimal("0"):
                    raise PublicFirewallViolation(f"rows[{idx}].{q_field} must be finite and >= 0 (got {qv!r})")

        state = _normalize_stock_state(row.get("stock_state"))
        pub_status = (row.get("stock_status") or PUBLIC_STATUS_MAP.get(state, "verify_stock")).strip()
        raw_qty = row.get("qty_needed") if row.get("qty_needed") is not None else row.get("qty")
        qty_out: Optional[Union[int, float]]
        if raw_qty is None:
            qty_out = None
        else:
            q_dec = _dec(raw_qty, None)
            assert q_dec is not None
            qty_out = int(q_dec) if q_dec == q_dec.to_integral_value() else float(q_dec)

        clean_row: Dict[str, Any] = {
            "sku": (row.get("sku") or "").strip(),
            "item": (row.get("item") or "").strip(),
            "room": (row.get("room") or "general").strip(),
            "qty_needed": qty_out,
            "unit": _get_uom(row, default="ea"),
            "stock_status": pub_status,
        }
        for nk in ("notes_en", "notes_es", "notes_ru"):
            if nk in row and row[nk] is not None and row[nk].strip():
                clean_row[nk] = row[nk].strip()
        sanitized.append(clean_row)

    out = {"schema": "the project-public-zero-price-bom-v2", "items": sanitized}
    validate_public_airlock_payload(out)
    return out


# ---------------------------------------------------------------------------
# CLI Entrypoint (Supports `--input -` stdin for Read-Only Sandbox Runs)
# ---------------------------------------------------------------------------


def _read_cli_input(input_arg: str) -> str:
    if input_arg == "-":
        return sys.stdin.read()
    return Path(input_arg).read_text(encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="Emit JSON (default).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_uni = sub.add_parser("unified-ledger", help="Summarize Private Payroll + Subcontracts + Materials + Tax Basis")
    p_uni.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_uni.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")
    p_uni.add_argument("--as-of-date", default=None)

    p_memo = sub.add_parser("validate-memo", help="Format & validate property-tagged payment memo")
    p_memo.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_memo.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")

    p_stick = sub.add_parser("stick-yield", help="Compute 1D stick cut yield from JSON input")
    p_stick.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_stick.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")

    p_surf = sub.add_parser("surface-takeoff", help="Compute 2D surface/box/sheet takeoff from JSON input")
    p_surf.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_surf.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")

    p_orth = sub.add_parser("orthogonal-run", help="Compute 3D orthogonal cable/pipe run footage")
    p_orth.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_orth.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")

    p_rec = sub.add_parser("reconcile-stock", help="Reconcile 5-state stock & return-by alerts")
    p_rec.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_rec.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")
    p_rec.add_argument("--as-of-date", default=None)

    p_priv = sub.add_parser("private-accounting", help="Summarize Private Schedule E material rows (v1 compatible)")
    p_priv.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_priv.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")

    p_pub = sub.add_parser("export-public-bom", help="Export zero-price public BOM (exits 2 on any leak)")
    p_pub.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_pub.add_argument("--input", required=True, help="Path to JSON file or '-' for stdin")

    p_val = sub.add_parser("validate-airlock", help="Validate public JSON or HTML/MD against Private airlock (exits 2 on leak)")
    p_val.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Emit JSON (default).")
    p_val.add_argument("--input", required=True, help="Path to JSON/HTML/MD file or '-' for stdin")

    args = ap.parse_args(argv)
    raw_text = _read_cli_input(args.input)

    try:
        if args.cmd == "validate-airlock":
            if args.input != "-" and Path(args.input).suffix.lower() == ".json":
                res = validate_public_airlock_payload(parse_json_strict(raw_text))
            else:
                res = validate_public_airlock_payload(raw_text)
        else:
            payload = parse_json_strict(raw_text)
            if args.cmd == "unified-ledger":
                res = summarize_unified_renovation_ledger(payload, as_of_date=args.as_of_date)
            elif args.cmd == "validate-memo":
                res = format_and_validate_payment_memo(**payload)
            elif args.cmd == "stick-yield":
                res = compute_1d_stick_yield(**payload)
            elif args.cmd == "surface-takeoff":
                # Caller boundary: quantities are pure arithmetic; a selected-material policy is assessed here
                # only with explicit scope + source/revision, and a missing policy is reported as unassessed.
                takeoff = dict(payload)
                scope = takeoff.pop("scope", None)
                policy = takeoff.pop("material_policy", None)
                material_thickness = takeoff.pop("material_thickness_in", None)
                res = compute_2d_surface_takeoff(**takeoff)
                res["material_policy"] = assess_material_policy(
                    str(takeoff.get("material_spec") or ""), scope=scope, policy=policy,
                    material_thickness_in=material_thickness)
            elif args.cmd == "orthogonal-run":
                res = compute_orthogonal_run_footage(**payload)
            elif args.cmd == "reconcile-stock":
                if args.as_of_date and "as_of_date" not in payload:
                    payload = dict(payload, as_of_date=args.as_of_date)
                res = reconcile_inventory_and_returns(**payload)
            elif args.cmd == "private-accounting":
                res = summarize_private_rental_accounting(payload if isinstance(payload, list) else payload["rows"])
            elif args.cmd == "export-public-bom":
                res = export_public_bom(payload if isinstance(payload, list) else payload["rows"])
            else:
                return 1
    except PublicFirewallViolation as exc:
        sys.stderr.write(f"FIREWALL BLOCKED (exit 2): {exc}\n")
        return 2

    print(json.dumps(res, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
