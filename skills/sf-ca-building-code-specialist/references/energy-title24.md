> Historical r4 supporting reference. Current the active project operating boundaries in the skill apply; this is not technical or runtime release.

# Energy: 2025 Title 24 Part 6, alterations to existing residential buildings

Checked 2026-10-28 against the final 2025 Standards PDF, **CEC-400-2025-010-F**: https://www.energy.ca.gov/sites/default/files/2026-07/CEC-400-2025-010-F.pdf. That URL corrects the 2025-07 URL in the old notes, which now returns 404. Everything in this file is P (primary) unless marked. SF has no local energy code, so the state text applies directly.

## Which subchapter

- **Multifamily** buildings (any R-2, including low-rise, which the 2022+ standards moved here): Subchapter 10 holds the mandatory rules (160.x), Subchapter 11 the new-construction rules (170.x), and **Subchapter 12, §180.0–180.4, the additions, alterations and repairs**. This covers the active project building.
- **Single-family**, which includes one- and two-family dwellings and townhouses: §150.0 mandatory and **§150.2 alterations**. multi-unit property counts as single-family only if DBI treats it as a two-family R-3 (confirm).
- §180.0: alterations must meet the applicable mandatory sections plus either the prescriptive path (180.2(b)) or the performance path (180.2(c), an energy budget in long-term system cost). If an alteration changes occupancy to multifamily, 180.2 applies to the new occupancy. §180.3: repairs may not increase pre-existing energy use. §180.4: you may instead show whole-building compliance.

## Multifamily alterations: §180.2 (the parts that matter for unit remodels)

**Exceptions to all of 180.2.** Expanding existing heating, cooling or water-heating systems to serve an alteration doesn't force those existing systems to comply. Moving existing equipment within the building doesn't either.

**(a) Mandatory insulation for altered assemblies** that separate conditioned from unconditioned space:
- Wood-frame walls: R-11 cavity or U ≤ 0.110 (mass walls exempt).
- Raised framed floors: R-11 or U ≤ 0.071.
- Roof/ceiling: per 180.2(b)1B.

**(b)1 Envelope**
- Roof replacement and cool-roof rules.
- Vented attic: R-49 in CZ 1–4 and 8–16. **SF is Climate Zone 3** (verify the address on the CEC CZ map). Exceptions:
  - CZ 3: units with R-19 or more already at the ceiling.
  - R-38 or more already present.
  - Asbestos disturbance.
  - **Knob-and-tube wiring in the vented attic.**
  - Limited space.
  - Shared attic where other units aren't triggered.
- Recessed cans in insulated ceilings must be IC-rated or covered.
- Replacement windows: Table 180.2-B maximums. "All other windows and glazed doors" are U ≤ 0.28 in CZ 3; RSHGC is not required in CZ 3; the VT minimum doesn't apply to buildings of 3 habitable stories or fewer.
- Up to 150 sf of replaced glass building-wide skips RSHGC/VT. Glass or sash replaced in an existing frame is a repair (must at least match the original).
- Added glazing up to 50 sf skips the area limits. Added exterior door area must meet the door U-factor.

**(b)2A Space conditioning serving dwelling units**
- **Entirely new or complete replacement system**: all the heating/cooling equipment plus an entirely new duct system (at least 75% new duct material). It must meet 160.2(a)1, 160.3(a)1, 160.3(b)1–3, (b)5, (b)6, 160.3(c)1, 170.2(c)3B, 180.2(b)2Av and the duct R-values in Table 180.2-C (**R-6 in CZ 3**).
  - A wholly new duct system must test at **≤12% total leakage or ≤6% to outside**.
- **More than 25 ft of new or replacement duct** (an extension): the combined system must test at **≤15% total or ≤10% to outside**. If that's impossible, seal all accessible leaks and have an ECC-Rater verify with a smoke test.
- **Equipment change-out** (air handler, condenser, coil, or furnace as the heating equipment): the connected ducts must be sealed and tested to **≤15% total / ≤10% to outside / smoke test**. Exceptions:
  - ducts previously sealed and verified;
  - **less than 40 linear ft of duct** (visual check);
  - asbestos ducts.
- **ECC-Rater verification and registry are not required in buildings of 4+ stories**; the installer certifies the test. the active project building: confirm the story count, since at 3 stories or fewer an ECC-Rater is needed.
- Refrigerant work on AC/heat pumps: setback thermostat; airflow and charge verification in CZ 2 and 8–15. **CZ 3 is outside that list, so verification doesn't apply.**
- **180.2(b)2Av: altered or replacement space heating may not use electric resistance as the primary heat source.** Exceptions:
  - non-ducted resistance replacing existing resistance;
  - ducted resistance replacing resistance when ducted cooling isn't being added;
  - CZ 6, 7, 8, 15 (SF is CZ 3, so this one doesn't help).
  - Practical effect: a removed gas wall heater can be replaced by a gas furnace or a heat pump. A new electric-resistance baseboard or wall heater can only replace an existing electric-resistance heater. (See also Housing Code 701 and the SF all-electric rules.)
- **Is there a heat-pump mandate for alterations?** No. The heat-pump requirement in **170.2(c)3A** (MF buildings of 3 habitable stories or fewer in CZ 1–15 must use a heat pump) is in the *new construction* prescriptive section.
  - 180.2(b)2Ai pulls in **170.2(c)3B** (efficiency, verification), not 170.2(c)3A (system type).
  - So a like-for-like gas furnace replacement in an existing unit is allowed by Title 24, subject to 2Av and duct sealing. SF's all-electric rule (all-electric-and-gas.md) and BAAQMD NOx rules are separate limits.
  - Status: P reading; confirm with a CEA on the first job.

**(b)3 Water heating, per dwelling unit**
- Insulate new and accessible pipe. Recirculation must be demand-type with manual control.
- Allowed heater types:
  - gas or propane;
  - a heat pump water heater on an R-10 rigid insulated base, indoors, with 110.12 or CTA-2045 communication;
  - a NEEA Tier 3+ HPWH;
  - electric resistance only if the existing heater was electric resistance;
  - an Executive Director-approved equivalent.

**(b)4A Dwelling-unit lighting**
- The altered lighting system meets **160.5(a)**. Existing screw-base recessed sockets may stay if JA8 trim kits or lamps are installed.
- **"Altered lighting system"** is what triggers this. The 160.5(a) controls rules then apply to what's altered:
  - wall-mounted on/off controls;
  - an occupancy or vacancy sensor on at least one luminaire in bathrooms, garages, laundry rooms, utility rooms and walk-in closets;
  - dimmers in habitable rooms, including the kitchen (exceptions: hood/fan lights, sensor-controlled fixtures, night lights under 5 W);
  - fan lights separately controlled;
  - undercabinet lighting switched separately from ceiling lights;
  - blank ceiling boxes above 5 ft limited to the number of bedrooms, and served by a dimmer, sensor or fan control;
  - recessed fixtures IC-rated and airtight, with no screw base;
  - JA8 sources in enclosed fixtures.
- Common areas: an alteration touching 10% or more of the luminaires in a space triggers the lighting-power or control tables (Table 180.2-E). There are exceptions for one-for-one replacement of up to 50 fixtures per floor per year, and for spaces with only one luminaire.

**(b)5 Ventilation and IAQ** (no air-leakage test required for alterations)
- Entirely new ventilation systems meet 160.2(b)2; the type must be supply, balanced, or the existing type.
- A replaced whole-dwelling fan: meet current airflow **only if a previous permit required it**.
- Bath exhaust altered: meet 160.2(b)2Avi.
- **Kitchen hood replaced:**
  - if a prior permit required 160.2/150.0(o)1G, meet the current CE/airflow;
  - if a prior permit required only a vented hood, meet the old airflow or 100 cfm, whichever is greater;
  - otherwise no requirement (DBI M-07 still requires a vented hood: mechanical-cmc.md).
- Replacement fans must be rated for airflow and sound (ASHRAE 62.2 §7).

**(b)4Bvii Electrical distribution.** Metering and circuit separation apply only to entirely new or replaced distribution systems. Voltage drop applies when both feeders and branch circuits are altered.

## Single-family alterations: §150.2 (if multi-unit property is treated as two-family R-3)
- Equipment change-out duct sealing (150.2(b)1E): **≤10% total, ≤7% to outside, or smoke test**. Same exceptions (previously sealed, under 40 ft, asbestos).
- A new or replacement duct system (150.2(b)1Diia): **≤5% total**.
- Extensions over 25 ft (1Diib): **≤10% total or ≤7% to outside**.
- Ducts in garages: ≤6% or a smoke test, regardless of length.
- 150.2(b)1G: no electric resistance as primary heat unless replacing resistance (exception CZ 7 and 15).
- 150.2(b)1H: same water-heater list as multifamily.
- 150.2(b)1K: altered lighting meets 150.0(k).
- 150.2(b)1L/M: ventilation and hood rules parallel to multifamily.
- 150.2(b)1J: attic insulation rules.

## ECC verification and DBI paperwork
- ECC (formerly HERS) field verification is required by the items above. The DBI checklists are M-08 (low-rise MF) and M-03 (single-family).
  - Examples on M-08 Attachment 1: duct leakage IB79/VB67, fan efficacy, airflow, refrigerant charge, local mechanical exhaust IB89/VB77, QII, and **AEC1 all-electric compliance (AB-112 Attachment 2) for Major Renovations**.
  - The designer fills in the checklist and staples it to the drawings.
- Before final: the designer, energy consultant or contractor emails one final compliance affidavit to dbi.energyinspections@sfgov.org, listing every required certificate.
  - For ECC items an ECC-Rater must submit it. An R-3 owner-builder may submit their own.
  - Allow 10 business days; status shows online.
  - If not cleared after 10 days, call 628-652-3407.
- Certificates of installation are **not** required for alterations with no ECC verification (e.g., a water heater or window swap) or additions under 300 sf (IS M-06).
- CEC forms: energy.ca.gov 2025 standards page. Hotline: 800-772-3300, title24@energy.ca.gov.

## the active project (the active project building) quick read
- Removed gas wall heater → the replacement must satisfy Housing Code 701 (70°F) and Title 24 180.2(b)2Av (no new electric-resistance primary heat, since the existing was gas). Allowed: a heat pump, or gas (if the all-electric rule isn't triggered).
- A new ducted furnace with all-new ducts → "entirely new" system: ducts at ≤12%/6%, R-6, and ECC verification if the building is 3 stories or fewer.
- New kitchen lighting → JA8 sources, dimmers, undercabinet lighting separately switched. The bath needs a vacancy sensor.
- New hood with new duct → meet Table 160.2-E (M-07 table) and get ECC verification of the rated model.

## Sources
- 2025 Building Energy Efficiency Standards, CEC-400-2025-010-F (final, posted 2026-07): https://www.energy.ca.gov/sites/default/files/2026-07/CEC-400-2025-010-F.pdf (P)
- 2025 Multifamily Compliance Manual CEC-400-2025-009: https://www.energy.ca.gov/sites/default/files/2025-06/CEC-400-2025-009.pdf (P, guidance)
- CEC 2025 standards page: https://www.energy.ca.gov/programs-and-topics/programs/building-energy-efficiency-standards/2025-building-energy-efficiency (P)
- DBI IS M-06 (2026-08-06): https://www.sf.gov/documents/61676/Information_Sheet_M-06_8.6.2026.pdf ; M-08: https://www.sf.gov/documents/61673/Information_Sheet_M-08.pdf ; M-03: https://www.sf.gov/documents/61674/Information_Sheet_M-03.pdf (P)
