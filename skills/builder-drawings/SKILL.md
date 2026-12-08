---
name: builder-drawings
description: >-
  [Renovation] Produce the complete builder plan for a focused renovation job: equal-scale programmatic SVGs and separate EN/ES issued sheets from the resolved source. Use when drawing or revising plans, elevations or cut maps. Do not include private costs or retired dimensions.
version: 2026-12-08-r8
owner: tisa
---
# Builder-Readable Drawings: the Complete Builder Plan
Version: 2026-12-08-r8

## Overview (What This Skill Is For)

- **What it is for:** Produce the complete, readable builder plan for one room and one focused job: programmatic SVG drawings with true geometry, and separate `_EN` and `_ES` issued sheets rendered from the resolved editable source, so the lead builder and crew can mark and build directly without guessing or subtracting.
- **How it loads:** loads when producing or revising floor plans, wall elevations, blocking/rough-in diagrams, wire/pipe/duct routes, cut maps or crew sheets; nothing runs in the background.
- **Safety boundary:** Compute every technical drawing deterministically from verified source data, `SPEC.md`, OEM manuals (`appliance-install-crosscheck`) and current SF/CA code (`sf-code-check`); preserve SMB/Drive inodes in place; **do not include private costs, `$` symbols, retired `"D04"` labels, or AI-generated dimensional rasters**.

## 0. Where the builder plan fits

The products are **Builder Plan -> Guided Plan -> Interactive Plan built from the Guided Plan** (names and Guided Plan rules: `plan-producer` §0A) (`unit4-interactive-plan-builder` authors the last two). All three carry the same accepted facts, dimensions, tolerances and holds. Audience and medium are separate choices: a Builder Plan or a Guided Plan can be printed, issued as a PDF or viewed digitally.

- **This skill authors the builder plan:** the technical reference for a capable builder (coordinated geometry, dimensions, datums, details, materials and interfaces, schedules, tolerances, holds, issue identity). It identifies the details the Guided Plan will need to explain.
- **Specialists help create it.** Through `specialist-consultation`, bring in only the relevant design/trade specialists of this suite during authoring (proposed details, sequencing, tools/materials, likely mistakes, checks, diagram briefs), each with a bounded brief: room/plan IDs, source revisions, accepted decisions, measurements, unresolved facts, the requested output and its location. You keep integration ownership. **Accepted facts stay governed:** a specialist proposal that differs from an accepted decision, dimension, tolerance, connection or hold stays labelled PROPOSED, goes to its governing route (`renovation-governing-docs` / the owner), and is never integrated as accepted until that route accepts it; unresolved facts stay visibly unresolved.
- **Human-use rules:** load the relevant parts of `unit4-ux-ui-and-usability` before the first render, not after review.
- **Publication gate, save point, decisions:** per `plan-producer` §4 and §6 and the project overlay.
- **Front door: `plan-producer`** (reusable) holds where to build, the HTML source and PDF rebuild, save point, review and publish path and worker brief; a project's overlay (`<project>-plan-producer`) adds its repo, rulings and doc targets. Load them first; this skill keeps the drawing craft only.

## 1. Resolve the artifact, its source and its writes

1. **Resolve the requested artifact through the current mapping.** Identify the plan/drawing ID, room, trade and desired visible result, then find its real editable source through the project's current plan mapping (the backend source and the front door). Do not assume one `<room>/<room>-plan-data.json` per room: a room model, a plan-specific model and a derived static export are not interchangeable. Existing standalone static sources may have their own approved HTML/SVG chain; find it and its provenance, never infer an editable source from a PDF filename, and do not rewrite it into a new framework for uniformity.
2. **Diagnose the failing layer before editing.** A wrong dimension: is the accepted fact wrong, the wrong source selected, or correct data drawn wrong? A clipped label or hard-to-read sheet: local composition, a shared layout component or print styling? A stale PDF: missing export, cache, or a link to the wrong revision? Fix the responsible layer and propagate to its actual consumers; never change valid source data to compensate for a rendering error.
3. **Name the writes in the existing task record:** editable data and rendering sources with their current revision, shared components touched, derived outputs (guide/sheet views, `_EN`/`_ES` PDFs), current-link/version records (`<room>/CURRENT.md`, `WORKING-VERSIONS.json`) and published consumers. Use the current project’s supported writer and revision guards, as its governing record names them; write in place, keep stable IDs and preserve other owners’ edits.
4. **Retire superseded numbers completely** so a retired figure never reappears on any sheet; keep superseded PDFs per the plan's location: wiki `plans/<slug>/` plans keep history in git and their `SAVE-POINT.md`; older P-folder plans move superseded PDFs to `<room>/_superseded/` (nothing is deleted).
5. **Programmatic SVG with true geometry (no AI rasters):** compute every shape, centerline, bore band and dimension chain from the source data (plus real reference photos where useful), with equal X and Y scale (`scaleX === scaleY`). Equal digital scale preserves geometry; it does not make a sheet print life-size.
6. **Render through the existing path:** edit the modular `.html`/data source in place and re-render each affected issue (for example `plans/<slug>/index.html?print=1&snapshot=1&lang=en` / `&lang=es`, or paired `<Name>_R#_{EN,ES}.html` beside its PDF) with the maintained print route (headless Chrome `--print-to-pdf` today). Confirm the command against the current implementation before relying on it.

## 2. Orientation, Routing & Dimensioning Rules

1. **True Interior Face-On Right-Hand Orientation (Zero Mirror Flips):**
   - Draw every interior wall standing inside the room facing that wall (`Facing East: Left = North, Right = South`; `Facing North: Left = West, Right = East`; `Facing West: Left = South, Right = North`; `Facing South: Left = East, Right = West`) with explicit `← Cardinal | Cardinal →` edge badges, a room key plan, and a N/S/E/W compass rose.
2. **Dual Bare-Subfloor (`+t`) & Finished-Floor (`AFF`) Heights (Zero Mental Subtraction):**
   - State both heights side by side (`H_subfloor = H_AFF + t` with stated finish build-up `t`) and mark `Tape 0"` corner clearly. Mark unmeasured datums `VERIFY IN FIELD / VERIFICAR EN SITIO` with dashed provisional lines.
   - Tag every measurement in the plan DATA with its explicit `measure_boundary` (`wall_to_wall`, `to_outer_casing`, `to_casing_edge`, `clear_between_casings`, `rough_opening`, `aff`, `subfloor`). These tags never print on a sheet; the sheet says the same in plain words ("measured to the outside of the door casing") (`plan-producer` §4).
   - Continuous dimension strings must sum to the overall wall length within `<= 1/16"` (`check_interactive_plan_completeness.py`); label which flexible filler/bay absorbs field tolerance.
   - **What the chain must include:** every gap, reveal, caulk or expansion joint and scribe allowance (for example a 1/8" silicone joint at a tile stop comes out of the span); at an inside corner, the board thickness of the piece on the other wall (decide which wall's piece runs past and which butts into it, draw that corner once, and use the same decision on both walls' tables); the real width of casings and stops as installed.
3. **True Orthogonal Wire, Pipe & Duct Routes + Pull Schedules:**
   - Never draw diagonal crow-flies lines across rooms. Show exact horizontal stud-bore bands, top-plate rise bays, flat-roof attic joist paths (`>= 1-1/2"` below roof deck, `0` roof screws), accessible J-Boxes, `1/16"` nail plates, box staples, red no-screw/no-box zones (dimensions from the project's governing record; Unit 4: subpanel lock in `electrical/SPEC.md`, observed 2026-12-02), Right-vs-Wrong collision cutaways, and a complete Wire Gauge / Jacket Color / Cut-Length / `LINE`-vs-`LOAD` / Sharpie-Tag schedule.
4. **One fact, one value.** Each size (a casing width, a stile width, a span) is defined once in the source data and every sheet, table and note reads it from there. Never type a size twice; if two readings measure different things, print both with what each measures and which governs; a reading replaced by a governing one is retired (§1 rule 4), not printed.
5. **Status words mean what the owner decided.** `LOCKED` only where the owner's own ruling sets it (cite it in `SAVE-POINT.md`); an agent's reading, a designer pick or a working value is `RECOMMENDED` or `OPEN`; never use a status word for something else (for example `REC` must not mean both "recorded" and "recommended"). Measurements carry their source (measured, `VERIFY IN FIELD`), not status words.

## 3. Compose for human use before the first render

1. **Reader, purpose, area, medium, sheet size first.** A wall-marking sheet, a detail/cut map and an owner concept comparison are different artifacts.
2. **Select the drawings the job needs:** locator, plan/elevation, the relevant section/detail and the necessary schedule, plus neighbouring context where it prevents a collision or a mistaken orientation. **One room and one focused job** per issue; never lump rooms or unrelated trades into a "master plan" packet.
3. **Allocate sheet space deliberately:** the primary drawing dominant, callouts beside what they reference, leaders that do not cross dimensions, readable labels (`>= 8pt` print text). Split a congested sheet (often one wall or section per page) rather than shrinking everything to hit a page count; legibility and content set the pagination.
4. **Clear starting datum, endpoints, units and face-on orientation;** distinguish measured, specified, proposed and unknown values; give the marks the crew needs directly.
5. **Precise scale terms:** state the drawing/plotting scale and print setting where it matters; say "equal horizontal and vertical scale" with the print ratio, never "1:1" unless the sheet is a real full-size template; full-size templates need their own calibration.
   - **Readable text (Blocking, `plan-producer` §4):** fractions not decimals at governed precision; every tag defined in a key or replaced by a plain name; backend text (`plan-producer` §4) in `SAVE-POINT.md`, not on the sheet; another trade's material on its own plan with a pointer, keeping what this crew must avoid or coordinate.
6. **Consistent line weights, symbols and dimension hierarchy** (heavy cut walls, medium fixtures, light dimension leaders, dashed hidden/provisional items, a symbol legend); safety and hold meaning survives monochrome printing and a theme change.
7. **Issue identity vs crew scheduling:** the technical title block carries address, sheet ID, revision, issue date and `GOVERNING / DRAFT / SUPERSEDED` status, active holds and flagged owner deviations from OEM specs. Crew names, crew dates and internal backend IDs stay out of the work instructions.
8. **Separate complete `_EN` and `_ES` issues** from the same accepted source (English governs). Wrapping and pagination may differ; numbers and geometry must match.
9. **Helpful tips** (setup, alignment, tool handling, order of work, a likely mistake) go beside the drawing or callout they help, only where they earn their place.
10. **Order of work that can be followed.** List the steps in the order they happen on site, and check that each step needs only things done in earlier steps (for example: set casings and tile stops before taping spans that end on them; remove a fixture before working behind it; seal before install; fill, caulk and sand before paint). Show an owner hold as a hold step, not a skipped one.
11. **Fastening and sealing named and sized.** For every piece: the fastener type, gauge, length and material for the room (stainless or coated in a wet room), long enough to pass any furring or backer and reach at least 3/4 in into framing, and where it goes (studs, blocking). Adhesive only where the job needs it, never as a default. Name the sealer or primer and which faces get it (for wood in a damp room: all faces, backs and cut ends, before install; seal cut ends as they are cut).
12. **Devices against trim.** Check each outlet, switch and light against the trim it sits near using the real cover-plate size, not the box size: the plate must clear beads, rails, casings and stiles with room to spare, or the plan marks it OPEN with a proposed move or turn for the electrician and the owner.
13. **Electrical sheets in words.** Write routes in words ("up from the panel, across the attic, down to the switch box"), not arrow chains of tags; give the box size, not the box-fill sum; no all-caps commands.
14. **Take replaced documents off the live site** when a new plan replaces them (keep them in history), so the crew can't open the wrong one.

## 4. Verify by impact, then inspect the real output

- **Cosmetic/layout:** the source diff and the affected rendered pages (plus shared print CSS or pagination consumers if touched). Preserve correct data.
- **Fact/geometry:** source provenance, affected calculations and dimension chains, and every dependent guide, sheet and language output; the relevant specialist when meaning changes.
- **Shared renderer or data contract:** focused regression and integration checks for the plans that consume it; broaden only for real reach.
- **Publication only:** build/export lineage, the current link and the actual downloadable artifact.
- **Checker scope:** the folder's checker must catch, not only page fit and font size: text that runs past a frame or shape edge, decimals on a sheet, tags not defined in the legend, a size typed with two different values, and chains that do not close including joints and corner returns. If it cannot, record that as an open gap for its code owner; do not report those as checked.
- **Always inspect what the crew will open:** rasterize each newly generated `_EN` page that changed (and each `_ES` page once it is made at publishing; English first, `plan-producer` §1 rule 6) (`pdftoppm -png -r 150`) and look at it: `0` text overlaps, `0` clipped callouts, pure Spanish on `_ES`, `0` `"D04"`, `0` `$`.
- An enforced gate (for example `check_interactive_plan_completeness.py`) stays as implemented; if it cannot express this scope, its code owner corrects it. Never bypass it or report an unrun check as PASS.
- Completion names the edited source revision, regenerated outputs, publication destination, the observed result and any consumer not yet verified.
