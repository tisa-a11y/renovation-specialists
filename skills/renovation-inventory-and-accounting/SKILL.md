---
name: renovation-inventory-and-accounting
description: >-
  [Renovation] Reconcile Private renovation payroll, subcontractor milestones, material inventory, return alerts, IRS rental basis, and 1D/2D/3D takeoffs. Use for cost ledgers, cut/box math, or crew BOM exports. Do not expose Private figures or spend money without explicit project owner approval.
version: 2026-12-04-r2
pack: the project owner-renovation-specialists
allowed-tools: drive
---
# Renovation Accounting, Payroll, Subcontracts & Deterministic Inventory
Version: 2026-12-04-r2

## Overview (What This Skill Is For)

- **Plain-English purpose:** Unifies Private renovation cost & IRS tax-basis accounting — **crew payroll shifts/draws (`@payroll`), licensed subcontractor milestones/retentions, material receipts/returns/refunds, and `@rebate-reservation-guard` holds** — with a deterministic **1D/2D/3D takeoff calculator** and a fail-closed **One-Way Private -> Public Crew Airlock** (`scripts/renovation_accounting.py`).
- **How it triggers:** Invoke `@renovation-inventory-and-accounting` when totaling the project renovation costs (materials + crew payroll + subcontracts), checking IRS Schedule E / 27.5-yr / 5-yr / common-area basis, validating payment memos, computing stick/tile/wire takeoffs, auditing cross-room stock & `return_by_date` alerts, or exporting zero-price BOMs to `<room>-plan-data.json` and `work-control/the project-PHYSICAL-INVENTORY-LEDGER.{json,md}`.
- **Safety boundary:** Harmonizes with `@payroll` (`PRIVATE_PAYROLL_LEDGER_ID`), `@the project-materials-procurement`, `@the project-materials-and-orders`, and `@rebate-reservation-guard`. Separates `property_unit` (`"the project"`) from measurement `uom` (`"box"`, `"ft"`), treats `unknown` stock/hours/prices strictly as `unknown` (never `0`), never prorates property/unit splits by guess, keeps all dollar figures, wage rates, and receipts inside the project owner's `Private` folder (`DRIVE_FILE_ID`), and **does not send money, place orders, or export Private data to crew views**.

## 1. Zero Mental Math — Run `scripts/renovation_accounting.py`

Run the standard-library CLI (`Decimal` cent-exact math; Python 3.9 + 3.14 compatible; accepts `--input <file>` or `--input -` stdin). Full JSON contracts live in [`references/accounting-and-payroll-schema.md`](references/accounting-and-payroll-schema.md):

```bash
python3 ~/Agent-Skills/skills/renovation-inventory-and-accounting/scripts/renovation_accounting.py <subcommand> --input <payload.json_or_->
```

- **`unified-ledger`:** Rolls up Private `payroll_entries[]` + `subcontractor_contracts[]` + `material_receipts[]` by `property_unit`, room, trade, per-property worker balance, and CPA/IRS tax category while surfacing unknown entries, paid-note/zero-paid conflicts, mixed overbilling, missing CA lien waivers, rebate risks, and pending refunds.
- **`validate-memo`:** Formats and validates property-tagged payment memos per the project owner's Nov 29, 2026 `@payroll` rule (`the field lead` personal payee / `Lead Timesheet`, blocking withdrawn business names, verified contiguous or discontinuous calendar `service_period` dates, mandatory `property_address` + verified multi-property hours & dollar splits, description-first truncation).
- **`stick-yield`:** Deterministic First-Fit-Decreasing (FFD) 1D stick heuristic (`stock_length_in`, `kerf_in=0.125`, `miter_allowance_in`, `end_trim_allowance_in`, subtracting separating saw kerf on `physical_offcut_in >= 12"`).
- **`surface-takeoff`:** Net 2D sq ft minus openings, explicit `waste_pct`, whole carton/sheet ceiling rounding. Quantities are project-neutral: any otherwise valid material, including `5/8"` drywall, is computed. An optional caller `scope` (`project` + `assembly`), `material_policy` (the same `project` + `assembly`, `selected_material`, `source`, `revision`, `selected_thickness_in`) and `material_thickness_in` return a **thickness-only** `material_policy.state`: `thickness_match` / `thickness_mismatch`. Both thicknesses must be explicit positive finite numbers of inches; material labels stay verbatim metadata and are never parsed for a dimension. Anything missing, invalid or out of scope is `unassessed` (never an invented pass). Material identity, other requirements, assembly suitability and policy-source verification are never assessed (`not_assessed`).
- **`orthogonal-run`:** Orthogonal Manhattan cable/pipe cut length (`|Δx|+|Δy|+|Δz|`, rejecting diagonal shortcuts) + `project subpanel` `36"` tail + `10"` box tails + pull slack.
- **`reconcile-stock`:** Reconciles 5 physical stock states across rooms with named `lot_id` isolation, un-lotted room consumption drawdown, and `uom` compatibility (`purchased != verified_on_site`, `unknown != 0`) and flags strict ISO `return_by_date` deadlines (`OVERDUE`, `URGENT_7D`, `UPCOMING_14D`, `MISSING_DEADLINE`).
- **`export-public-bom` & `validate-airlock`:** Enforces strict schema whitelists across BOM exports, Tier A ledgers (including pool/shortfall sum checks), and canonical the project `<room>-plan-data.json` files; rejects unclosed HTML comments/divs and CSS `display` overrides on `#agent-brief`; and scans unescaped/tag-stripped visible text (`on_site | verify_stock | to_buy | return_pending`), exiting `2` fail-closed on **any** `$` character, USD figure, wage/salary, `Card-XXXX`/transfer confirmation, retired subpanel code, or Private Drive ID.

## 2. Unified Private Cost, Payroll & Tax-Basis Rules (`Private/` Only)

1. **Payroll & Crew Labor (`@payroll` Harmony — Never Sends Money):**
   - Separate `hourly_shift` (`billable_hours * hourly_rate`), `draw_or_advance` (scoped per `(worker, property_unit)` so draws never cross buildings), `lump_sum_fee`, `bonus`, `material_reimbursement` (`reimbursement_amount` deduplicated via `linked_receipt_id` against `material_receipts[]` and tracked in worker owed balance), and `owner_sweat_equity` (`0.00` IRS basis).
   - Require explicit positive `paid_amount` on paid statuses; keep unsplit shifts in `unit unverified — needs split` / `Mixed / Unassigned`.
2. **Licensed Subcontractor Milestones, Retentions & Waivers:**
   - Track `owed_now_total`, `unbilled_remaining_total`, `retention_withheld_to_date_total`, the project owner-approved vs. pending change orders, permit `finaled` status, and California Civil Code §§8132–8138 progress & final lien waivers (including zero-retention final payments).
3. **5-State Material Inventory, Return Deadlines & Verified Refunds:**
   - Deduct refunds from net cost basis **only** when `refund_status` is `refund_verified` **and** `actual_refund_amount` is verified; unverified returns deduct `0.00`.
4. **Rebate Protection & CPA / IRS Rental Tax Categories (Across All 3 Streams):**
   - Enforce `@rebate-reservation-guard` and apply `capital_improvement_27_5yr`, `appliances_equipment_5yr`, `current_year_repair_maintenance` (gut-remodel CPA flag), `building_common_area_split` (`0 < allocation_pct <= 100` + explicit `allocated_target_unit`), `de_minimis_safe_harbor`, and `tools_and_consumables` uniformly across payroll, subcontracts, and materials.

## 3. One-Way Private -> Public Crew Airlock

Before updating any shared `<room>-plan-data.json`, `the project-PHYSICAL-INVENTORY-LEDGER.{json,md}`, or Crew Wiki page, pass BOM data through `export-public-bom` and `validate-airlock`.
