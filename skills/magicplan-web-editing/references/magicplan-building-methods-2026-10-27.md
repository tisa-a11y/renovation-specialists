# Magicplan building methods (research dated 2026-10-27)

Recovered from the historical `magicplan-web-editing` body (staged r4, sha256 `01306d58…`), researched on 2026-10-27 from help.magicplan.app, magicplan's blog and apidocs.magicplan.app. Items marked *(inferred)* or *(test)* were not confirmed in the product. Magicplan changes: these are dated research leads, not current verified capabilities. When the app shows something different, trust the app and update this file with the date. API, MCP and plan-tier claims from that research are not carried here; check them live before relying on one.

Every method here runs on the project's working copy (see the skill's project binding), never on the original scan.

## Recessed builds (pie safe, medicine cabinet, shower niche, recessed bookcase)
There is no niche object, and wall thickness can only be set per floor, not per wall.
1. **Preferred: a custom wall object.** Cloud → Objects → Create Object, **Type = Wall**, imperial units, width × depth × height of the measured recess, Resizable on, Keep Aspect Ratio off. Upload a Top View SVG (required) and an Elevation SVG (so it shows in elevation). Publish to the app, then on the wall: + Add → Object → the collection → "i" → **Distance to floor**. Don't tick "Floating" (that is for floor objects).
2. **Until one exists:** a catalog wall-mounted item (e.g. a single wall cabinet) sized to the recess, with Distance to floor set, plus an Annotations → Text Box such as "RECESSED 5 in — pie safe". Check the item has a Distance to floor field first; a resized "Wall shelf" once drew at floor level. A window object gets the height right but cuts wall-area statistics and draws the wrong symbol.
3. Don't use a wall jog or a tiny filler room for a niche: both make it floor-to-ceiling and change the area.
4. Turn on the wall's **Display elevation in report** so the height prints.

## Stairs and step-downs (orientation is the confusing part)
- Room → + Add → Object → **Structural**: Staircase (straight), L-Shaped, U-Shaped, Round U, Spiral, Corner Landing. Size via "i" → Measures; the step count follows the size and can't be set.
- In "i": **Leads To** = Upper/Lower (L, U, Round U, Spiral): upper climbs to the ceiling, lower descends. **Up Arrow** on, left or right (L, U, Round U). **Corner Landing** = steps or flat.
- The help pages show no Up Arrow or Leads To for the straight stair: orient it by rotating and add a Text Box "UP"/"DN" *(test)*.
- Floors don't stack: put a stair in the same spot on both floors with opposite Leads To. Scans don't capture stairs; add them after.
- A step-down on one floor: a Structural Staircase at the step, sized to the real rise and run, plus an Annotations → **Elevation** object with the offset (e.g. −14"). Rooms can't have different floor heights; 3D still looks flat.

## Mirroring asymmetric objects
"i" → General → **Mirror Object**. A custom object must be flagged Asymmetrical when it is created, or it can't be mirrored.

## Openings and statistics
- Doors and windows cut wall area in the statistics; partition walls can't host them.
- A cased opening: delete that wall section. A pass-through at height: a window-type object with Distance to floor *(inferred)*. Hidden or Murphy door: Hinged door plus a note *(inferred)*.

## Elevations, counters and cabinets
- Countertop (Structural → Kitchen Counter & Island): Width = run length, Height = slab thickness, Distance to Floor = counter height, in the project's recorded datum.
- "Apply measures to…" copies sizes; re-check Distance to floor afterwards (a bug dropped it, fixed February 2025).
- In 2D plan view every object draws at floor level whatever its mounted height: put the true height in the label and check it in elevation view.

## When the product can't model the geometry
Sloped or vaulted ceilings, curved walls and per-room floor heights aren't supported. Prefer, in order: a real object with the right height → a custom object → an annotation that states the truth (e.g. an Elevation annotation along a slope, several corners for a curve). Never let a workaround imply geometry that isn't there.

## Exports
- Exports overwrite the previous file of the same type unless Cloud → Settings → Export → **Export File Versioning** is on; otherwise rename each export.
- DXF has no dimensions: send it with the dimensioned Report or Sketch PDF.
- Room label fonts can't change: hide automatic labels in the export settings and use Text Boxes.
