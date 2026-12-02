> Historical r4 supporting reference. Current the active project operating boundaries in the skill apply; this is not technical or runtime release.

# Mechanical: 2025 CMC + SF Mechanical Code (+ Energy Code ventilation)

Checked 2026-10-27/28. P = primary; S = secondary; **TV** = to verify. CMC text read from the IAPMO 2025 CMC read-only flipbook search layer.

## Adoption
- 2025 CMC = 2024 UMC + CA amendments: https://epubs.iapmo.org/2025/CMC/ (P).
- SF Mechanical Code = 2025 CMC + SF amendments (Ord. 227-25): https://media.api.sf.gov/documents/2025_SF_Mechanical_Code.pdf (P).
- **The CRC's mechanical and fuel-gas chapters (IRC Chs. 12–24, including M1503 makeup air) are not adopted by HCD** — HCD 07/24 express terms state Chapters 12–23 (mechanical) and 24 (fuel gas) of the 2024 IRC are not adopted. Mechanical work in one- and two-family dwellings is governed by the CMC (P, proposal; consistent with prior CA cycles).

## RESOLVED: makeup air threshold for domestic range hoods
- **There is no numeric (e.g., 400 cfm) makeup-air trigger for domestic hoods in California.** The 400 cfm rule is IRC M1503.6 / IMC 505, and HCD does not adopt the IRC mechanical chapters (above). (P)
- **CMC 701.3**: makeup air is required where exhaust fans, clothes dryers or kitchen ventilation **interfere with the operation of appliances** (performance standard; NFPA 54:9.3.1.5). (P)
- **Energy Code 160.2(b)2Ax / 150.0(o)**: dwelling units must meet CMC Ch. 7 (combustion air) and **ASHRAE 62.2 Section 6.4** (combustion and solid-fuel-burning appliances). ASHRAE 62.2 §6.4 addresses atmospherically vented appliances inside the pressure boundary and net exhaust flow (exact limits TV — ASHRAE 62.2-2019/2022 text is not free; check CEC compliance manual commentary). (P for the pointer)
- **Energy Code 180.2(b)1Bib Exception 2** exempts air sealing for units with atmospherically vented heating/water-heating appliances inside the pressure boundary — i.e., Title 24 itself treats depressurization risk with natural-draft appliances as real. (P)
- Practical rule for residential units: with an all-electric unit or sealed-combustion/direct-vent appliances, a large hood has no code makeup-air trigger; with a natural-draft gas water heater or furnace in the unit, a high-cfm hood can trip 701.3 — plan a passive or interlocked makeup-air path or a direct-vent appliance, and have the HVAC contractor do a worst-case depressurization/spillage test (practice, not a code number).

## Kitchen hood
| Rule | Section | P/S |
|---|---|---|
| SF: hood required above every range, stove or cooktop, exhaust terminating outdoors per CMC 502.2.1. | SFMC 504.3 item (7) | P |
| Kitchen mechanical exhaust direct to outdoors; intermittent ≥100 cfm (range hood) or ≥300 cfm (other exhaust fans incl. downdraft); continuous ≥50 cfm. | CMC 405.4, 405.4.1 | P |
| Ducts metal, smooth interior, sealed with UL 181A mastic/tape; single-wall; not ending in attic or crawlspace; PVC only for under-slab downdraft with conditions. Hood fans UL 507; OTR microwaves UL 923. | CMC 504.3(1)–(6) | P |
| Independent of other exhaust systems; dryer exhaust independent. | CMC 504.2 | P |
| Energy Code airflow or capture efficiency by unit floor area and fuel (Table 160.2-E/150.0-E); sound rating ≤3 sone class (HVI); ECC field verification for new hood installs (rated model check). Installer must verify airflow by measurement, or use prescriptive duct table 160.2-H (≤25 ft, ≤3 elbows, termination not smaller than fan outlet, rated at ≥0.25" w.c.). | Energy 160.2(b)2Avi, 160.2(b)2Bii (MF); 150.0(o)1G (SF) | P |
| DBI table (M-07, 2026-08-06): >1,500 sf: electric 50%/110 cfm, gas 70%/180; >1,000–1,500: 50%/110, 80%/250; 750–1,000: 55%/130, 85%/280; <750: 65%/160, 85%/280. In-kind remodels case-by-case; electric→gas conversion or higher-output range prohibited without compliant vented hood. | DBI IS M-07 | P |
| Alteration rule for replacing a hood: if a prior permit required 160.2/150.0(o) compliance, meet current table; if a prior permit only required a vented hood, replacement ≥ prior airflow or 100 cfm; otherwise not required. | Energy 180.2(b)5Biib (MF); 150.2(b)1M (SF, TV number) | P (MF) |

## Clothes dryer (gas or electric Type 1)
| Rule | Section | P/S |
|---|---|---|
| Rigid metal duct, no screws into airstream, not connected to vent/chimney, not ending in crawlspace/attic/concealed space; backdraft damper, no screen. | CMC 504.4 | P |
| Makeup air per manufacturer; dryer closet: ≥100 sq in opening. Type 2: 1 sq in per 1,000 Btu/h. | CMC 504.4.1 | P |
| Duct ≥4" diameter, ≥0.016" thick, smooth interior. | CMC 504.4.2 | P |
| Max 14 ft total including two 90° elbows; deduct 2 ft per extra 90°; longer only if manufacturer allows and AHJ approves, or with listed dryer exhaust power ventilator (504.4.2.3). | CMC 504.4.2.1 | P |
| Listed transition duct ≤6 ft, not concealed. | CMC 504.4.2.2 | P |
| Termination ≥3 ft from property line and from building openings, ≥10 ft above public way; dryer exhaust never over a public way or where condensate/vapor is a nuisance. | CMC 502.2.1 | P |
| Type 1 dryer with 504.4.1 makeup air is exempt from combustion-air chapter. | CMC 701.1 Exc. 2 | P |
| Gas dryer connector: listed Z21.24, same room; shutoff within 6 ft (no sediment trap required for dryers). | CPC 1212.1, 1212.6, 1212.9 | P |

**Lightwell termination (the active project gas WashTower):** measure distances from the termination to the property line (lightwell often *is* at the line) and to every operable window/door in the lightwell; 3 ft each (CMC 502.2.1). Also consider SFMC 802.8 if the dryer is treated as a mechanical-draft appliance (TV — DBI usually applies 502.2.1 to dryers). All-electric Major Renovation rules may make a gas dryer moot (all-electric-and-gas.md).

## Bathroom exhaust
- Mechanical exhaust direct to outdoors in every room with a tub, shower or tub/shower; intermittent ≥50 cfm or continuous ≥25 cfm; accessible manual or automatic control (CMC 405.3, 405.3.1) (P).
- HCD note in 405.3: bathrooms also ventilated per **CALGreen Division 4.5** — i.e., CALGreen 4.506.1 (Energy Star fan ducted outside; humidity control integral or separate for bathrooms with tub/shower, adjustable 50–80% RH). Section number 4.506.1 is from prior CALGreen editions — **TV in 2025 CALGreen** (S until read).
- Energy Code: bathroom local exhaust per 160.2(b)2Avi / 150.0(o); altered bath exhaust must meet it (180.2(b)5Biia) (P).
- Housing Code 504(c): mechanical ventilation in lieu of windows — 5 ACH in rooms with tub/shower; discharge ≥3 ft from openings (P).

## Furnaces and heating appliances
| Rule | Section | P/S |
|---|---|---|
| Closet/alcove furnace must be listed for that use, else room ≥12× furnace volume (boilers 16×). | CMC 303.2 | P |
| Access/clearance for service; 30" working space (detail per 304.1 and listing). | CMC 304.1 | P |
| Return/outside air not from closets, bathrooms, toilet rooms, kitchens, garages, furnace rooms, unconditioned attics (exceptions). | CMC 311.3 | P |
| Combustion air: standard method 50 cu ft per 1,000 Btu/h; not solely from bedroom/bath unless volume suffices; replacement or converted appliance → recheck combustion air, clearances, venting. | CMC 701.4.1, 902.2, 902.3 | P |
| SF: gas vents terminate ≥4 ft from property line (except public way); mechanical-draft (through-wall) terminations ≥4 ft from property line and ≥3 ft above forced-air inlets within 10 ft; direct-vent per listing, 802.8.2, and no nuisance. | SFMC 802.6.1, 802.8, 802.2.6 | P |
| Energy: altered systems → duct sealing/ECC (energy-title24.md); new space heating may not be electric resistance unless existing is (180.2(b)2Av). | Energy 180.2 | P |
| BAAQMD Reg 9 Rule 6 limits NOx from furnaces/water heaters (gas equipment availability). | BAAQMD | S/TV |
| Permits: mechanical permit by C-20 (HVAC); gas piping by C-36 under plumbing/gas permit; whether one job needs both — TV with DBI PID. | DBI permit pages | P (license list) |

## SF Mechanical admin amendments (P)
- 104.2(6) water-heater exemption from building permit (plumbing permit still required).
- 104.3–104.5: applications, issuance, expiry and fees follow SFBC Ch. 1A and SFPC Ch. 1.
- 106.7–106.9: civil penalty up to 500 USD/day; misdemeanor.
- 107.0: alternates/variances → Board of Examiners. 302.2.2: equivalency fees per SFBC Table 1A-J.

## Sources
- 2025 CMC read-only: https://epubs.iapmo.org/2025/CMC/ (P)
- SF Mechanical Code amendments: https://media.api.sf.gov/documents/2025_SF_Mechanical_Code.pdf (P)
- HCD 07/24 CRC 45-day express terms (non-adoption of IRC Chs. 12–24): https://www.dgs.ca.gov/-/media/Divisions/BSC/03-Rulemaking/2024-Triennial-Cycle/Public-Comments/BFO-SDLF-HF-45-Day/HCD/HCD-07-24-45-Day-ET-PT2_5.docx (P, proposal); FSOR: https://www.dgs.ca.gov/-/media/Divisions/BSC/03-Rulemaking/2024-Triennial-Cycle/Commission-Meetings/2025-02-26/HCD-07-24-FSOR-PT2_5.pdf
- 2025 Energy Standards (CEC-400-2025-010-F): https://www.energy.ca.gov/sites/default/files/2026-07/CEC-400-2025-010-F.pdf (P)
- DBI IS M-07: https://www.sf.gov/documents/61672/Information_Sheet_M-07_8.6.26.pdf (P)
