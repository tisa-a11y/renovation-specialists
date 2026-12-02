---
name: builder-drawings
description: >-
  [Renovation] Produce 1:1 programmatic SVG and HTML-base PDF plans, elevations, sections, and rough-in mark sheets for the active project crews. Use when drawing site plans or cut maps. Do not include private costs or retired dimensions.
version: 2026-11-29-r4
---
# Builder-Readable Drawings & One-Data-In Auto-PDF Sheets
Version: 2026-11-29-r4

## For the owner (What This Skill Is For)

- **What it is for:** Produce crystal-clear, `1:1` (`scaleX === scaleY`) programmatic SVG drawings, cold-start rough-in playbooks, stick/slab cut maps, and paired single-language `_EN` and `_ES` Letter PDFs generated from **one canonical `<room>/<room>-plan-data.json` and one modular `.html` source** so field_lead and the crew can mark walls directly without guessing or subtracting.
- **How it loads:** Loads when producing or reviewing floor plans, wall elevations, blocking/rough-in diagrams, wire/pipe/duct routes, or crew PDFs (`HANDBOOK-READ-COMPLETE-2026-11-29-R9`).
- **Safety boundary:** Compute every technical drawing deterministically in SVG from verified JSON + `SPEC.md` + OEM manuals (`appliance-install-crosscheck`) + 2025 SF/CA code (`sf-code-check`), preserve SMB/Drive inodes in place, and **do not include private costs, currency-symbol symbols, retired `"retired 3-character panel code"` labels, or AI-hallucinated dimensional rasters**.

## 1. 3-Layer Architecture: Room Master Spec -> Wall-by-Wall Guided Plan -> Clean Per-Trade Reference PDFs (Zero Bulk Master Plans; Zero Hardcoded Crew/Dates)

1. **Single Canonical JSON Truth (`<room>/<room>-plan-data.json`):**
   - Pull all dimensions, `measure_boundary` tags, `status_sync` installed baseline, `active_holds`, `planned_wire_routes`, and BOM/cut schedules from the room's canonical JSON seed synced `1:1` with `<room>/SPEC.md` and `STATUS-NOW.md`.
   - Retire superseded numbers completely so a retired figure never reappears on any sheet.
2. **100% Programmatic `1:1` (`scaleX === scaleY`) SVG Only (Zero AI-Generated Technical Rasters):**
   - **Never** use diffusion/AI raster images for dimensional elevations, tile layouts, stick cut maps, wire routes, or construction stage sequences. Compute every shape, centerline, bore band, and dimension chain programmatically in SVG from `planData` + real camera photos from `<room>/reference-photos/`.
3. **HTML-Base Authoring & Headless Chrome `--print-to-pdf` (Replaces Legacy ReportLab):**
   - Every crew PDF renders from its canonical modular `.html` source (`plans/<slug>/index.html?print=1&snapshot=1&lang=en` and `&lang=es`, or paired `<Name>_R#_{EN,ES}.html` beside `<Name>_R#_{EN,ES}.pdf` on SMB) via headless Chrome `--print-to-pdf`. Edit the `.html` / `.json` source in place and re-render; move superseded PDFs to `<room>/_superseded/` and update `<room>/CURRENT.md` + `WORKING-VERSIONS.json` in place.

## 2. Orientation, Routing & Dimensioning Rules

1. **True Interior Face-On Right-Hand Orientation (Zero Mirror Flips):**
   - Draw every interior wall standing inside the room facing that wall (`Facing East: Left = North, Right = South`; `Facing North: Left = West, Right = East`; `Facing West: Left = South, Right = North`; `Facing South: Left = East, Right = West`) with explicit `← Cardinal | Cardinal →` edge badges, a room key plan, and a N/S/E/W compass rose.
2. **Dual Bare-Subfloor (`+t`) & Finished-Floor (`AFF`) Heights (Zero Mental Subtraction):**
   - State both heights side by side (`H_subfloor = H_AFF + t` with stated finish build-up `t`) and mark `Tape 0"` corner clearly. Mark unmeasured datums `VERIFY IN FIELD / VERIFICAR EN SITIO` with dashed provisional lines.
   - Tag every measurement with its explicit `measure_boundary` (`wall_to_wall`, `to_outer_casing`, `to_casing_edge`, `clear_between_casings`, `rough_opening`, `aff`, `subfloor`).
   - Continuous dimension strings must sum to the overall wall length within `<= 1/16"` (`check_interactive_plan_completeness.py`); label which flexible filler/bay absorbs field tolerance.
3. **True Orthogonal Wire, Pipe & Duct Routes + Pull Schedules:**
   - Never draw diagonal crow-flies lines across rooms. Show exact horizontal stud-bore bands, top-plate rise bays, flat-roof attic joist paths (`>= 1-1/2"` below roof deck, `0` roof screws), accessible J-Boxes, `1/16"` nail plates, box staples, red no-screw/no-box zones (full extents and datum from the active project overlay, including risers behind cabinet rails), Right-vs-Wrong collision cutaways, and a complete Wire Gauge / Jacket Color / Cut-Length / `LINE`-vs-`LOAD` / Sharpie-Tag schedule.

## 3. Sheet Types, Legibility & QA Before Issue

- **Strictly `1 Room + 1 Focused Job` (Zero Bulk `"Master Plans"` — Locked 2026-11-29 23:11 PT):** Never lump multiple rooms or unrelated trades into a cross-room `"Master Plan"` packet; issue separate 2-page `_EN` and `_ES` sheets per room and trade (`bathroom-electrical`, `bathroom-tile`, `bathroom-wainscot`, `unit subpanel`, etc.).
- **Clean Per-Trade Reference PDFs (`1` Wall/Section Per Page, Zero Multi-Trade Master Plans, Zero Hardcoded Crew Names/Dates):** Floor plan, Face-On wall elevation, Blocking & rough-in elevation, `1:1` stack cross-section, Right-vs-Wrong collision detail, and Left-to-Right tape mark / stick-cut schedule.
- **Print & Phone Legibility:** Crisp black/high-contrast linework (`>= 8pt` print text, heavy cut walls, medium fixtures, light dimension leaders, dashed hidden/provisional items) with a symbol legend and complete Title Block (address, sheet ID, Rev, date, `GOVERNING / DRAFT / SUPERSEDED`, active holds, and flagged owner deviations from OEM specs). Keep `_EN` and `_ES` PDFs in separate single-language files (English governs).
- **Mandatory Visual Page Inspection:** Rasterize every generated `_EN.pdf` and `_ES.pdf` page (`pdftoppm -png -r 150`) and inspect each page via `read_file` to verify `0` text overlaps, `0` clipped callouts, pure Spanish on `_ES`, `0` `"retired 3-character panel code"`, and `0` currency-symbol symbols before publishing.
