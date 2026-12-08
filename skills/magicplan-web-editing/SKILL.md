---
name: magicplan-web-editing
description: >-
  [Renovation] Read, duplicate, edit, and export floor plans, recessed wall objects, and room elevations in Magicplan App, Cloud, or API. Use when checking room geometry or editing working copies. Work on a duplicate. Do not edit original contractor scans.
version: 2026-12-04-r1
owner: tisa
allowed-tools: drive google web_browser_agent
---
# Renovation - Magicplan Floor Plan and Elevation Editing
Version: 2026-12-04-r1

## For Tisa (What This Skill Is For)

- **Plain-English purpose:** Guides accurate reading, duplicating, wall-elevation modeling (including recessed niches, counters, upper cabinets, and stairs), and exporting in [Magicplan Cloud](https://cloud.magicplan.app/) and the Magicplan iOS app.
- **How it triggers:** Invoke `@magicplan-web-editing` whenever reading room geometry from a project's Magicplan plan or building/exporting floor plans and elevations. The plan to use comes from the project's governing record (project binding below), never from this skill. *Example:* Unit 4's master is `abb2d2c6-aa1c-4a88-a57e-1260847b6410`, per its project record.
- **Safety boundary:** Never edits an original contractor scan or baseline master without duplicating a dated working copy first, never puts Magicplan credentials into docs or chats, never enters account sign-in secrets directly, and verifies scan dimensions against field tape measurements.

## When to Use

- Extracting wall lengths, openings, casing clearances, and `distance_to_floor` values for room `SPEC.md`, `millwork-paneling-moulding`, or `cabinet-schedule`.
- Modeling recessed niches (pie safes, medicine cabinets, shower niches), upper cabinets, step-downs, or stairs in Magicplan.

## Project binding (resolve first)

From the project's governing record (renovation-governing-docs), resolve: the project and master plan ID, the current working-copy ID and its relationship to the master, the source revision or date, the units, and the vertical datum. If any is missing, say so and leave the dependent geometry unresolved; don't fall back to another project's plan. Keep original scans unchanged and record which working copy each edit or export came from.

## Core Steps

1. **Choose the Cleanest Supported Route & Duplicate First:**
   - Duplicate the plan into `<unit> working copy <YYYY-MM-DD>` before any edit, and never edit the same project on two devices simultaneously.
   - Remember API/MCP routes read geometry (`plan_detail.magicplan_format_xml`) and manage exports/reports, whereas drawing walls, openings, and wall objects happens in the iOS app or `cloud.magicplan.app` editor.

2. **Model Elevations & Recessed Builds Accurately:**
   - Work in **Elevation View** for wall cabinets, counters (`Width = run`, `Height = slab thickness`, `Distance to Floor = counter height`), and wall items, and enable per-wall `Display elevation in report` before PDF export.
   - Model recessed niches (pie safe, shower niche) as **Type = Wall custom objects** (or wall-mounted catalog cabinets with `Distance to floor` + `RECESSED` Text Box), never as wall jogs or tiny filler rooms that distort floor area and cut floor-to-ceiling.
   - Verify datum (`renovation-governing-docs`: subfloor vs. AFF) before entering `Distance to floor`.

3. **Verify Against Field Tape & Confirm Export Delivery:**
   - Check at least one wall readout against a verified field tape measurement (`field tape governs over LiDAR scan`). That is a spot check, not proof of the rest: resolve each changed or affected object, height, orientation and export against its own evidence.
   - Enable Export File Versioning (or rename exports) so new PDFs/SVGs do not silently overwrite prior revisions; pair any dimensionless DXF export with a dimensioned Report/Sketch PDF.

More methods (recessed objects, stairs and step-downs, mirroring, openings and statistics, export versioning, honest annotations), dated 2026-10-27: [references/magicplan-building-methods-2026-10-27.md](references/magicplan-building-methods-2026-10-27.md).

## Gotchas

- Re-check `Distance to floor` after using `Apply measures to...` on upper cabinets, and put mounted heights directly in 2D labels (`e.g., open shelves, 43 in AFF`) since 2D plan view draws wall objects at floor level.
