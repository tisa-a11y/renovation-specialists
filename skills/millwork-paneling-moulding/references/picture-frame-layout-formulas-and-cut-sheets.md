# Picture-frame layout formulas and cut sheets

Recovered 2026-12-04 from the project's earlier skill body (`millwork-paneling-moulding` r1, 2026-11-14) so its layout math stays available. Use measured walls and casings from the project's governing record and plan; a layout stays a suggestion until the owner locks it.

## 1. Symbols (inches, from a named finished-floor datum)
`H` ceiling height at the wall · `D` crown or frieze drop · `B` baseboard height (top of base cap) · `S` even reveal around and between boxes · `L` clear wall segment length · `N` number of boxes across `L` · `P` top of chair rail above finished floor · `R` chair rail face height.

## 2. Formulas
- **Box width (all layouts):** `W = (L - (N + 1) * S) / N`. Choose `N` near `(L - S) / (target_width + S)` so boxes read as balanced vertical rectangles.
- **Full height, no chair rail (one tier):** box height `= H - D - B - 2 * S` (one reveal above the base, one below the crown drop).
- **Two tiers with a chair rail:** rail bottom `= P - R`, rail centerline `= P - R / 2` (never reuse `P` as the centerline). Upper box height `= H - D - P - 2 * S`; lower box height `= (P - R) - B - 2 * S`. Stack upper and lower boxes on the same centerlines and widths `W`.
- **Under a window:** split the wall at the measured outside casing edges (opening + 2 × casing) and keep the same `S`. Under-window box width `= casing_outside_width - 2 * S`, its top `S` below the stool or apron.
- **Net linear footage:** `LF_net = 2 * (box_width + box_height) * box_count / 12` per tier. State any waste factor (for example 15%) separately, as an estimating assumption.

Which visual datum the rails follow (level, or aligned to existing mouldings as they sit) is the recorded project choice; see the playbook's datum rule.

## 3. Obstacles
Plot the real envelopes of outlets, switches, sconces and thermostats from the room's verified spec. Keep box edges at least `S` from cover plates, or center a plate cleanly inside a reveal. Never notch moulding around a cover plate; moving a device is an electrical and owner decision.

## 4. Materials
Poplar or clear vertical-grain Douglas fir for period work; keep rare stained original fir. Keep MDF out of floor-level bath and laundry locations unless the room's governing spec approves a moisture-rated detail.

## 5. Cut sheet
Wall by wall, left to right, one row per piece: wall landmark, segment, item, profile, length, quantity, ends (miter, cope, butt, scarf), height from datum, grade. Bilingual EN/ES for the crew, English governing. On pre-1978 paint, include the lead-safe requirements (EPA RRP, the local notice rule, HEPA, no dry sanding). A draft cut sheet is not a fabrication release until the owner locks the elevation revision.
