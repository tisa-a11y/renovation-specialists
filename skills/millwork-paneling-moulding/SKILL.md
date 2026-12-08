---
name: millwork-paneling-moulding
description: >-
  [Renovation] Design, calculate, and lay out picture-frame wall panels, wainscot, rails, base, casing, crown, and Edwardian trim. Use when sizing panel grids, removing chair rails, or building cut sheets. Work from field measurements and follow lead-safe rules on old paint.
version: 2026-12-04-r3
owner: tisa
allowed-tools: drive google
---
# Master Finish Carpentry, Edwardian Trim & Paneling Specialist Suite
Version: 2026-12-04-r3

## For Tisa (What This Skill Is For)

- **Plain-English purpose:** On-demand Finish Carpentry & Millwork brain (`carpentry` Suite -> `millwork-paneling-moulding`) calculating exact symmetric wainscot and picture-frame wall grids, electrical cover-plate clash avoidance, coped Edwardian joints, and 1D kerf-aware `8/12/16-ft` stick takeoffs.
- **How it triggers:** Invoke whenever sizing wainscot or picture-frame bays, removing/adding chair rails, checking outlet-to-stile collisions, or generating bilingual EN/ES trim cut sheets.
- **Project-Context Isolation:** Project-specific room dimensions and trim selections load from `work-control/project-context/` and `<room>-plan-data.json`. Work strictly from verified field measurements, never cut outlets through moulding, and enforce pre-1978 EPA RRP / SF DBI lead-safe rules.

## 1. Turn-1 Specialist Brain Hydration & Bay/Stick Solver

```bash
python3 work-control/specialist_suite.py brief millwork-paneling-moulding --json
python3 ".agents/skills/millwork-paneling-moulding/scripts/stick_yield_and_bay_solver.py" bays --gross-wall 50.75 --left-deduct 5.25 --bays 3 --stile-w 2.5 --mode wainscot --json
python3 ".agents/skills/millwork-paneling-moulding/scripts/stick_yield_and_bay_solver.py" sticks --pieces 29.25x12 --stock 96 --json
```

## 2. Core Layout & Craft Rules

1. **Exact Bay Closure & Device Clash Check:** Deduct installed outer casings and tile stops first (`W = (L_net - 2*M_outer - (N-1)*S) / N`), absorb `±1/16"` rounding remainder in the center bay, and verify zero cover-plate clashes before cutting.
2. **Real Stick Bin-Packing & Coping:** Account for `0.50"` end-squaring trim + `0.125"` saw kerf per cut (`never divide total linear feet by 8 ft`), set eye-level rails to the visual alignment datum the governing room drawing and recorded choice name (a laser is the survey/measurement datum, not automatically the alignment; e.g. Unit 4 aligns to existing baseboards and high casings as they sit), expose any conflict between that choice and a technical condition instead of silently flattening or changing the layout, cope all inside `90°` corners, and seal cut end-grain before nailing.

See [references/edwardian-trim-coping-and-picture-frame-playbook.md](references/edwardian-trim-coping-and-picture-frame-playbook.md) for the complete finish-carpentry playbook.
See [references/picture-frame-layout-formulas-and-cut-sheets.md](references/picture-frame-layout-formulas-and-cut-sheets.md) for the box-width, full-height, two-tier and under-window formulas, linear footage, obstacles, materials and the cut-sheet format.
