---
name: "construction-estimating"
description: "Use when preparing an owner baseline estimate for a renovation — takeoffs from magicplan or tape measurements, per-trade quantities, unit costs localized to SF, allowances, contingency, owner-crew labor, budget vs luxury tiers — before bids. Not for comparing quotes (renovation-bid-comparison)."
---


# Construction estimating (owner estimate)

The owner estimate is the owner's independent baseline estimate for the job before bids arrive. It sets the budget, shows where bids are high or missing scope, and tells her what her crew can do for less. Every figure is labeled **estimate** with its source and date. Nothing in it is a quote.

Related skills: general-contractor (budget tracking, contingency use, cash flow), renovation-bid-comparison (comparing quotes against this estimate), renovation-governing-docs (which measurement governs), magicplan-web-editing and scan-to-plan-merge (fixing the plan before takeoff), cabinet-schedule (cabinet counts), payroll (actual crew hours and rates), and the trade-* skills for what each trade's scope includes.

## 1. Inputs before any number
- **Governing plan.** The latest magicplan plan or field-measured drawing (renovation-governing-docs). If magicplan and tape disagree, the tape governs; record both.
- **Scope by room** from the hub: what is removed, rebuilt, replaced, refinished, or left.
- **Tier per component.** Budget or luxury, read from the project's governing record (design-tier-overlays). the project owner's locked selections (e.g. locked cabinet, trim, wall, and hardware finish selections from the project schedule) are fixed inputs, not options.
- **Ceiling heights per room.** Old SF rooms often run 9–10 ft or more. Never assume 8 ft.
- **Existing conditions** that change quantities: plaster vs drywall, out-of-level floors, number of paint layers (lead presumed), wall thickness.

## 2. Takeoff from magicplan statistics
Export Statistics from the project dashboard (Files and Sharing → Statistics, CSV or PDF). magicplan's terms map like this:

| Need | magicplan statistic | Notes |
|---|---|---|
| Floor area for flooring | Ground Surface without Walls | interior usable area; excludes wall thickness |
| Net wall area for paint, drywall, paneling | Walls without Openings | height × width per wall, doors and windows removed |
| Gross wall area | Walls with Openings | use for insulation, demo of plaster, skim coat |
| Baseboard / shoe LF | Ground Perimeter | excludes door widths |
| Crown / picture rail LF | Ceiling Perimeter | no deductions |
| Doors, windows, fixtures | object counts | check against photos |

magicplan has no ceiling-area statistic. Use ceiling area = floor area for flat ceilings, and add slope or soffit faces by hand. Check room heights in the plan first; a wrong height silently breaks every wall number.

**Manual takeoff when there is no export:**
- Floor area: length × width per room; add closets and alcoves separately.
- Perimeter: sum of wall lengths.
- Gross wall area: perimeter × ceiling height.
- Net wall area: gross minus openings. A door is width × height (a 2'8"×6'8" door is about 17.8 sq ft). Typical practice deducts only openings over about 10 sq ft; this is a convention, not a rule.
- Record every takeoff line with its room, formula and source so an agent can recompute it.

## 3. Quantity formulas by trade
These are typical estimating practice. Waste factors are typical ranges; adjust to the layout and installer, and say which you used.

**Demolition and haul**
- Plaster and lath removal: gross wall or ceiling area. Debris volume is high; get a bin size from the hauler using area and material type.
- Hazmat quantities come from the CAC report only (trade-demolition-hazmat), never from the takeoff.

**Drywall**
- Sheets = (net wall area + ceiling area) ÷ sheet area × (1 + waste).
- A 4×8 sheet is 32 sq ft; a 4×12 is 48 sq ft. Taller walls may justify 4×10 or 4×12 to cut joints.
- Waste is typically 10–15%; use the high end for small, chopped-up rooms.
- Mud, tape and screws: supplier or manufacturer rates per 1,000 sq ft (to verify for the product chosen).
- Finish level (Level 4 vs Level 5) changes labor, not sheet count: trade-drywall-plaster.

**Plaster repair / skim coat**
- Area to skim = net wall area of the rooms in scope.
- Bag coverage comes from the product data sheet.

**Paint**
- Gallons per coat = paintable area ÷ spread rate. Use the product's data sheet:
  - Sherwin-Williams Emerald Interior Matte lists 350–400 sq ft/gal.
  - Benjamin Moore Regal Select Eggshell lists 400–450 sq ft/gal.
  - Use the low end on old plaster, patched or porous walls.
- Total = walls + ceilings, each × coats (typically primer + 2 finish). Add 10% and round up to whole gallons per color.
- Trim and doors are separate lines:
  - Trim: LF of trim and casing × width ÷ spread rate, or an allowance of quarts per room.
  - Doors: about 20 sq ft per side for a standard door, more for panelled or Edwardian doors.
- Keep one line per color and sheen: walls, ceilings, trim, cabinets (locked cabinet color), and any accent.

**Tile**
- Area = floor area of tiled zone, or wall tile height × run.
- Waste, typical: about 10% for straight lay, 15% or more for diagonal, herringbone or large format. Add extra for hand-made tile with color variation.
- Add trim pieces by LF (bullnose, pencil, schluter), backer board sheets, membrane area, thinset and grout per the manufacturer's coverage chart.

**Flooring**
- Area = Ground Surface without Walls for the rooms.
- Waste, typical: 5–10% for straight plank, 10–15% for herringbone or chevron.
- Add underlayment area, transitions (count doorways), and leveling compound for out-of-level floors. Leveling is often the hidden cost in old SF buildings; carry it as an allowance until the installer measures.

**Trim and millwork**
- Baseboard and shoe LF = Ground Perimeter + 10% (typical; more for many short runs and outside corners).
- Crown or picture rail LF = Ceiling Perimeter + 10–15%.
- Door casing LF per side ≈ 2 × door height + door width + about 1 ft for miters. A 2'8"×6'8" door is about 17–18 LF per side.
- Window casing per window: sides + head + stool and apron.
- **Picture-frame paneling:**
  - Molding LF = sum of the perimeters of all frames on the elevation.
  - Draw the elevation first (builder-drawings), then measure.
  - Add 15% for miters.
  - Count rosettes and plinth blocks separately.

**Insulation**
- Batt area = gross wall or ceiling area of open cavities.
- Buy by the bag coverage printed on the product, matching cavity depth and stud spacing. Old-growth 2×4 framing in these buildings is often full-dimension; measure the cavity.
- Blown-in = area × depth against the manufacturer's bag chart.
- Rebated measures follow rebate-reservation-guard before purchase.

**Electrical, plumbing, HVAC**
- Count devices, fixtures, circuits, appliances and runs from the plan. Price these as sub allowances or from sub bids, not unit labor.
- The owner crew may only do blocking, raceway and prep in these R-2 buildings (sf-code-check).

**Cabinets and counters**
- Cabinets: count from cabinet-schedule (boxes by width).
- Counters: square footage from the cabinet run depth plus overhangs and backsplash height. Fabricators price per sq ft with cutouts and edges extra. Template measurement governs.

## 4. Unit costs and localizing to SF
Ranked by trust:
1. **Her own invoices and receipts** from recent jobs at these buildings (best evidence; note date).
2. **Current supplier quotes or carts** for the exact product (dated screenshot or PDF).
3. **Sub bids** on this or a recent similar scope.
4. **Published cost books**:
   - RSMeans: its City Cost Index compares a location to the national average for materials, labor and equipment.
   - Craftsman National Construction Estimator: has area modification factors.
   - Localize a national unit cost by multiplying it by the SF index ÷ 100, using the current-year index.
   - The SF factor was not retrieved here (to verify from the current book).
5. **Online calculators and cost sites**: secondary only, never the sole source.

Rules:
- Every unit cost carries source, date and "estimate."
- Prices older than six months get flagged and rechecked.
- Add SF sales tax on materials (current rate to verify), delivery, and stair-carry or parking costs. Those are real in these buildings.
- Permit fees: from DBI's fee schedule or the permit estimate (sf-code-check), not guessed.

## 5. Owner-crew labor
- **Hours.** Estimate as quantity ÷ production rate for each task.
  - Calibrate production rates from project timesheets and daily logs, e.g. sq ft painted per crew-hour in the active project (payroll skill holds hours and work descriptions by day).
  - Until calibrated, label any rate "typical, uncalibrated."
- **Cost.** Hours × hourly rate × (1 + labor burden).
  - Use the verified current crew hourly rate from the private payroll ledger (never hardcode rates in shared estimates).
  - SF minimum wage is 19.61 USD from 2026-07-01. Recheck the rate each July.
  - Burden covers employer payroll taxes and workers' comp premium. Get the actual percentages from her payroll provider and insurer (to verify); do not invent one.
- **Supervision.** Add owner supervision time as a separate, visible line even if unpaid. It shows what the GC markup would buy.
- **Scope limits.** Crew scope stays inside what is legal for helpers (general-contractor; trade skills).

## 6. Allowances, contingency and tiers
**Allowances.** Use one wherever scope or selection is not locked: tile, plumbing fixtures, lighting, hardware, salvage pieces, leveling, concealed-condition repairs. Each allowance states:
- what it covers and its basis (e.g. "per-area tile allowance, budget tier, supplier Y, dated; amounts private");
- that it becomes a fixed line once the project owner selects.

**Contingency.** Separate from allowances.
- Typical practice is 10–15% for known conditions and 15–25% for old buildings with lath and plaster, possible knob-and-tube, galvanized pipe or out-of-level floors. These are typical, not required.
- Apply it to hard cost, and show it as its own line.

**Budget vs luxury.** Price both where a component is callable either way:
- Budget: stock or semi-custom cabinet boxes, ceramic or porcelain tile, LVP or engineered flooring, stock MDF trim profiles, builder lighting, chrome fixtures.
- Luxury: custom or painted inset cabinets, handmade tile or stone, solid or wide-plank wood flooring, built-up millwork and picture-frame paneling, salvaged Edwardian fixtures and doors (with restoration cost), unlacquered brass or period fixtures.

Even the budget tier must not read as builder-grade. Note where a low-cost custom touch (profiled casing, salvaged hardware) closes the gap.

**Salvage and antiques.** Purchase price plus transport, restoration, fitting labor and a fit-risk allowance.

## 7. Estimate layout
One sheet per project, in the hub. Columns:
- room
- trade
- item
- quantity
- unit
- formula/source
- waste %
- unit cost
- cost source and date
- material
- labor (crew or sub)
- tier
- allowance? (Y/N)
- line total
- notes

Summary by trade and by room, then allowances, contingency, permit fees, tax and delivery, and the grand total. Record the version and date in Beads. When the plan changes, re-run the takeoff and note which lines moved.

## 8. Comparing bids to the owner estimate
- Send bids to renovation-bid-comparison. Provide the owner estimate per trade at the same scope lines as the bid package, so gaps show.
- Variance worth asking about: typically over about 15–20% either way on a line. A bid far under the estimate usually means missing scope, not savings.
- When a bid is accepted, its numbers replace the estimate lines. Keep the original estimate for the record and future calibration.
- After the job, record actual vs estimate per line in Beads. That is how the production rates and unit costs get better.

## 9. Quality checks before handing over a number
- Room heights confirmed; openings deducted once, not twice.
- Waste applied once; units consistent (sq ft vs sq yd, LF vs pieces).
- Every allowance and unit cost dated and sourced.
- Totals recomputed by a second pass or a second agent.
- Labeled: "Owner estimate — not a quote — [date]."

## Sources (checked 2026-10-28)
- magicplan statistics definitions: https://help.magicplan.app/what-do-the-statistics-mean-in-magicplan
- magicplan export statistics: https://help.magicplan.app/export-statistics
- magicplan living area calculation: https://help.magicplan.app/living-area-calculation
- Sherwin-Williams Emerald Interior Matte data sheet: https://sherwin-williams.com/document/PDS/en/035777358153
- Benjamin Moore Regal Select Eggshell: https://benjaminmoore.com/en-us/product/N549
- RSMeans City Cost Index: https://www.rsmeans.com/rsmeans-city-cost-index
- SF minimum wage (OLSE): https://www.sf.gov/information/minimum-wage-ordinance

## To verify
- Current RSMeans (or Craftsman) San Francisco location factor; not retrieved in this pass.
- SF sales tax rate on materials at time of purchase.
- Employer labor burden (payroll taxes, workers' comp rate for her crew's class code) from her payroll provider and insurer.
- Mud, tape and fastener rates per 1,000 sq ft for the specific drywall products chosen.
- Thinset, grout and leveling-compound coverage from the specific manufacturers.
- Whether magicplan's statistics export splits by room or by floor in her account (help page doesn't say).
- Crew production rates: calibrate from the active project timesheets before relying on them.
- Note: the web search budget ran out during research, so cost-book factors were not looked up; fill them from the current editions.
