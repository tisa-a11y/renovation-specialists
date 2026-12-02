---
name: "hvac-venting-flue"
description: "Use when choosing, bidding or checking the vent or flue for a gas furnace, water heater or dryer for San Francisco residential renovations (B-vent, chimney liner, sidewall, orphaned water heater, combustion air, spillage/CO tests). Not for duct design (trade-hvac) or gas piping (trade-gas-fitting)."
---


# HVAC venting and flue specialist

Goes deeper than trade-hvac and trade-gas-fitting. Code and permits: sf-code-check; manual vs plan: appliance-install-crosscheck. Sections cited are from the 2025 California Mechanical Code (CMC) and the 2025 SF Mechanical Code (SFMC) amendments, read 2026-10-28. CMC text was read via a secondary site (S); confirm in the IAPMO ePub before a permit or written ruling.

## 1. Vent categories

| Cat. | Meaning | Typical appliance | Vent |
|---|---|---|---|
| I | Natural or fan-assisted draft; negative pressure; non-condensing | 80% furnaces, atmospheric water heaters | Type B, lined chimney or listed liner (CMC Table 802.4) |
| II | Negative pressure, condensing | Rare | Per manufacturer |
| III | Positive pressure, non-condensing | Some power-vent water heaters | Per manufacturer, sealed joints |
| IV | Positive pressure, condensing | 90%+ furnaces, condensing tankless | PVC/CPVC/polypropylene/stainless, as named in the manual |

- **Category II–IV:** use the vent the manufacturer specifies. Plastic is allowed only if the appliance is listed for it and the manual names the exact pipe, which must meet the appliance standard or UL 1738 (CMC 802.4.1).
- **No mixing:** a natural-draft connector may never join the positive-pressure part of a mechanical-draft system (802.3.3.3). A Category III or IV appliance never shares a Category I flue.
- **Condensate:** condensing vents need condensate collection and disposal per both manuals (802.9, 802.9.1).
- **Exhaust is not flue:** a Type 1 dryer under CMC 504.4 is outside Chapter 8 (802.2.1) and joins no other vent; hood ducts are independent (504.2); flue gas never runs through an air duct or plenum (802.3.5).

### The two the active project bid furnaces (both 80%, fan-assisted Category I)

**Lennox EL180UH040NE36A(K)**
- 40,000 Btu/h, 80% AFUE, 4 in flue.
- The flue leaves the cabinet top only and must run vertically. The manual says the unit is not approved for horizontal venting.
- Chimneys: no unlined masonry; a tile-lined chimney serving it alone needs a B1 or insulated flexible liner first; never a solid-fuel chimney.
- Connector: no damper, barometric regulator or restrictor; max 6 ft horizontal at 4 in; first elbow 6 in from the outlet; 1/4 in per ft slope.
- Source: Lennox 508545-01, pp. 2, 13–15.

**American Standard/Trane S8X1A040M3PTCC** (S8X1 installer's guide, manualslib copy, S)
- Fan-assisted Category I; common and multistory venting are allowed.
- A chimney on an outside wall must be lined with Type B or a suitable flexible liner.
- Type B is required through spaces colder than 60°F.
- Sidewall termination only with a listed add-on draft inducer (power venter) adjusted per the manual.

**So:** neither furnace can vent straight out a wall. A wall exit needs:
- a vent that turns up and rises outside to roof termination height;
- a listed power venter (the Trane manual allows one; Lennox doesn't address it, so ask Lennox in writing);
- a different appliance (condensing direct-vent furnace or heat pump).

## 2. Materials

**Type B double-wall (B1)**
- The default for Category I.
- Clearance to combustibles is printed on the pipe label. Read it rather than assume.
- Required for connectors in unconditioned spaces, attics and crawl spaces (CMC 802.10.1.1).
- Screws may not pierce the inner wall (802.6(4)).
- A 26-gauge shield is needed where the pipe passes through insulation (802.6.1.1).

**Single-wall metal pipe**
- Not allowed as a vent in dwellings (802.7.3), and may not pass through an attic, inside wall, concealed space or floor (802.7.3.2).
- As a connector it may not pass through ceilings, floors, fire-rated walls or interior walls (802.10.13).
- Clearance to combustibles is 6 in, 9 in or 18 in by appliance type, unless the listing says otherwise (802.10.4; table at 802.7.3.3).

**Masonry chimney**
- Lining: clay tile, a UL 1777 liner, or a gas-only listed liner, per NFPA 211 (802.5.3).
- Before an appliance is replaced or connected, check the chimney for obstructions, and clean it if it ever served wood, coal or oil (802.5.7).
- Repair, reline or replace an unsafe chimney (802.5.7.3).
- A former solid-fuel chimney reused for gas needs a tight cleanout whose top is at least 6 in below the lowest inlet (802.5.10).
- Never connect to a fireplace flue unless the fireplace opening is permanently sealed (802.10.12).
- Corrugated liners lose 20% of table capacity (803.2.19).

## 3. Sizing and common venting

**Sizing inputs:** sizing uses the CMC 803 tables or engineering. Inputs are each appliance's Btu/h and type (FAN or NAT), height, lateral run, elbows, material, and whether the vent is exposed outdoors.

**Area limits**
- A draft-hood appliance's flue area must be at least its outlet area and no more than seven times it (802.5.5(2)).
- The same seven-times cap applies to the largest vertical section of a common vent (803.2.17).

**Common venting (Category I, sized from the 803.2 tables)**
- Inlets at different heights, or entering at 45° or less from vertical, with the smaller connector highest (802.10.3).
- The common vent is at least as large as the largest connector (803.2.7).
- Multistory common vents must be Type B with a listed cap and have one offset at most (803.2.15–.16).

**Connector length and slope**
- Common-vent connector horizontal length is limited to 18 in per inch of diameter (803.2.1).
- Single-wall horizontal run is limited to 75% of vent height, and Type B to 100% (802.10.8).
- Slope up at least 1/4 in per ft with no sags (802.10.7).

**Exposed vents:** the standard multiple-appliance tables apply only to vents not exposed outdoors below the roofline (803.2.20). An exterior-run B-vent needs a written sizing method and the manufacturer's written acceptance.

### Orphaned water heater
When a furnace leaves a flue it shared with a water heater, the water heater sits alone on a flue sized for two. It can draft poorly, condense, corrode the chimney and spill CO.

The Lennox manual (pp. 17–18) gives the test for whatever stays on the old vent:
1. Seal the unused openings.
2. Inspect the vent for size, pitch, blockage, leaks and corrosion.
3. Close doors and windows, run the dryer and exhaust fans at full, and shut the fireplace dampers.
4. Run the appliance for 5 minutes and check for spillage at the draft hood.
5. Put everything back as it was.
6. If it fails, resize the vent per the National Fuel Gas Code tables.

CMC 802.5.7 separately requires the chimney check on appliance replacement. I didn't find a CMC section stating the resize duty outright (to verify). The usual fix is a liner sized for the water heater alone.

## 4. Terminations

**Roof (Category I)**
- Vents of 12 in or less that are at least 8 ft from a vertical wall follow Table 802.6.1 by roof pitch: 1 ft for flat to 6/12, up to 8 ft at 21/12.
- Other vents end 2 ft above the highest roof penetration point and 2 ft above anything within 10 ft (802.6.1(1)).
- Type B ends at least 5 ft above the highest draft hood (802.6.1(2)), with a listed cap.
- At least 3 ft above any forced-air inlet within 10 ft (802.6.1(7)).
- Chimneys: at least 3 ft above the roof penetration and 2 ft above anything within 10 ft (802.5.4).

**Wall**
- Natural-draft vents may not end next to a wall or under eaves or parapets (802.6.1(4)). Only direct-vent, integral-vent and listed mechanical-draft systems may terminate at a wall.
- Clearances to doors, windows, air inlets, grade, walkways, overhangs and meters are in CMC Table/Figure 802.8.1, which I couldn't open (to verify). Use the stricter of the table and the manual.
- Seal the annular gaps where pipes pass through the wall (802.8.2).

**San Francisco amendments**
- A gas vent ends at least 4 ft from a property line other than a public way (SFMC 802.6.1).
- A mechanical-draft termination ends at least 4 ft from a property line (except a public way) and 3 ft above any forced-air inlet within 10 ft (SFMC 802.8).
- Direct-vent appliances follow the manual and must create no nuisance (SFMC 802.2.6, 802.8 exception 3).
- SF side yards often fail the 4 ft rule; a street wall (public way) or rear wall may pass.

**Lightwells**
- A Category IV wall terminal discharging straight out must be at least 10 ft horizontally from an adjacent building's operable opening, unless it is 2 ft or more above or 25 ft or more below it (CMC 802.8.3).
- Also check her own building's windows against Table 802.8.1.

**Concentric terminals:** only the manual's listed kit (one wall hole, not two).

## 5. Combustion air (CMC Chapter 7)
- **Exempt:** direct-vent appliances, and Type 1 dryers that have the 504.4.1 makeup opening (701.1).
- **Indoor air:** 50 cu ft per 1,000 Btu/h (701.4.1), or the infiltration method when the building is under 0.40 ACH (701.4.2).
  - Adjoining rooms count only through two openings, each 1 sq in per 1,000 Btu/h and at least 100 sq in.
  - One opening goes within 12 in of the top and one within 12 in of the bottom (701.5).
- **Outdoor air:**
  - Two openings: each 1 sq in per 4,000 Btu/h direct or through vertical ducts, or per 2,000 Btu/h through horizontal ducts.
  - Or one high opening: 1 sq in per 3,000 Btu/h, and no smaller than the vent connectors (701.6).
- **Combined or mechanical supply:** 701.7 and 701.9.
- **Closets:**
  - The furnace must be listed for closets, or the room must be 12 times the furnace volume (CMC 303.2, per sf-code-check).
  - Lennox treats closets as confined spaces with returns sealed and ending outside (p. 6). A 40,000 Btu/h unit needs 2,000 cu ft (about 250 sq ft at 8 ft, per Trane).
- Not solely from a bedroom or bathroom (CMC 902.2).

## 6. the active project and multi-unit property field conditions

### Old galvanized pipes in the the active project kitchen chase
1. **Identify each pipe** (gas vent, old exhaust, plumbing vent, abandoned): look for a B-vent label, an air gap at a cut end, soot. Test gray wrap or cement pipe for asbestos first (trade-demolition-hazmat).
2. **Single-wall flue** in a concealed chase through a ceiling cannot stay in service (802.7.3.2, 802.10.13).
3. **B-vent:** read the label clearance and confirm the lath and framing sit outside it. Check that the top termination is intact.
4. **Abandoned pipes:** cap both ends or remove them, and photograph.

### Her rule: no new penetrations through the old roof
Routes that respect it:
1. Use an existing vent chase that reaches roof height, if one is sound and already serves the appliance location. **the old chimney is not part of the HVAC (the project owner, 2026-10-28) — don't propose it.**
2. Exit a wall, then run a listed B-vent up the exterior to roof-height termination. This needs bracketing, an eave offset, engineered sizing, the 802.6.1(1)(b) heights, and the SFMC 4 ft rule.
3. Use a power venter (Trane yes; Lennox to verify).
4. Switch to a condensing direct-vent furnace or a heat pump.

### the old chimney is separate from the HVAC
the project owner confirmed (2026-10-28) the old chimney has nothing to do with the HVAC. Don't plan any furnace, water-heater or dryer venting into the chimney, and don't ask bidders to price chimney work for the active project. Chimney condition itself belongs to trade-masonry-chimney.

General rule for other jobs: never connect a gas appliance to a fireplace flue unless the fireplace opening is permanently sealed (802.10.12), and only after a Level 2 inspection and a gas-listed liner.

### Chimney inspection levels (NFPA 211 practice; secondary, to verify)
Level 1 accessible parts; Level 2 adds attic, crawl, basement and a flue video, expected when an appliance, fuel or liner changes; Level 3 opens concealed parts.

Require a Level 2 with video whenever an appliance changes on a masonry chimney. Relining does not fix a weak unreinforced brick chimney (trade-framing-structural).

## 7. Decision tree: vent route
1. **Stay gas?** If the all-electric trigger or the BAAQMD dates argue against gas (sf-code-check), go heat pump, then go to step 6.
2. **Category of the chosen appliance?**
   - IV → step 5.
   - I (both the active project bids) → step 3.
3. **Existing vent chase reaching roof height?** (Not the old chimney at the active project.)
   - Yes → Level 2 inspection with video.
     - Sound: line it, sized from the tables, with termination per 802.5.4 / 802.6.1. If shared, size the common vent or give each appliance its own liner. Then step 6.
     - Fails inspection → step 4.
   - No → step 4.
4. **Wall exit with an exterior rise to roof height?**
   - Possible: it needs SFMC 4 ft from property lines (unless a public way), no lightwell window conflict, engineered sizing, and the manufacturer's OK in writing. Then step 6.
   - Not possible: Trane plus a listed power venter (meeting Table 802.8.1 and SFMC 802.8), or a Category IV furnace, or a heat pump.
5. **Category IV sidewall:** find a spot meeting Table 802.8.1, the manual, SFMC 802.8 and CMC 802.8.3, above grade and away from walkways. Plan the condensate drain. If no spot works → heat pump.
6. **Anything left on the old flue?** Run the orphan test, then reline or resize before the job is called complete.
7. **Combustion air:** direct-vent is exempt; otherwise get the method and opening sizes in writing.

## 8. Startup tests
- Worst-case spillage test per the manual procedure, with the hood and dryer running.
- Combustion analyzer printout (flue CO, O2, stack temperature), plus ambient CO at the appliance and in the unit.
- CO alarms present and working.
- Pass thresholds come from the manual or program (to verify).

## 9. Bidder questions (answers in writing)
Same plan and photos to Finest, Galaxy, NEXT, SF Heating (Pablo), Building Efficiency; compare via renovation-bid-comparison.
1. Model, vent category, and the manual pages followed.
2. Route sketch: material, diameter, connector length, elbows, height, termination location. Confirm no new roof penetration.
3. Sizing method (803 table and row, or engineering), and any exposed segments.
4. Measured clearances: property line (SFMC 4 ft), windows, doors, inlets, grade, eaves, neighbors' openings.
5. Confirm the route does not use the old chimney (the active project). If any existing chase is reused: what's in it now, its listing and size, and the cap.
6. Is the water heater on the same flue? Price the orphan test and the reline or resize.
7. Kitchen-chase pipes: identified as what, reused or abandoned, asbestos test.
8. Combustion-air calculation and opening sizes; closet listing.
9. Condensate route and neutralizer, if condensing.
10. Startup spillage, combustion and CO test printouts handed to the project owner.
11. The mechanical permit (C-20) covers venting; inspections included; who handles gas.
12. Fire-blocking and patching at openings.

## 10. Red flags
- "Vent to code" with no route, size or material.
- A Category I furnace venting straight out a wall with no power venter, or the Lennox shown horizontal.
- An unlined chimney, or a chimney still serving the fireplace.
- The shared water heater ignored.
- Single-wall pipe in walls or chases, or through ceilings.
- PVC on an 80% furnace, or an old B-vent reused for a condensing unit.
- A wall terminal under 4 ft from a side property line or facing a neighbor's window; a dryer or hood duct tied into a flue.
- No spillage or CO test, or "chimney by others."

## 11. Permits, inspections, crew, records
**Permit:** venting is on the mechanical permit, pulled by the C-20. Owner permits are unavailable in her multi-unit buildings (see sf-code-check).

**Inspections**
- Rough inspection sees the connector, clearances, thimbles, chase and liner top before close-in. Keep chases open until it is signed.
- Final inspection sees the termination, cap, combustion-air openings, and the label where a gas vent enters a masonry chimney (802.6(3)).

**Keep:** liner label photos, Level 2 report and video, sizing sheet, startup printouts, termination photos with tape.

**Owner crew**
- May: lead-safe access openings, measuring and photographing, patching after inspection.
- May not: cut or remove vents (asbestos), connect, reline, or run appliance tests.

**Beads:** chosen route and why, bidders' written answers, inspection and orphan-test results, to-verify items with owners.

## To verify
- CMC Table/Figure 802.8.1 through-wall clearances (not opened).
- Whether the CMC states the resize duty for appliances left on a common vent (found only in the Lennox manual).
- Trane "PTCC" suffix in the manual, and which power venters are allowed; whether Lennox allows any power venter.
- Manufacturer acceptance and sizing for an exterior-run B-vent.
- NFPA 211 inspection levels and the adopted edition (secondary only).
- LG gas WashTower dryer exhaust limits (manual not read; use appliance-install-crosscheck).
- CO and draft pass thresholds at startup.
- CMC wording via epubs.iapmo.org/2025/CMC (all CMC text here is secondary).


### Range hood into an existing duct or chase (answered for the project owner 2026-10-28)
The new hood may connect to an existing duct in the range-wall chase only if that duct is: (1) kitchen
exhaust only — nothing else connected; (2) metal, smooth inside, joints sealed with UL 181 tape or mastic
(old masonry can't be the duct — run a new metal duct inside it); (3) continuous to outdoors with a cap and
backdraft damper, not ending in an attic or crawl, 3 ft from property lines and openings; (4) at least the
hood's outlet size, within the hood manual's length and elbow limits, and meeting DBI M-07 airflow
(about 280 cfm or 85% capture over a gas range in a smaller unit). Sources: SFMC 504.3 item 7; CMC 504.2–504.3;
DBI IS M-07. First identify each pipe (labels, soot, camera or smoke test, asbestos test on any wrap) and
inspect for grease and rust. A replacement hood on existing ducts doesn't need ECC field verification;
all-new ducts do (Energy Code 150.2(b)1). Makeup air: no numeric trigger in California; CMC 701.3
requires it where exhaust interferes with fuel-burning appliances — plan for it when a natural-draft
gas appliance is in the unit. the old chimney is not part of the HVAC; whether the chase pipe is a
dedicated old kitchen exhaust, and its size vs the Zephyr model, is to verify.

## Sources (checked 2026-10-28)
- SFMC 2025 amendments (P): https://media.api.sf.gov/documents/2025_SF_Mechanical_Code.pdf
- 2025 CMC landing (P): https://epubs.iapmo.org/2025/CMC/
- 2025 CMC Ch. 8, 802.2–803.2 (S): https://gocodebook.com/library/us/ca/ca-mechanical-code/chapter-8-chimneys-and-vents
- 2025 CMC Ch. 7 (S): https://gocodebook.com/us/california/california-mechanical-code/combustion-air
- Table 802.6.1 (S): https://gocodebook.com/us/california/california-mechanical-code/chimneys-and-vents/gas-vents-and-multi-story-venting
- Lennox EL180UHNE install instructions 508545-01 (P): https://www.lennox.com/dA/77615f5ada/508545-01c.pdf
- Lennox EL180UHNE specs (P): https://www.lennox.com/dA/4bc88c7d01/ehb_el180uhne_2503.pdf
- Trane S8X1 installer's guide, pp. 23–25 (S, manualslib copy): https://manualslib.com/manual/3283515/Trane-S8x1-Series.html
