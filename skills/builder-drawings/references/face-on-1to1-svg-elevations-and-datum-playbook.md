# Face-On 1:1 Programmatic SVG Wall Elevations, Compass Datums & Crew Sheet Playbook

> **Terminology (2026-12-04):** "1:1" in this file means equal X and Y scale in the digital drawing (`scaleX === scaleY`, true geometry). It does not mean a sheet prints life-size; state the plotting scale and print setting where it matters, and calibrate full-size templates separately (`builder-drawings` section 3).

> Never print "1:1" on a sheet unless it is a real full-size template; on sheets say "equal horizontal and vertical scale" with the print ratio (SKILL §3.5).

## 1. Purpose (Generalist-to-Master Bridge)
Field mistakes happen when drawings force installers to do fraction subtraction in their heads or guess whether "Left" means plan-west or viewer-left. Every shop/site elevation must be drawn **1:1 proportional**, **standing inside the room facing that single wall**, with one unmistakable `0-in` corner tape datum.

## 2. Core Drawing Invariants
1. **Interior Face-On Compass Rule:**
   - Facing **North** wall -> Left = West, Right = East
   - Facing **East** wall -> Left = North, Right = South
   - Facing **South** wall -> Left = East, Right = West
   - Facing **West** wall -> Left = South, Right = North
2. **Explicit Measure Boundary (`measure_boundary`):** State whether horizontal dimensions run `stud_to_stud`, `drywall_to_drywall`, `clear_between_casings`, or `to_outer_casing`, and whether vertical heights measure from `bare_subfloor (+t)` or `AFF`.
3. **One Trade, One Wall Per Step:** Never dump electrical, plumbing, framing, and tile onto one cluttered master sheet. Show only the active wall and inline specs (`wire gauge + jacket color`, `box depth + mud ring`, `pipe diameter + slope`, `cut length`).
4. **Strict Visual Bucket Separation:** Keep `1:1` programmatic vector SVGs for all dimensional layouts; never use generative/AI rasters as dimensional build drawings.

## 3. Mexican-Spanish Jobsite Terms (`EN` / `ES-MX`)
- Elevation view facing North wall -> *Alzado frontal mirando al muro Norte*
- Hook tape at left corner (`0 in`) -> *Enganchar cinta en la esquina izquierda (`0 pulg`)*
- Centerline (`CL`) above bare subfloor -> *Eje central (`CL`) sobre contrapiso desnudo*
