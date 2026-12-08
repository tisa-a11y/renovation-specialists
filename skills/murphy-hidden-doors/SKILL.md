---
name: murphy-hidden-doors
description: >-
  [Renovation] Design and check concealed bookcase, panel-hidden, and access-hatch doors including hinges, blocking, swing arcs, and code holds. Use when specifying hidden doors. Do not conceal required exits, fire doors, or unvented gas closets.
version: 2026-12-04-r2
owner: tisa
allowed-tools: drive google
---
# Master Concealed Bookcase (Murphy), Panel-Hidden & Access-Hatch Specialist Suite
Version: 2026-12-04-r2

## For Tisa (What This Skill Is For)

- **Plain-English purpose:** On-demand Concealed Door specialist brain (`carpentry` Suite -> `murphy-hidden-doors`) verifying rotating-bookcase swing-chord geometry, offset floor-pivot ratings, rear lock-stile bevels, wide-appliance pass-through order, and closet makeup-air opening arithmetic against a requirement declared from the selected appliance manual or a confirmed code section.
- **How it triggers:** Invoke whenever designing, checking, or sequencing a hidden bookcase door, picture-frame concealed door, or flush mechanical access hatch.
- **Project-Context Isolation:** Project-specific jamb openings and appliance widths load dynamically from `work-control/project-context/`. Never conceal required exits, fire-rated corridor doors, or `30"x36"x78"` electrical panel clearances, and always require an interior mechanical release.

## 1. Turn-1 Specialist Brain Hydration & Swing/Louver Calculator

```bash
python3 work-control/specialist_suite.py brief murphy-hidden-doors --json
python3 ".agents/skills/murphy-hidden-doors/scripts/murphy_swing_and_louver_check.py" --jamb-width 28.4375 --case-width 27.1875 --case-depth 8.25 --pivot-inset-x 1.25 --pivot-inset-y 0.75 --lock-bevel-deg 8.0 --json
```

The helper is arithmetic on the numbers you supply, not a field, code or manufacturer approval. With only the door geometry (the example above) it reports the swing (clears the jamb by `0.9484"`; `19.4375"` clear at 90°) and returns the hallway, pass-through, closet-depth and makeup-air checks as `null` with `unassessed` reasons, never a pass. Supply measured inputs to assess them: `--hallway-clear-width`, `--appliance-width`, `--closet-depth`, `--appliance-open-door-depth`, `--rear-clearance`, and each opening as `--opening ID:W:H:RATIO[:BOTTOM:TOP]` (repeatable), or `--gross-cutout-sq-in` with `--louver-ratio` for area only. Net-area and high/low verdicts (`meets_required_net_area`, `meets_declared_high_low_rule`) appear only with `--required-net-sq-in` plus `--requirement-source`, or `--high-low-rule H:L:N` plus `--high-low-rule-source`. `passes_cmc_100_sq_in` and `passes_lg_high_low_split` are deprecated and always `null`. A partial input (an opening missing a dimension, a requirement without its source, an incomplete `--high-low-rule`) leaves that check unassessed with the missing fields named; reversed opening elevations and negative clearances are rejected.

## 2. Core Engineering & Safety Gates

1. **Swing-Chord + Appliance Move-In Sequence:** Verify offset pivot inset + rear lock bevel clears jamb by `>= 1/16"` (`test 1:1 scrap corner template first`), anchor floor thrust bearing into structural subfloor, and **when the pass-through check with the actual appliance width shows the hung door's open carcass leaves too little clear width, move the appliance in and leak-test BEFORE hanging the bookcase door** (e.g. an `8-1/4"` carcass open at `90°` leaves `19-7/16"` of a `28-7/16"` jamb, less than a `27"` stacked laundry).
2. **Net-Free Makeup Air:** net free area = gross opening area × the grille maker's rated `free_area_ratio` (`~0.48` wood slats and `~0.72` stamped metal are typical examples, not ratings). The required net area and any high/low split come from the selected appliance's installation manual, or a code section (e.g. `CMC §504.4.1`, a candidate) confirmed to apply to this closet, recorded with its source. This skill sets no universal `100 sq in` or high/low rule, and meeting the declared number is an arithmetic result, not site or code approval.

See [references/concealed-door-hinge-swing-and-makeup-air-playbook.md](references/concealed-door-hinge-swing-and-makeup-air-playbook.md) for the complete playbook.
See [references/hidden-door-weight-hardware-framing-and-mockup.md](references/hidden-door-weight-hardware-framing-and-mockup.md) for loaded weight, hardware selection, framing, seam concealment, the swing mockup and the shop drawing.
