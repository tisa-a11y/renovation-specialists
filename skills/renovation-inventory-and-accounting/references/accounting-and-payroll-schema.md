# Renovation Accounting, Payroll, Subcontractor & Airlock Schema Reference

Version: `2026-11-30-r7` · Canonical Script: `scripts/renovation_accounting.py`

> **Strict Privacy Boundary:** All live ledgers, wage rates, payment confirmations, subcontractor contracts, store receipts, and IRS Schedule E / Form 4562 schedules live **exclusively** inside the project owner's Private Google Drive folder (`https://drive.google.com/drive/folders/DRIVE_FILE_ID`, including Private Labor Sheet `PRIVATE_PAYROLL_LEDGER_ID`). Every example below uses synthetic placeholders (`EXAMPLE_*`).

---

## 1. Unified Private Ledger Input Schema (`unified-ledger`)

Use **`property_unit`** for the building apartment/suite (`"the project"`, `"Common Area"`) and **`uom`** for physical measurement units (`"box"`, `"sheet"`, `"ft"`, `"ea"`). `parse_json_strict()` rejects duplicate JSON keys and non-finite `NaN`/`Infinity` constants.

```json
{
  "payroll_entries": [
    {
      "period_id": "EXAMPLE_PAY_001",
      "service_period": "2026-11-14 to 2026-11-20",
      "worker": "the field lead",
      "entry_kind": "hourly_shift",
      "property_address": "the active project",
      "property_unit": "the project",
      "room": "bathroom",
      "trade": "carpentry",
      "recorded_hours": "10.0",
      "billable_hours": "10.0",
      "hourly_rate": "EXAMPLE_RATE",
      "paid_amount": "0.00",
      "payment_status": "owed",
      "note_title": "",
      "note_body": "",
      "tax_category": "capital_improvement_27_5yr",
      "source": "EXAMPLE_TIMESHEET_001"
    }
  ],
  "subcontractor_contracts": [
    {
      "contract_id": "EXAMPLE_SUB_001",
      "vendor": "EXAMPLE_HVAC_CONTRACTOR",
      "trade": "hvac",
      "property_address": "the active project",
      "property_unit": "the project",
      "room": "hvac",
      "base_contract_amount": "EXAMPLE_BASE_AMOUNT",
      "change_orders": [
        {"id": "CO-1", "amount": "EXAMPLE_CO_AMOUNT", "approved_by_tisa": true}
      ],
      "retention_pct": 10.0,
      "permit_required": true,
      "permit_status": "active",
      "tax_category": "capital_improvement_27_5yr",
      "rebate_program": "BayREN_BAMBE",
      "rebate_reservation_status": "reservation_approved",
      "milestones": [
        {
          "milestone_id": "M1_DEPOSIT",
          "kind": "deposit",
          "scheduled_amount": "EXAMPLE_DEPOSIT",
          "paid_amount": "EXAMPLE_DEPOSIT",
          "payment_status": "bank_confirmed_paid",
          "conditional_progress_waiver": true
        }
      ]
    }
  ],
  "material_receipts": [
    {
      "receipt_id": "EXAMPLE_RECEIPT_001",
      "property_address": "the active project",
      "property_unit": "the project",
      "room": "bathroom",
      "sku": "AO-0025",
      "item": "3x6 Ice White Ceramic Wall Tile",
      "qty": 5,
      "uom": "box",
      "unit_price": "EXAMPLE_UNIT_PRICE",
      "tax_and_delivery": "EXAMPLE_TAX",
      "stock_state": "verified_on_site",
      "return_by_date": "2026-12-20",
      "refund_status": "none",
      "rebate_program": "none",
      "rebate_reservation_status": "not_applicable",
      "tax_category": "capital_improvement_27_5yr"
    }
  ]
}
```

---

## 2. Stream A: `@payroll` Schema Harmony & Guardrails

| Field / Enum | Allowed Values & Exact Behavior |
| :--- | :--- |
| **`entry_kind`** | `hourly_shift` (`billable_hours * hourly_rate`), `draw_or_advance` (progress draw scoped strictly to `(worker, property_unit_bucket)` in `by_worker_and_property` so draws on Property B never cancel unpaid labor on Property A), `lump_sum_fee`, `bonus`, `material_reimbursement` (`reimbursement_amount` or `agreed_amount`; deduplicated via `linked_receipt_id` when the underlying receipt is also in `material_receipts[]`, and tracked in worker `unpaid_reimbursements` / `net_owed`), `owner_sweat_equity` (forced `0.00` basis per IRS Pub 527). |
| **`payment_status` & Explicit `paid_amount`** | `bank_confirmed_paid`, `notes_reported_paid`, `payment_in_process`, `owed`, `unverified`. Paid statuses require an explicit finite positive `paid_amount` (`0`, `null`, or `"unknown"` never fabricates settlement); conversely, a positive `paid_amount` on an `"owed"`/`"unverified"` or incomplete/unknown entry logs in `exceptions.payment_status_conflicts[]` so partial payments never vanish silently. |
| **`Unknown != Zero` Rule** | Missing or `"unknown"` `service_period`, `billable_hours`, `hourly_rate`, `qty`, or `unit_price` sets `has_incomplete_unknown_entries: true` and logs in `exceptions.unknown_or_unverified_entries[]` — never coerced to zero. Pre-purchase unpriced quotes/contracts still run `@rebate-reservation-guard` (`HOLD_UNTIL_RESERVATION_APPROVED`). |
| **Paid-Title Conflict Override** | If `note_title` or `payment_status` claims `PAID` while `note_body` contains intended/future language (`will send`, `intended`, `tomorrow`, `not yet sent`), status downgrades to `unverified` and logs once in `exceptions.payment_status_conflicts[]`. |
| **Payment Memo (`validate-memo`)** | Enforces exact full personal payee naming (`<Payee> Timesheet`, rejecting withdrawn DBA names or single-word partial names), verified contiguous or discontinuous calendar `service_period` dates (e.g. `"Nov 14-16 & Nov 19, 2026"`, rejecting `"unknown"`, invalid dates, and `transfer_date` substitution), mandatory `property_address` + verified hours and split amounts across multi-property work, truncating `work_description` first if `max_chars` is exceeded. |

---

## 3. Stream B & Stream C: Subcontractors, 5-State Inventory, Returns & Rebates

1. **Subcontractor Milestones, Retentions & CA Lien Waivers (`CA Civil Code §§8132–8138`):**
   - Reports `owed_now_total`, `unbilled_remaining_total`, `retention_withheld_to_date_total` (actual progress withheld minus released), and `retention_held_total` (contract target minus released).
   - Catches mixed overbilling (`sum(max(scheduled, paid)) > approved_contract_total`), missing conditional progress waivers, and premature final/substantial-completion or retention payments when `permit_status != "finaled"` or final waivers are absent (even on zero-retention contracts).
2. **5-State Physical Inventory (`+ unknown`) & Lot Isolation:**
   - Enforces measurement-unit (`uom`) compatibility (with optional `pack_size` + `pack_uom` conversion), isolates explicit named `lot_id` consumption while allowing un-lotted `installed_in_room` consumption to draw down general/lotted on-site stock, and keeps `public_status: "verify_stock"` whenever uncounted `unknown` stock or uncounted `purchased` deliveries exist below requirement.
   - Deducts refunds from verified cost/tax basis **only** when `refund_status` is `refund_verified` (`settled`) **and** an explicit `actual_refund_amount` is supplied; unverified returns deduct `0.00` and stay in `refunds_pending[]`.

---

## 4. CPA / IRS Rental Tax Categorization (Uniform Across All 3 Streams)

All CPA guards execute uniformly across `payroll_entries`, `subcontractor_contracts`, and `material_receipts`:
- `capital_improvement_27_5yr`, `appliances_equipment_5yr`, `current_year_repair_maintenance` (flags `cpa_review_flags[]` on active gut-remodel units across any stream), `building_common_area_split` (requires `0 < allocation_pct <= 100` AND explicit `allocated_target_unit`), `de_minimis_safe_harbor`, `tools_and_consumables`, and `non_deductible_owner_sweat_equity`.

---

## 5. Deterministic 1D/2D/3D Takeoffs & One-Way Public Crew Airlock

- **`stick-yield`:** Deterministic First-Fit-Decreasing (FFD) heuristic; deducts separating saw `kerf_in` when computing `physical_offcut_in` for `reusable_offcuts_in`.
- **`export-public-bom` & `validate-airlock` (`--input <file>` or `--input -` stdin):** Validates BOM exports (`the project-public-zero-price-bom-v2`), Tier A ledgers (`the project-physical-inventory-ledger-v1`, including pool & shortfall sum checks), and canonical the project room plan/schedule JSONs (`schema_version` + `materials_bom[]` status checks); rejects unclosed HTML comments (`<!--`) and unclosed or CSS-visible (`style="display:block"`) `#agent-brief` divs; unescapes HTML entities; strips inline HTML tags; and exits `2` on **any** `$` character, USD amount, wage/salary, `Card-XXXX` / transfer confirmation, retired subpanel code, or Private Drive ID.
