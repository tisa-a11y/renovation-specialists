# Master Concealed Bookcase (Murphy), Panel-Hidden & Access-Hatch Door Playbook

## 1. Swing-Chord Geometry, Pivot Offset & Lock-Side Bevel (`scripts/murphy_swing_and_louver_check.py`)
- Deep bookcases (`7"–10"`) bind unless offset floor/head pivots (`x~1.25", y~0.75"`) pair with a `5°–10°` rear lock-stile bevel. Verify a `1:1` plywood corner template on actual hardware before cutting finish stock.

## 2. Structural Load, Appliance Pass-Through & Life Safety
- Anchor bottom thrust bearings directly into structural subfloor framing, **when the helper's pass-through check with the actual appliance width shows the open carcass leaves too little clear width (e.g. `19-7/16"` clear in a `28-7/16"` jamb vs a `27"` stacked laundry), move the appliance in BEFORE hanging the bookcase door**, never conceal egress/fire doors or `30"×36"×78"` panel clearances, and include a mechanical interior release.

## 3. Closet Makeup-Air Net Free Area (requirement from the selected appliance manual or a confirmed code section)
- Net free area = gross opening area × the grille maker's rated `free_area_ratio` (`~0.48` wood slats and `~0.72` stamped metal are typical examples, not ratings). Give the helper each real opening (`--opening ID:W:H:RATIO[:BOTTOM:TOP]`).
- The required net area and any high/low placement come from the selected appliance's installation manual, or from a code section (e.g. `2025 CMC §504.4.1`, a candidate) confirmed to apply to this closet. Pass it with its source (`--required-net-sq-in` + `--requirement-source`, `--high-low-rule H:L:N` + `--high-low-rule-source`); without one the helper reports the verdict unassessed. There is no universal `100 sq in` or high/low rule here.
- A met number is arithmetic on the supplied inputs; the installed grilles, the manual and any inspection still decide.
