---
name: architectural-elevation-mockups
description: >-
  [Renovation] Produce proportional interior design concept mockups and doorway previews from measured specs. Use for concept mood previews only. Do not use AI images for shop drawings, cut maps, wire routes, or crew installation sequences.
version: 2026-12-06-r1
owner: tisa
allowed-tools: image_gen
---
# Architectural Elevation Mockups
Version: 2026-12-06-r1

**Dimensioned elevations, sheets or PDFs are plans, not concepts:** start at `plan-producer` and the project overlay. Concept images only when the owner asks; open every image yourself before sending.

## For Tisa (What This Skill Is For)

- **What it is for:** Produce design-intent concept previews (`<room>/owner-endorsed-concepts/` -> `:8791` `renders[]`) when Tisa is comparing aesthetic options (such as 2-bay vs. 3-bay wainscoting, fixture finishes, or doorway sightlines) before locking a look.
- **How it loads:** Loads only for aesthetic concept previews; nothing runs in the background.
- **Hard Anti-Hallucination Boundary (Locked 2026-11-29):** **NEVER use `image_gen` / AI raster generation for construction sheets (`B-01..B-06`, `E-01..E-06`), dimensional shop elevations, tile course layouts, `24"×48"` slab cut diagrams, `96"` stick cut maps, wire/pipe routes, or multi-stage construction sequences.** Image generators hallucinate double-decker rooms, wrong niche walls, unsummed dimension chains, and blank cut bars. Every technical drawing, crew sheet, and interactive plan diagram MUST be a **100% programmatic `1:1` (`scaleX === scaleY`) SVG** computed from canonical `<room>/*-plan-data.json` + real camera site photos from `<room>/reference-photos/` using `@builder-drawings` and `@unit4-interactive-plan-builder`.

## When to Use

- Mocking up aesthetic room design comparisons (paint/wainscot mood, fixture proportions, doorway sightline previews) strictly inside `<room>/owner-endorsed-concepts/` (`renders[]`).
- **When NOT to use:** Switch immediately to `@builder-drawings` and `@unit4-interactive-plan-builder` (programmatic SVG + HTML-base PDF) whenever producing crew instructions, rough-in/wiring plans, cut lists, or dimensional shop sheets.

## Steps

### 1. Lock the Exact Dimensional Matrix Before Generating

Never prompt an image generator with vague room descriptions. Collect and list the exact inch dimensions from the governing room spec or field measurements first:

- Overall ceiling height and crown height (for example, 121-1/2 in. ceiling with 4 in. crown) so the upper wall band is never squashed to a standard 8-ft ceiling.
- Horizontal wall spans and zone splits left-to-right facing each wall (unmirrored interior view, noting doorways, casings, tile stops, and dry spans).
- Vertical height stack from 0 in. finished floor (AFF): baseboard, panel/stile height, cap/sill height, fixture bottom/top heights, tile stop, and electrical box heights (GFCI, switches, sconce centers).
- Exact fixture ratios (for example, sconce height as a percentage of mirror height, cabinet width relative to sink/bay width, and clear reveals between edges).

### 2. Define the Signature Visual Style (Architectural Watercolor-Ink Elevation Sheet)

Use this exact visual grammar for multi-wall elevation sheets so every room across a project shares one clean, accurate house style:

- **Medium and Palette:** Crisp architectural black ink linework over soft, warm cream/off-white watercolor wash on a clean white drafting background. Keep fixtures, stone, brass, and tile softly tinted in realistic muted tones rather than photorealistic heavy shadows or harsh CAD neon colors.
- **Multi-Wall Strip Layout (16:9 Landscape):** Place 2 to 4 interior walls side by side on one unified baseline (0 in. FLOOR) at a single uniform scale across all walls so heights (baseboard, wainscot cap, window sill, tub rim, tile stop, switches, crown) align horizontally across the entire sheet.
- **Unmirrored Interior Orientation:** Draw every wall as seen standing inside the room facing that wall, with clear numbered subtitles underneath each panel (for example, "1) LEFT WALL ...", "2) SOUTH ENTRY WALL ...", "3) EAST WALL ...") and a clean all-caps title bar at the bottom with the room name and revision number.
- **Clean Architectural Dimension Strings:** Place continuous outer vertical dimension strings along the left and/or right edges (0 in. floor to ceiling/crown, plus wainscot/tile/mirror heights) and horizontal running strings underneath each wall panel using crisp tick marks and architectural sans-serif labels. Keep labels legible and outside fixture silhouettes.
- **True Fixture Geometry:** Show toilets front-facing on their wall, pedestal sinks or vanities centered on their bay, recessed niches in exact staggered/aligned positions, switches and GFCIs at exact AFF heights, and zero invented extra windows, doors, or decorative clutter.

### 3. Pair With Two Verification Views When Locking a Design

A single angled doorway render can hide foreshortening errors. For any locked room decision, generate this 3-image set using the same dimensional matrix:

1. **Multi-Wall Architectural Elevation Sheet (16:9):** Watercolor-ink side-by-side interior elevations of all active walls on one shared baseline with dimension strings.
2. **Straight-On 1:1 Orthographic Focal Wall Check (3:4):** Dead-on, zero-perspective frontal view of the primary vanity, range, or feature wall so mirror, sconce, cabinet, and stile alignments can be verified without angle distortion.
3. **Full-Room Doorway Perspective Render (3:4):** Photorealistic standing-in-doorway view anchored to the elevation sheet's exact ceiling height, window position, tile stop, and panel bay count.

### 4. Visual Audit Before Sharing

Inspect every generated image before showing it to the user or embedding it in a plan:

- Confirm panel/bay counts on every wall match the dimensional closure math.
- Confirm relative fixture heights (sconces vs. mirror, window sill vs. wainscot cap, tile stop vs. ceiling) match the real inch ratios.
- Confirm electrical devices (GFCIs, switches) sit on the correct wall, bay, and height, and no walls are mirrored left-to-right.
- Regenerate with targeted corrections if any proportion, count, or wall placement drifts.

## Gotchas

- **8-ft Ceiling Collapse:** Image models default to 8-ft ceilings unless you explicitly specify the tall painted wall band above the shower tile or upper cabinets.
- **Perspective Foreshortening Lies:** Side walls in doorway perspectives make narrow bays look wider or tighter than they are; always verify horizontal alignment on the straight-on elevation first.
- **Label Clutter and Garbled Text:** Keep callouts short (dimensions and short labels like "48 in. AFF GFCI" or "43 in. WAINSCOT") rather than long sentences that distort during generation.
- **Price Leakage:** Never include dollar figures, SKUs, or private vendor notes on crew-facing elevation sheets.
