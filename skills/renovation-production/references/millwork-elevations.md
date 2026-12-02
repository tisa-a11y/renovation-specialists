# Millwork elevations and cut lists

Use for picture-frame molding, rails and related room elevations. Keep the owner's approved frame count and style. Do not add nested outlines, crown, extra rails or nook treatments because an image generator prefers them.

## Set-out

- Work from one structured schedule with revision, units, wall datum, wall width/height and frame IDs. Give every frame its outer width/height and x/y coordinates from that datum. State whether dimensions are outer edges, clear openings or centerlines.
- Derive widths from a closed chain: end margin + frames + gaps + end margin = usable wall width. Show face widths and top/bottom coordinates of rails, baseboards and retained trim. Use margin dimension strings on drawings; keep labels off molding and furniture.
- For a rectangular single-outline frame, the standard long-point schedule has two horizontal pieces at outer width and two vertical pieces at outer height. This assumes matching 45-degree miters and a consistent profile. Non-square corners, joints, returns or a different measurement convention need their own detail.
- Compare architectural balance, intended frame hierarchy, existing trim and likely furniture. Explain the chosen proportions briefly. A universal golden-ratio claim is not evidence of a good fit.
- Put devices on a separate schedule with mounting datum, box/cover orientation and full cover envelope. Check the cover against trim, substrate and accessible space; a center point alone cannot establish fit. Keep electrical design and box placement subject to the actual trade scope. Never place devices in a forbidden substrate merely to hide them.

## Stock and construction

Calculate net molding by profile, then a realizable board allocation. Include stated saw kerf, end-trim allowance, defects and a separate spare/waste allowance. Total length divided by stock length is only a lower bound; it does not prove the pieces can be cut from that many boards. Keep long-point cut lengths separate from clear opening sizes. Use actual available stock lengths and current manufacturer fixing instructions.

Build a sample frame and dry-fit before batch cutting. Establish level datums, mark frame boundaries, confirm the substrate and hidden-service locations, then use compatible adhesive/fasteners, fill, caulk appropriate joints and finish. Specify the actual method and cure times from selected products when preparing a crew packet; this sequence alone is not a product instruction.

## Arithmetic and geometry helper

Run `python3 scripts/check_room_package.py path/to/package.json` from the skill directory, or use its absolute path. It reads JSON, changes no input files and emits a JSON report; exit 1 means a check failed, exit 2 means invalid input. Uses only Python's standard library.

Required root fields: `revision` (text), `units` (`in` or `mm`). Optional sections are checked only when present; the report lists coverage and omissions. Lengths may be JSON numbers or fraction strings such as `"17 1/2"`. Coordinates use a bottom-left datum for elevations. Arrays and fields:

```json
{
  "revision": "working-1", "units": "in",
  "walls": [{"id": "A", "width": 120, "height": 108,
    "width_chain": [6, 48, 12, 48, 6],
    "frames": [{"id": "A1", "x": 6, "y": 42, "width": 48, "height": 54,
                "profile": "P1", "face": 1.25}],
    "devices": [{"id": "R1", "x": 18, "y": 10, "width": 4.5, "height": 2.75}],
    "keepouts": [{"id": "base", "x": 0, "y": 0, "width": 120, "height": 9.5,
                  "applies_to": ["frames", "devices"]}]}],
  "rooms": [{"id": "room", "points": [[0,0], [120,0], [120,144], [0,144]]}],
  "extra_cuts": [{"id": "rail", "profile": "P2", "length": 120, "quantity": 1}],
  "boards": [{"id": "board1", "profile": "P1", "length": 120,
              "kerf": 0.125, "end_allowance": 1,
              "cuts": [54, 54]}],
  "edition_values": {"canonical": {"A.width": 120},
                     "en": {"revision": "working-1", "values": {"A.width": 120}},
                     "es-MX": {"revision": "working-1", "values": {"A.width": 120}}}
}
```

The example shows the schema, not a complete cut allocation: supply all frames/boards when validating procurement. `end_allowance` is the combined allowance for both ends; the checker conservatively charges one kerf per listed piece. It compares required and allocated pieces by profile and length. Empty boards may represent spares. It reports simple polygon area in square feet for inches, square meters for millimeters. It rejects self-intersecting polygons. Keepouts are forbidden rectangles for the named item types; a device can sit within a frame's open center but cannot overlap its molding face. Frames are single outlines; nested designs are outside this checker.

`edition_values` compares numeric facts exported from the actual language schedules against the canonical values and revision. Do not fill both sides from memory or treat identical input manifests as PDF verification. The helper does not inspect PDFs, certify source measurements, establish code compliance, generate an optimal cutting plan or verify structural/electrical fit. Rendered-page and field checks remain separate.
