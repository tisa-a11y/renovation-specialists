---
name: kitchen-rough-in-before-closein
description: >-
  [Renovation] Verify open-wall framing, blocking, gas stubs, hood and dryer venting, 4x4 electrical boxes, plumbing, and permits before drywall. Use before scheduling close-in in kitchens or laundry closets. Close walls once every rough-in item is confirmed.
version: 2026-11-14-r1
allowed-tools: drive google
---
# Renovation - Kitchen and Laundry Rough-In Before Close-In
Version: 2026-11-14-r1

## Overview (What This Skill Is For)

- **Plain-English purpose:** Runs the 8-point open-wall hold checklist across framing, blocking, gas, venting, electrical boxes, plumbing, insulation/firestopping, and tape-in-frame photos before drywall or tile closes in a kitchen or laundry closet.
- **How it triggers:** Invoke `@kitchen-rough-in-before-closein` whenever walls or ceilings are open in a kitchen, bath, or laundry area or before drywall is scheduled.
- **Safety boundary:** Nothing closes in until every checklist gate is verified complete, capped and labeled with the project owner's explicit deferral, or waived by the project owner, and rough inspections have passed.

## When to Use

- Pre-drywall rough-in planning, walkthroughs, and crew mark-ups for the active project kitchen and hall laundry closet (or multi-unit Edwardian buildings kitchens).

## Core 8-Gate Pre-Drywall Checklist

1. **Permits & Licensed Trade Scope Split:**
   - Verify who pulls each permit on R-2 multifamily buildings (`sf-code-check`: C-10 for electrical, C-36 for plumbing/gas; owner crew handles clearing, wood blocking, straps, and approved pull-string raceways only after electrician sign-off).

2. **Gas Stubs (Cross-Checked via `appliance-install-crosscheck`):**
   - Confirm range and gas-dryer stub heights/offsets match the exact model's rear recessed inlet pocket so appliances push flush to the wall; pressure/leak test before close-in.

3. **Venting & Exterior Terminations:**
   - Drill hood and dryer exterior/lightwell holes while framing is open; keepsoffit/alcove stud bays clear; use smooth rigid metal duct (`>= 4 in` dryer duct, zero screws in airstream, elbow deductions verified against CMC 504.4.2.1 and manual); resolve/cap abandoned galvanized chase flues.

4. **Electrical Boxes & Mud Rings:**
   - Place dishwasher, fridge, hood, microwave, range igniter, and washer boxes per manual zones.
   - Install `4 in x 4 in` boxes with `1 in` mud rings throughout full-height tile zones (`1/2 in` rings only where untiled); verify C-10 conductor/AFCI/GFCI compliance on repurposed circuits (such as the active project's 240V-to-120V laundry run) and remediate exposed knob-and-tube or legacy BX.

5. **Water Supply & Drain:**
   - Verify sink stubs, dishwasher high-loop/air-gap path, laundry box, and recessed low icemaker valve box in the fridge bay.

6. **Solid Wood Blocking & Load Paths:**
   - Install continuous blocking bands (dimensioned from subfloor, extending one stud bay past each footprint) for upper cabinets, chimney hood, floating/pie-safe shelves, corner bases, range alcove, grab bars, pocket-door frame, and Murphy-door pivots/hinges; carry stone-sink loads to the floor via vertical legs/cleats.

7. **Insulation & Firestopping:**
   - Insulate open exterior bays and firestop all floor/ceiling/chase penetrations before inspection.

8. **Tape-in-Frame Photo Walk:**
   - Photograph every open wall straight-on with a readable tape measure in frame so blocking heights, pipes, and wires remain permanently locatable after drywall.

## Gotchas

- Issue crew rough-in checklists in separate English and Spanish sets alongside dimensioned elevations (`builder-drawings`).
