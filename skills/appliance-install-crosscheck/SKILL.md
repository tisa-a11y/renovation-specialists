---
name: appliance-install-crosscheck
description: >-
  [Renovation] Look up exact make-and-model installation manuals and cross-check cutouts, clearances, utilities, and venting against room datums. Use before answering any appliance-dependent question. Look up the manual for the exact model every time.
version: 2026-11-30-r7
allowed-tools: drive google
---
# Master OEM Appliance Manual & Clearance Cross-Check Specialist Suite
Version: 2026-11-30-r7

## Overview (What This Skill Is For)

- **Plain-English purpose:** Enforces primary-source manufacturer **Installation Manual** verification (`appliances-and-roughin-gates` Suite -> `oem-appliance-clearances`) across alcove cutouts, `90°` door swings, island-trim noncombustible rear walls, utility pockets, and bare-subfloor (`+t`) datum conversions.
- **How it triggers:** Automatically applies whenever any framing, cabinetry, electrical, plumbing, gas, or venting question depends on an appliance or plumbing fixture.
- **Project-Context Isolation:** Locked project appliance catalogs live exclusively in `work-control/project-context/*-appliances.json` (and arbitrary models pass via `--spec-json` or `--catalog-json`). Stricter of the OEM manual and local SF code governs.

## 1. Turn-1 Specialist Brain Hydration & Calculator

```bash
python3 work-control/specialist_suite.py brief appliance-install-crosscheck --json
python3 ".agents/skills/appliance-install-crosscheck/scripts/appliance_clearance_crosscheck.py" --model 30-in pro gas range --width 30.0 --height 36.0 --depth 25.0 --door-swing-clear 48.0 --noncombustible-rear --hood-aff 68.0 --subfloor-t 0.75 --json
```

## 2. Core Verification Gates

1. **Exact Rating-Plate SKU & Installation Guide First:** Never release rough-in marks from brand + nominal width; inspect the official Installation Guide for rear gas/plug pocket bounds, cord count (`1` vs `2`), and island-trim rear-wall rules.
2. **Dual-Datum (`AFF` vs `Subfloor +t`) & Adjacent-Wall Swings:** Convert heights explicitly (`H_subfloor = H_AFF + t`), verify `>= 90°` fridge/laundry door opening past casings/pulls, and label intentional owner mounting choices `OWNER DEVIATION - LOCKED`.

See [references/oem-manual-verification-and-datum-playbook.md](references/oem-manual-verification-and-datum-playbook.md) for the complete multi-trade trap guide.
