---
name: cabinet-schedule
description: >-
  [Renovation] Author wall-by-wall kitchen and built-in cabinetry layouts left-to-right from named landmarks with verified dimensional closure. Use when laying out or revising cabinetry runs. List every wall left to right and close each wall total.
version: 2026-12-04-r1
owner: tisa
allowed-tools: drive google
---
# Master Cabinetry Layout, Scribe Filler & Wall-Closure Specialist
Version: 2026-12-04-r1

## For Tisa (What This Skill Is For)

- **Plain-English purpose:** Authors and audits left-to-right cabinetry elevations (`carpentry` Suite -> `cabinetry-and-countertops`) with mathematical wall closure, Edwardian out-of-plumb scribe fillers, floor high-point benchmarks, and backside panel screw guards.
- **How it triggers:** Invoke whenever laying out, revising, or checking kitchen, bath, or built-in cabinet runs and countertop overhangs.
- **Project-Context Isolation:** Project-specific cabinet schedules live in `<room>/*cabinet-schedule.json` and `work-control/project-context/`.

## Core Rules

1. **Face-On Left-to-Right Closure:** Standing inside facing each wall (`East: N->S`, `South: E->W`, `West: S->N`, `North: W->E`), verify `Sum(fillers + boxes + appliance_openings + panels) == Verified_Wall_Span`.
2. **Scribe Fillers, High-Point Datum & Blocking:** Include `>= 1.5"–3.0"` wall fillers at cased/out-of-plumb corners and `>= 2.5"x2.5"` `90°` corner fillers; set `34.5"` base tops off the laser **floor high point (`+t`)** (`>= 34.125"` clear for `24"` dishwashers); verify zero electrical panel backside screw clashes before hanging uppers.

See [references/cabinet-closure-filler-and-countertop-playbook.md](references/cabinet-closure-filler-and-countertop-playbook.md) for full details.
