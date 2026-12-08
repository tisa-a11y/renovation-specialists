---
name: sf-code-check
description: >-
  [Renovation] Check 2025 California Title 24 and San Francisco Building, Electrical, Plumbing, Mechanical, and Housing Code rules and permit routes. Use when code sections or C-10/C-36 trade permits apply. Look up the current code section every time.
version: 2026-12-04-r3
owner: tisa
allowed-tools: drive google
---
# Renovation - San Francisco Building and Trade Code Check
Version: 2026-12-04-r3

## For Tisa (What This Skill Is For)

- **Plain-English purpose:** Verifies San Francisco and California building, electrical, plumbing, mechanical, energy, fire, housing, and Rent Board requirements from primary adopted code text before permits, bids, rough-in, or tenant notices.
- **How it triggers:** Invoke `@sf-code-check` whenever a renovation question at 1231 11th Avenue or 1112-1114 Masonic Avenue turns on code compliance, permit exemptions, PermitSF online vs. OTC plan review, or contractor licensing.
- **Safety boundary:** Verifies adopted San Francisco local amendments and California Title 24 sections from primary code text every time, frames findings as code research rather than licensed engineering sign-off, and applies the stricter of code vs. manufacturer manual (`appliance-install-crosscheck`).

## When to Use

- Checking permit exemptions, PermitSF online no-plan vs. 49 South Van Ness OTC-with-plans triggers, and who may pull electrical/plumbing permits on R-2 apartment buildings.
- Checking hood CFM, gas dryer venting/makeup air, panel working space, GFCI/AFCI rules, Housing Code 70F heating, smoke/CO alarms, or Ord. 174-25 (AB-112) all-electric triggers.

## Core Verification Workflow

1. **Establish Applicability (in this order):**
   - Jurisdiction; the documented building, use and occupancy (`R-2` multi-unit apartment vs. stand-alone single-family `R-3`, unit count via [SF Planning PIM](https://sfplanninggis.org/pim/), vacant vs. occupied); the work and permit scope (wall/layout changes).
   - The applicable edition is keyed to DBI's acceptance of the application for building plan review (SFBC `101A.4.1`), not a fixed filing date. Confirm the operative edition and local amendments for that date (current cycle: **2025 California Title 24** plus **2025 San Francisco Amendments**, Ordinances `226-25` through `232-25`; [SF Building Codes](https://sf.gov/resource/2022/current-san-francisco-building-codes), [AmLegal SF Codes](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_building/), [DBI Information Sheets](https://www.sf.gov/resource/2022/information-sheets-dbi)).
   - Then the exact section and exception, the source date, unresolved field facts, and the affected plan or detail. Specific versus general provisions: SFBC `101A.7.1`; conflicts among the codes and regulations it lists: `101A.7.2` ([current publication](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_building/0-0-0-91624)).

2. **Check San Francisco R-2 Permit & Licensing Rules:**
   - Homeowner electrical (`SFEC 89.120(E)`) and plumbing (`SFPC 104.1.1`) permits apply **only** to owner-occupied stand-alone single-family `R-3` dwellings; on `R-2` buildings (confirm from the project's documented occupancy in its project record), hired licensed contractors (`C-10` electrical, `C-36` plumbing, `C-20` HVAC) must pull trade permits.
   - Moving walls, layout changes, new laundry hookups, or new mechanical equipment require OTC with plans rather than no-plan online PermitSF.

3. **Check High-Frequency SF Scope & Rental Triggers** (quick rules: check each against the operative section and its exceptions):
   - **All-Electric Major Renovation (`SFBC 106A.1.17.3`, `AB-112`):** Triggered after `2026-07-01` only when both whole-building/80% mechanical upgrade AND `>= 2/3` stories partition/structural triggers apply (confirm single-unit scope with DBI).
   - **Range Hood (`SFMC 504.3`, `DBI IS M-07`):** Ducted outdoors in smooth single-wall metal; over gas ranges in units `<= 1,000 sq ft`, `280 cfm` or `85%` capture efficiency; electric-to-gas conversion barred without outdoor-vented hood.
   - **Gas Dryer (`CMC 504.4`, `502.2.1`):** `>= 4 in` rigid metal, `<= 14 ft` minus `2 ft` per 90-degree elbow beyond two, no screen, `>= 3 ft` from openings/property lines (check lightwell), `100 sq in` closet makeup air (`CMC 504.4.1`, reconciled with appliance manual).
   - **Electrical & Panel Space:** `SFEC 110.26` `30 in` wide x `36 in` deep x `6.5 ft` high clear panel working space (SF deletes NEC existing-dwelling height exception; zero storage); NEC 2023 GFCI (`210.8`) + AFCI (`210.12`); Title 24 JA8 luminaires, dimmers, and bath/laundry vacancy sensors.
   - **Rental Overlay (`Housing Code 701`, `Ord. 290-19`, `911`):** Permanent heating capable of `70F` at `3 ft` AFF in all habitable rooms; hardwired smoke + CO alarms; per-unit hot/cold water shutoffs (`SFPC 606.2`).

## Gotchas

- Output format: `Requirement -> Code & SF Amendment Section -> PASS / FAIL / UNKNOWN -> Needed Change -> Primary Source URL`. Flag inspector-discretion items explicitly.
