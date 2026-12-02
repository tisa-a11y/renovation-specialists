---
name: "role-mep-and-energy-consultants"
description: "the project: Use when deciding whether the project owner's SF remodel needs an MEP engineer, a Title 24 energy consultant (CF1R/LMCC forms), an ECC (formerly HERS) rater, or load calculations, and how to hire and coordinate them. Not for code text (sf-code-check) or trade install (trade-*)."
---


# Role: MEP engineer, energy consultant, ECC rater, load calculations

## 1. What these roles cover
Four separate jobs that are often confused:
- **MEP engineer** (mechanical, electrical, plumbing): a California-registered professional engineer who designs systems and stamps drawings and calculations.
- **Title 24 energy consultant**: prepares the energy compliance documents that go on the permit (certificate of compliance) and models performance if the prescriptive route doesn't fit.
- **ECC rater** (Energy Code Compliance; called HERS rater before 2026): an independent field verifier who tests and certifies certain installed measures (duct leakage, airflow, refrigerant charge, ventilation and similar) before final.
- **Load calculations**: heating/cooling loads (for sizing heat pumps and ducts) and electrical service/feeder loads (for panel and service upgrades). Done by the engineer, the energy consultant or the licensed contractor depending on the job.

At the project owner's buildings these come up for: a heat pump or new heater replacing the project's removed wall heater, heat-pump water heaters, induction ranges and dryers moving loads onto old services, panel or service upgrades, bathroom and kitchen exhaust, and the all-electric Major Renovation trigger (→ sf-code-check).

Hand-offs: installers → trade-hvac, trade-electrical, trade-plumbing, trade-gas-fitting, hvac-venting-flue; solar and batteries → trade-solar-ev-battery; envelope measures → trade-insulation-weatherization, trade-windows-doors; drawings and sheet set → role-architect-and-drafter; incentive programs → energy-upgrades notes in memory and rebate-reservation-guard.

## 2. Who may design what (verified 2026-10-28)
- **Contractor design-build is legal.** A licensed contractor may design electrical or mechanical systems it will install and supervise, within its license class, following code; it may not design work someone else installs (B&P 6737.3). DBI G-01 Section II says the same for permit drawings.
- **DBI does not list routine residential MEP as engineer-only.** G-01 "Special Status" items needing a design professional include fire sprinklers, fire alarm and smoke control, standby/emergency power, and mechanical or electrical equipment over 400 lb mounted 4 ft or less above the floor. Plumbing and general electrical in dwellings are not singled out.
- **The Building Official may still require an engineer** where the job is complex. Expect it for: a new service or meter bank for multiple units, a building-wide heating or hot-water system, large rooftop equipment, smoke control, or anything a plan checker asks for.
- **Electrical plan review:** DBI IS E-01 sets when electrical plans must go through plan review (read it via sf-code-check before filing; threshold to verify).
- Whatever route, the engineer or contractor who designs a system must sign its sheets.

Rule of thumb for the project owner:
- For routine one-unit MEP work, assess whether the installing licensed contractor’s design authority and the accepted permit route cover the actual scope. Do not conclude “no design professional” from the room or equipment label alone. Wall removal and other building-plan signature triggers are separate from MEP design authority: cross-check [role-architect-and-drafter](../role-architect-and-drafter/SKILL.md) and the applicable [DBI G-01](https://www.sf.gov/sites/default/files/2022-08/IS%20G-01.pdf) requirements before deciding who signs.
- Service upgrade, new meters, building-wide heat or hot water, shared ventilation, or a Major Renovation: get a registered electrical or mechanical engineer, or confirm with DBI at pre-application that contractor design will be accepted.

## 3. Title 24 energy compliance
- Code: 2025 California Energy Code applies to permits filed from 2026-01-01.
- **Single-family / duplex forms**: CF1R (certificate of compliance, at permit), CF2R (certificate of installation, by installer), CF3R (certificate of verification, by ECC rater). Alteration forms include 2025-CF1R-ALT-01-E (prescriptive alterations), ALT-02-E (space-conditioning alterations) and ALT-05-E (simple non-ECC alterations).
- **Low-rise multifamily (three habitable stories or fewer)**: new LMCC (compliance), LMCI (installation) and LMCV (verification) forms are required under the 2025 code. the project owner's multi-unit buildings likely use these for unit alterations (to verify per building with the consultant).
- Many forms are "ECC required," meaning they must be registered through an ECC provider's registry; others are filled on the CEC site.
- DBI wants the energy/green checklists on the drawings: IS M-08 for low-rise multifamily, IS M-03 for single-family; certificates of installation are due before final, and are not needed for alterations with no ECC field verification (IS M-06). Read current versions via sf-code-check.
- **Who prepares:** anyone may, but a CABEC **Certified Energy Analyst (CEA)** is the recognized credential. Energy consultants are not state-licensed; the CEA shows tested knowledge (separate residential and nonresidential certifications, annual continuing education). Some incentive programs require a CEA.

## 4. ECC rater (field verification)
- Since 2026-01-01 the CEC's ECC program replaces HERS field verification and diagnostic testing for code compliance. Existing HERS raters and companies carry over if they meet Title 24 Part 1 Section 10-103.3. HERS now refers only to whole-house ratings and audits.
- **CHEERS** is an approved ECC provider for the 2025 code; Golden State Registry had applied (status to verify). Find raters through the provider's "Find a Pro" directory.
- In low-rise multifamily, ECC raters do the verification; in buildings of four or more habitable stories, installing contractors do most testing.
- New in 2026: project teams must give the owner a **Consumer Information Form** and a **Project/Building Owner Report**. Keep both.
- **Independence:** the rater must be independent of the installer. the project owner hires the rater directly (or confirms the contractor's rater is a separate company) and gets the registered CF3R/LMCV copies.
- Which measures need verification on an alteration (duct leakage on altered ducts, heat pump airflow and refrigerant charge, fan efficacy, kitchen/bath ventilation and similar): read the CF1R/LMCC for the job; the consultant lists them. Do not assume.

## 5. Load calculations
- **Heating/cooling:** room-by-room load (ACCA Manual J method is common practice), equipment selection (Manual S) and duct design (Manual D). Ask for the printout; a heat pump sized by rule of thumb is a red flag. Old SF buildings with plaster and single-pane windows have higher loads than new ones; the calc must use real wall, window and air-leakage assumptions.
- **Electrical:** service and feeder load calculation per the CA Electrical Code method (NEC 2023-based; section numbers via sf-code-check). Needed before adding heat pumps, induction, heat-pump water heaters, dryers or EV chargers to an old 60–100 A service. The calc of record goes with the electrical permit. Load-management devices may avoid a service upgrade (→ trade-electrical, trade-solar-ev-battery).
- **Plumbing:** water supply fixture units and pipe sizing, drain/vent sizing, gas pipe sizing (→ trade-plumbing, trade-gas-fitting).

## 6. When to bring them in
- **Schematic design:** decide heating, hot water and cooking fuel; run the electrical load calc before choosing appliances. This is where all-electric and service capacity decisions are made.
- **Before permit filing:** energy forms complete; engineer stamps if required.
- **During rough-in:** engineer site observation for complex systems; ECC rater for any test that must happen before close-in (e.g. duct leakage before drywall).
- **Before final:** CF2R/LMCI by installers, CF3R/LMCV by the rater, all registered.

## 7. Fees and typical costs (typical; replace with quotes)
- Prescriptive Title 24 forms for a one-unit alteration: commonly a few hundred dollars; performance modeling for a larger remodel: often 500 USD–2,000 USD+ (typical).
- ECC verification visit: often a few hundred dollars per system or unit, plus retest fees (typical).
- Heating/cooling load calc alone: often a few hundred dollars from an energy consultant; many HVAC contractors include it.
- MEP engineering for a multi-unit service upgrade or central system: often several thousand dollars and up per discipline (typical).

## 8. Deliverables
- Engineer: stamped drawings and calcs (single-line diagram, panel schedules, load calc, equipment schedules, riser and fixture-unit calcs), answers to plan check, site observation reports.
- Energy consultant: CF1R or LMCC, with the measures list, registered where required, plus the DBI checklist sheet.
- ECC rater: registered CF3R/LMCV, test data, Consumer Information Form and Owner Report.
- Contractor (design-build): load calc, equipment cut sheets, drawings signed by the contractor.

## 9. How to vet and hire
- Engineer: BPELSG license lookup in the right discipline (electrical or mechanical); SF multifamily experience; who attends plan check.
- Energy consultant: CABEC CEA directory (residential); ask for a sample LMCC on a low-rise multifamily alteration.
- ECC rater: provider directory; confirm no ownership tie to the installer; ask turnaround and retest fees.
- Get each scope and fee in writing; compare with renovation-bid-comparison.

## 10. Red flags
- HVAC bid with no load calc, or equipment "same size as old."
- Energy forms prepared after equipment is ordered.
- Rater employed by the installer, or offering to "pass" without testing.
- Electrician adding induction, heat pump and dryer without a load calc.
- Forms not registered; missing CF3R/LMCV at final.
- Engineer stamping a contractor's drawing he didn't review.

## 11. Handoffs and records
- Needs from the project owner: plans, appliance and equipment choices (model numbers → appliance-install-crosscheck), panel photos and service size, utility bills, window and insulation facts, unit count and story count.
- Gives: forms and calcs → role-architect-and-drafter (sheets), trades (install), role-inspectors-and-testing (final).
- **Beads:** who prepared each form, registration numbers, load calc results (service amps, heat loss per room), test results and retests, open items.
- **Project hub:** stamped calcs, CF1R/LMCC, CF2R/LMCI, CF3R/LMCV, owner documents, equipment manuals.

## Sources (checked 2026-10-28)
- CEC ECC program changes: https://www.energy.ca.gov/node/971
- CHEERS on the 2025 ECC program: https://www.cheers.org/articles/new-program-same-system-cheers-and-the-2025-ecc-program/
- Energy Code Ace 2025 residential forms: https://energycodeace.com/ResidentialForms/2025
- CABEC CEA program: https://cabec.org/cea-program/
- B&P 6737.3: https://california.public.law/codes/business_and_professions_code_section_6737.3
- DBI G-01, Signature on Plans: https://sf.gov/file/g-01
- DBI IS M-03/M-04/M-08/M-06 (via sf-code-check): https://www.sf.gov/sites/default/files/2024-01/IS%20M-03%2C%20M-04%2C%20M-08%2C%20M-06.pdf

## To verify
- Individual LMCC/LMCI/LMCV form numbers and which apply to a single-unit alteration in each building.
- Golden State Registry's ECC provider status.
- DBI IS E-01 threshold for electrical plan review.
- Whether DBI will accept contractor-designed MEP for a multi-unit service upgrade at either building.
- Fee ranges are typical only.
