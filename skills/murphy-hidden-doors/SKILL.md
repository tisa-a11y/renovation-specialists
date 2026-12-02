---
name: murphy-hidden-doors
description: >-
  [Renovation] Design and check concealed bookcase, panel-hidden, and access-hatch doors including hinges, blocking, swing arcs, and code holds. Use when specifying hidden doors. Do not conceal required exits, fire doors, or unvented gas closets.
version: 2026-11-30-r2
allowed-tools: drive google
---
# Master Concealed Bookcase (Murphy), Panel-Hidden & Access-Hatch Specialist Suite
Version: 2026-11-30-r2

## Overview (What This Skill Is For)

- **Plain-English purpose:** On-demand Concealed Door specialist brain (`carpentry` Suite -> `murphy-hidden-doors`) verifying rotating-bookcase swing-chord geometry, offset floor-pivot ratings, rear lock-stile bevels, wide-appliance pass-through order, and `CMC §504.4.1` `100 sq in` net-free louver makeup air.
- **How it triggers:** Invoke whenever designing, checking, or sequencing a hidden bookcase door, picture-frame concealed door, or flush mechanical access hatch.
- **Project-Context Isolation:** Project-specific jamb openings and appliance widths load dynamically from `work-control/project-context/`. Never conceal required exits, fire-rated corridor doors, or `30"x36"x78"` electrical panel clearances, and always require an interior mechanical release.

## 1. Turn-1 Specialist Brain Hydration & Swing/Louver Calculator

```bash
python3 work-control/specialist_suite.py brief murphy-hidden-doors --json
python3 ".agents/skills/murphy-hidden-doors/scripts/murphy_swing_and_louver_check.py" --jamb-width 28.4375 --case-width 27.1875 --case-depth 8.25 --pivot-inset-x 1.25 --pivot-inset-y 0.75 --lock-bevel-deg 8.0 --json
```

## 2. Core Engineering & Safety Gates

1. **Swing-Chord + Appliance Move-In Sequence:** Verify offset pivot inset + rear lock bevel clears jamb by `>= 1/16"` (`test 1:1 scrap corner template first`), anchor floor thrust bearing into structural subfloor, and **move `27"` closet appliances in and leak-test BEFORE hanging deep bookcase doors** (`90°` open carcass narrows doorway below `20"`!).
2. **Net-Free Makeup Air (`CMC §504.4.1`):** Multiply gross grille area by real `free_area_ratio` (`~0.48` wood slats vs `~0.72` stamped metal) to achieve **`>= 100.0 sq in` NET free area** split high (`>= 72"` AFF) and low (`<= 12"` AFF) on any dryer closet.

See [references/concealed-door-hinge-swing-and-makeup-air-playbook.md](references/concealed-door-hinge-swing-and-makeup-air-playbook.md) for the complete playbook.
