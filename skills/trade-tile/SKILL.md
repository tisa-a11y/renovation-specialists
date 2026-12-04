---
name: "trade-tile"
description: "Use when scoping, bidding, sequencing, troubleshooting or checking tile work for San Francisco residential renovations — showers, rimless drop-in tub surrounds, custom porcelain slab niches, bathroom/kitchen floors, backsplashes, out-of-plumb substrates, cold-weather waterproofing/grout cures and flood tests. Not for primary code rulings (sf-code-check) or plumbing rough-in (trade-plumbing)."
version: "2026-12-04-r1"
---

## Modular Project-Overlay Operating Boundary
This is a project-scoped planning, troubleshooting, and field-QA specialist, not a new project owner or licensed contractor of record. Read `START-HERE.md`, `STATUS-NOW.md`, and the governing `<room>/SPEC.md` + `<room>/CHECKLIST.md` first, plus [trade-tile](the active ProjectContextOverlay (`project_skill_paths[]`)) for the active project's locked materials and zero-metal rules.
- **Precedence & Todoist 1:1 Governance:** The project owner's latest explicit direction > current `<room>/SPEC.md` > `STATUS-NOW.md` / wiki. Scoped Todoist writes (`START-HERE.md`, lifted 2026-11-12) require a pre-dispatch `to-triage/` intent log and 1:1 Wiki/SPEC synchronicity; physical trade cards carry an optional verification-photo request (requested, not required). Only the active PM edits `STATUS-NOW.md` and `<room>/SPEC.md` in place (`atomic in-place file writer`); specialists write append-only notes in `to-triage/`.
- **Strict Privacy & Hygiene:** Keep Private folder records (leases, costs, payroll, bids) and all currency/pricing figures strictly out of shared/crew records, public wiki pages, and PDFs (`0` pricing, `0` retired `"unit subpanel"` legacy codes). Nothing is sent, signed, ordered, paid, or scheduled without the project owner's approval.

# Trade: Tile, Waterproofing & Old-SF Field Realities

## 1. Scope & Cross-Trade Pre-Tile Hold Gates
Covers bathroom/kitchen floors, shower & tub-surround walls, custom slab niches, curbs, backsplashes, cement/foam backer boards, sheet/liquid waterproofing, uncoupling membranes, grouts, and `ASTM C920` `100%` silicone movement joints.

**Stop-Work Handoffs (Must Verify BEFORE Mixing Thinset):**
- **Plumber (`trade-plumbing`):** Confirm the leak/pressure test result (a photo is requested), drain height, and **mixing-valve rough depth** checked physically with a scrap tile + spacer (`thinset + tile` thickness against the plaster guard) — fixing a buried/proud valve after tile cures destroys waterproofing. On **rimless drop-in tubs (`rimless undermount/drop-in`)**, verify structural deck support and continuous wall-membrane-to-stone-deck tie-in (standard flanged-tub overlap does not exist).
- **Framer / Millwork (`trade-carpentry`):** Check stud plumb/coplanarity with a `6-ft` straightedge before hanging board; verify solid `2×6` wood blocking for glass screens, grab bars, and surface-mounted cabinets; install solid primed pine window casings (`zero MDF near wet zones`) and tie waterproofing to casing BEFORE setting wall tile.
- **Electrician (`trade-electrical`):** Confirm wet-zone clearances (`> 36"` from tub rim where required) and mud-ring/box-extender depth (`CEC 314.20`: `<= 1/4"` setback in non-combustible tile/backer; `0"` flush in wood).
- **Glazier (`trade-glass-glazing`):** Template or mount glass screens/doors ONLY after wall tile and grout are fully cured.

## 2. Licensing & SF Permits (`CSLB C-54` / `B`)
- **CSLB `C-54` (Ceramic and Mosaic Tile)** covers prep, waterproofing, ceramic/porcelain/stone tile, and tub/shower slab surrounds; a `B` contractor may include tile in a multi-trade remodel (`B&P 7057`). Since Jan 1, 2025 (`AB 2622`), the unlicensed minor-work limit is under `1,000 USD` total only when no permit is required and zero helpers are employed.
- **SF Permits:** `SFBC 106A.2` exempts floor coverings *outside* bathrooms; shower/tub rebuilds or plumbing/electrical changes require trade permits via PermitSF (`sf-code-check`).
- **Pre-1979 SF Hazmat (`BAAQMD Reg 11-2` & `EPA RRP`):** Sample plaster/resilient flooring/mastics for asbestos before demo and enforce lead-safe wet containment on painted pre-1979 trim/walls.

## 3. Real-Life SF Edwardian Limitations & Field Troubleshooting

1. **Walls Lean & Corners Are Never `90°` ("Barber-Pole" Wedge Prevention):**
   - Old SF wood framing routinely leans `3/8"`–`3/4"` in `8 ft` and bows mid-stud. Never start full tiles directly off a raw corner (`0"`).
   - Shoot a laser plumb centerline per wall, dry-check horizontal balance so **both** inside corners get **`>= 1/2` tile width** scribed to the wall's actual taper, and leave a clean `1/8"` perimeter gap (never tight) hidden under `100%` silicone.
2. **Substrate Flatness vs. "Spot-Bonding" Failure:**
   - Check every surface with a `6-ft`/`10-ft` straightedge BEFORE waterproofing: `<= 1/4"` in `10 ft` for `< 15"` tile; **`<= 1/8"` in `10 ft` (`<= 1/16"` in `24"`)** for large-format `>= 15"` (`12×24` floor or `24×48` slabs).
   - Plane/sister proud studs or skim low cement-board areas with polymer-modified mortar *before* membrane cures. **Never** level wavy walls by globbing `"5-spot"` dabs of thinset on tile backs (creates hollow voids that crack when drilled for glass/towel bars and telegraph shrinkage lippage).
   - Where `1/2"` HardieBacker (`0.42"`) meets `1/2"` drywall (`0.50"`) without stud shims, feather drywall compound `10"–12"` wide on the dry side or absorb the `0.08"` step in a full combed mortar bed under surface bullnose.
3. **Nominal vs. Actual Tile Caliber ("10-Tile Stack Pull" & Story Pole):**
   - Nominal `"3×6"`, `"12×24"`, and `"3×12"` tiles vary by `1/16"`–`5/16"` from catalog callouts, and lug/spacer creep compounds across `20+` rows (`1/16"` × `23` rows = `1-7/16"` error!).
   - **Rule:** Pull `10` tiles from `3` open cartons, stack with actual spacers, measure `10-tile + 10-joint` span `/ 10`, and mark a physical `1×2` **story pole** checking starter cut, top cut, window sill, valve trim, and niche sills/heads (`trade-tile/scripts/tile_layout_and_sliver_check.py`). Eliminate any `< 1/2`-tile edge sliver or `< 1"` fragile L-cut leg before mixing mortar.
4. **Zero-Metal Edge Finishes & Custom `24"×48"` Porcelain Slab Niches:**
   - When metal/Schluter profiles are prohibited (locked across the active project), verify matching **surface bullnose** (`S4269`) AND **`90°` corner pieces** (`SN4269`) up front (many lines lack short-end bullnose!).
   - For custom `24"×48"` porcelain niche liners: set **1-pc back -> `1/8"`–`3/16"` forward-pitched sill -> T-braced head -> side jambs**, drill `1/4"` diamond relief holes at inside L-corners before saw plunges, and dress every exposed cut edge sequentially with **`#60 -> #120 -> #200` wet diamond hand pads** so zero raw bisque shows.
5. **Cold/Damp SF Microclimate Cure Delays (`50–62°F` Unheated Flats):**
   - Manufacturer cure charts assume `70°F / 50% RH`. In unheated SF rooms (`52–60°F`, rainy `75–90%` RH), liquid membranes (`2` perpendicular pinhole-free coats dried to uniform dark color; `>= 20–30 mils` dry) and polymer-modified thinsets take **longer** to cure: take each time from the selected product's data sheet at the measured site temperature and humidity (no fixed multiplier or clock).
   - Damp-sponge dry cement board before troweling so it does not flash-suck moisture ("skin over") from thinset. Mix rapid FA grouts (`Mapei Ultracolor Plus FA`) in small measured half-batches (excess wash water causes blotchy efflorescence/pigment washout), wait the grout's data-sheet cure time before Ram Board protection, and its data-sheet **dry** time before `100%` silicone (`silicone peels off damp joints`).
6. **Protecting Installed Stone, Tubs & Laid-Ungrouted Floors:**
   - Never walk or set ladders on laid-ungrouted floor tile: crevice-vacuum open joints, tap-test for hollow corners, grout, cure, and cover wall-to-wall with taped breathable **Ram Board** first.
   - Mask natural marble/stone decks with `2`-layer impact protection and **ban all acidic/vinegar/sulfamic cleaners** near marble.
   - **Never screw wood ledger boards through wet-zone waterproofing** near a tub rim; set Row 1 on color-coded horseshoe shims (`1/16"`, `1/8"`, `3/16"`) over a `1/8"` movement gap leveled to a laser line.

## 4. Field Quality Hold Points (verification photo requested at each, not required)
1. **Open-Wall & Flatness Photo:** Blocking, window casing, straightedge gap, and valve/box depth with scrap tile in frame.
2. **Waterproofing Cure & Flood-Test Photo:** Uniform cured membrane thickness across all seams, screws, corners, niches, and deck tie-ins + logged flood-test water levels/duration where applicable.
3. **Dry Story-Pole + `>= 95%` Wet Coverage Pull Photo:** Story pole clearing all slivers + `1` freshly pulled wet tile showing **`>= 95%` collapsed-ridge mortar contact** (`>= 80%` dry areas; `33%` max offset + leveling clips on `12×24`).
4. **Clean Movement Joints & Final Sealant Photo:** Scraped-clean `1/8"` inside corners/perimeters (zero cement grout in plane changes per `TCNA EJ171`), uniform haze-free grout (shuffled across `3–4` boxes; `1` labeled spare box saved), and smooth `100%` silicone after the grout's data-sheet dry time.

## 5. Complete Bid Audit Red Flags (When Hiring Out)
Reject or clarify any quote that says *"waterproof board, no membrane needed"* without a named system, omits a flood test, puts cement grout in inside corners, mixes incompatible membrane/mortar brands voiding warranty, omits a pre-set layout/story-pole check, or quotes per-sq-ft *"prep extra"* without unit prices.
