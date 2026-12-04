---
name: appliance-install-crosscheck
description: >-
  [Renovation] Look up exact make-and-model installation manuals and cross-check cutouts, clearances, utilities, and venting against room datums. Use before answering any appliance-dependent question. Look up the manual for the exact model every time.
version: 2026-12-04-r1-public
allowed-tools: drive google
---
# Master OEM Appliance Manual & Clearance Cross-Check Specialist Suite
Version: 2026-12-04-r1-public

## Overview (What This Skill Is For)

- **Plain-English purpose:** Enforces primary-source manufacturer **Installation Manual** verification (`appliances-and-roughin-gates` Suite -> `oem-appliance-clearances`) across alcove cutouts, `90°` door swings, island-trim noncombustible rear walls, utility pockets, and bare-subfloor (`+t`) datum conversions.
- **How it triggers:** Automatically applies whenever any framing, cabinetry, electrical, plumbing, gas, or venting question depends on an appliance or plumbing fixture.
- **Project-Context Isolation:** Locked project appliance catalogs live exclusively in `work-control/project-context/*-appliances.json` (and arbitrary models pass via `--spec-json` or `--catalog-json`). Stricter of the OEM manual and local SF code governs.

## 1. Turn-1 Specialist Brain Hydration & Calculator

```bash
python3 work-control/specialist_suite.py brief appliance-install-crosscheck --json
python3 ".agents/skills/appliance-install-crosscheck/scripts/appliance_clearance_crosscheck.py" --model "<selected SKU>" --spec-json '{"model": "<selected SKU>", "min_alcove_width_in": <manual>, "min_alcove_height_in": <manual>, "min_alcove_depth_in": <manual>, "min_door_swing_clear_in": <manual>, "requires_noncombustible_rear_wall": <manual true|false>, "min_hood_bottom_aff_in": <manual>, "max_hood_bottom_aff_in": <manual>, "source_manual": "<manual title, revision, page>"}' --width <measured> --height <measured> --depth <measured> --door-swing-clear <measured> [--noncombustible-rear] [--hood-aff <planned>] --subfloor-t <measured> --json
```

Every `<...>` value comes from the selected model's installation manual (the spec) or the measured site (the alcove). The project's appliance catalog can supply the spec instead: `--catalog-json <project appliance catalog> --model <SKU>`. Supply every manual minimum that applies: the checker reads a missing minimum as 0, so an omitted value is not checked, and that is not a pass.

## 2. Core Verification Gates

1. **Exact Rating-Plate SKU & Installation Guide First:** Never release rough-in marks from brand + nominal width; inspect the official Installation Guide for rear gas/plug pocket bounds, cord count (`1` vs `2`), and island-trim rear-wall rules.
2. **Dual-Datum (`AFF` vs `Subfloor +t`) & Adjacent-Wall Swings:** Convert heights explicitly (`H_subfloor = H_AFF + t`), verify `>= 90°` fridge/laundry door opening past casings/pulls, and label intentional owner mounting choices `OWNER DEVIATION - LOCKED`.

See [references/oem-manual-verification-and-datum-playbook.md](references/oem-manual-verification-and-datum-playbook.md) for the complete multi-trade trap guide.
