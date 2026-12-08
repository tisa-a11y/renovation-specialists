---
name: "sf-ca-building-code-specialist"
description: "Deep SF/California code analysis for San Francisco residential renovations: existing-building path (CEBC levels), plan-check replies, DBI pre-app meetings, equivalencies, all-electric and rental overlays. For a quick yes/no or permit check, use sf-code-check."
version: 2026-12-04-r2
owner: tisa
---


# SF / California building code specialist

This is the deep version of `sf-code-check`. Use `sf-code-check` for quick questions (is a permit needed, who can pull it, one section lookup). Use this skill when a question turns on how the codes fit together. Typical cases: which part of the existing-building code governs, how an SF amendment changes the state text, how to answer a plan checker, whether to ask DBI for a binding pre-application ruling or an equivalency, or whether a scope trips the all-electric, smoke-alarm, Title 24 or Rent Board rules.

Never answer from memory. Every requirement gets a section number, the edition, the SF amendment if any, a P (primary) or S (secondary) flag, and a URL. Anything not read in primary text in this session or the reference files is marked **to verify**. The reference files were checked 2026-10-27/28. Re-open the source before relying on a fact for a permit, a bid or a tenant notice, and re-verify anything older than six months.

Related skills (point to, don't repeat): sf-code-check (quick version and permit routing), appliance-install-crosscheck (manual vs code; the stricter governs), contractor-permit-writing (permit packets, response letters), kitchen-rough-in-before-closein, permits-adu-legalization, trade-electrical, trade-plumbing, trade-gas-fitting, trade-hvac, trade-fire-protection.

## 1. Pin down the building first (before reading any section)

Record these in Beads before analysis. A wrong answer here makes every later answer wrong.

1. **Occupancy.** R-3 (one or two dwelling units, regulated by the CRC unless SF or DBI says otherwise) or R-2 (3+ units, regulated by the CBC). Check the official use and unit count on the Property Information Map (sfplanninggis.org/pim) and the 3R report. the active project building is multi-unit R-2. multi-unit Edwardian buildings is a two-address building: confirm with DBI whether it is treated as a two-family R-3 or as R-2. That affects the CRC vs CBC path, smoke-alarm power source (Housing Code 911) and separation rules.
2. **Type of construction.** Almost always Type V-B wood frame here. Note balloon framing, any 1-hour assemblies, and whether the building is sprinklered.
3. **Year built and permit history.** The year sets which old code the existing work is judged against (SFEC 89.116 protects existing wiring that met the code when installed). It also matters for soft-story screening (permit applied for before 1978-01-01), unit legalization (unit existed before 2013-01-01), lead-paint rules (SFEBC 327) and the investigation-fee reduction for pre-1967 or pre-ownership work.
4. **Historic status.** Ask SF Planning (PIC preservation planner) whether the building is a historic resource. If it is and you want relief to keep character-defining features, use DBI IS G-07 to request a CHBC memo (free at the PIC; included in HRR fees).
5. **Stories and units.** Habitable stories (3 or fewer vs 4+ changes Title 24 ECC verification and heat-pump rules), unit count (5+ units triggers Housing Code 909 alarm systems; 6+ units triggers SFEBC 307.3 attic draftstops on 50 USDk+ jobs; 3+ units triggers SF Fire Code 409 disclosures) and conditioned floor area of each unit and the whole building (needed for the all-electric 80% test).
6. **Rental status.** Occupied, vacant, or to be re-rented. Rent Board, Civil Code 1954 entry and temporary-relocation rules apply to occupied units.
7. **Permit application date.** It sets the code cycle: on or after 2026-01-01 means the 2025 California codes and 2025 SF amendments, with no grace period. It also sets the all-electric rule: Major Renovation applications on or after 2026-07-01.

## 2. Which code governs (the reading order)

1. **SF amendment first.** It can add, replace or delete state text. In DBI's amendment PDFs, shaded text is unchanged state code, plain text is SF's, and an arrow marks a deletion. The cover pages still show 2022-era dates, so treat the adopting ordinances as authoritative for dates.
2. **The California part** (2025 Title 24): CBC Part 2, CRC Part 2.5, CEC Part 3 (NEC 2023 base), CMC Part 4, CPC Part 5, Energy Part 6, CFC Part 9, CEBC Part 10, CALGreen Part 11.
3. **Which state agency's amendments apply.** For housing that is HCD (HCD 1 / HCD 2 banners) plus SFM for fire and life safety. Ignore DSA, OSHPD and BSC-only amendments.
4. **DBI Administrative Bulletins and Information Sheets.** These are interpretations and procedures. They bind plan review but cannot override the code.
5. **Local non-building law.** Housing Code (maintenance standards for existing rentals), Rent Ordinance (Admin Code Ch. 37), Planning Code, Fire Code, Health Code.
6. **Appliance listing and manual.** Where the manual is stricter it governs (CMC/CPC require install per listing).

Applicability first: use `sf-code-check` step 1 (edition keyed to DBI acceptance for plan review, SFBC `101A.4.1`). Within the codes, `101A.7.1` addresses specific versus general provisions and `101A.7.2` conflicts among the codes and regulations it lists ([current publication](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_building/0-0-0-91624)). A code requirement, a listing/OEM instruction, a proposed QA step, an owner preference and an observed condition answer different questions; there is no single ranking among them. A dated reference is not proof that it applies.

## 3. Existing-building path (2025 CEBC as amended by SF)

Full details: `references/existing-buildings-cebc.md`. In outline:

- **Classify the work**: repair (Ch. 4), alteration Level 1 / 2 / 3 (Chs. 7–9, work area method), change of occupancy (Ch. 10), addition (Ch. 11). The prescriptive method (Ch. 5) is the alternative. HCD leaves the work area and performance methods to local adoption. SF amends Chapters 7–11 and expressly does not adopt Chapters 12–15, which indicates the work area method is in use in SF. Confirm with the plan checker which method the drawings must state.
- **SF triggers that apply under any method**: SFEBC 304.5 (substantial non-structural alteration on two-thirds of stories within two years brings the whole building to the 304.4 lateral standard), the substantial structural alteration definition (more than 30% of floor and roof area supported by altered gravity elements), 307.1 smoke alarms, 307.2 fire-alarm sound upgrade (99,000 USD+ job), 307.3 attic draftstops (R-2 with 6+ units, 50,000 USD+ job), 327 lead-safe work practices, and 328 asbestos notice.
- **Not structural?** Still check 304.5 by counting every alteration permit in the prior two years.

## 4. How to answer a question (method)

1. Restate the question as one requirement per line.
2. For each: identify the governing section (SF amendment → state part → DBI sheet), read it, and note the edition.
3. Check exceptions and the existing-building relief (CEBC level, SFEC 89.116, Housing Code "unless legally constructed").
4. Check the overlays: all-electric (`references/all-electric-and-gas.md`), Title 24 alterations (`references/energy-title24.md`), smoke/CO (`references/fire-and-life-safety.md`), rental (`references/housing-and-rental.md`).
5. Compare against the plan and the appliance manuals.
6. Answer in the format below, then record it in Beads.

## 5. Answer format (same as sf-code-check)

Requirement → section (code, edition, SF amendment if any) → pass / fail / unknown against the plan → what must change → source URL with P/S flag. Keep it short. Say plainly when DBI, the inspector or the licensed trade must confirm. Mark judgment calls, and never present a "to verify" item as settled.

## 6. Answering plan-check comments

1. Read each comment and find the cited section. If none is cited, ask the plan checker which section they rely on. That question is legitimate, not combative.
2. Sort each comment into one of four buckets: agree and revise; clarify (the drawings already comply, so point to the sheet and detail); disagree with a code basis; or needs a decision (equivalency, modification or pre-app).
3. Write a numbered response letter that mirrors the comment numbers. For each item give the change made, the sheet and detail, and a cloud with a revision delta on the drawings (AB-031 covers identifying revisions). Contractor-permit-writing has the letter template.
4. OTC rechecks: revise the sheets, email the plan checker for OTC availability (DBI staff directory), then queue at the Permit Center as an "OTC recheck". Bring the full application, plans and revised sheets. P: https://www.sf.gov/recheck-plans-OTC-building-permit-application
5. Disagreement path: plan checker → supervisor → Manager of Plan Review Services → Director. Equivalency and alternate-method questions go to the Board of Examiners (SFBC 105A.1; AB-042).

## 7. Getting a binding answer from DBI

- **Pre-application meeting (AB-028).**
  - Request: email a PDF request letter and drawings to dbi.preapprequests@sfgov.org.
  - Fees (from 2026-09-01): 2,408 USD each for building, mechanical and electrical review, covering up to 4 hours; 602 USD per extra hour. SFFD adds 624 USD plus 156 USD/hour of research if Fire must attend. Fire is needed only for projects of 3+ units.
  - Timing: allow 10 working days to be scheduled.
  - What to send: numbered, specific questions, each with your proposed answer and code citation. Cloud the drawings and cross-reference them to the questions. Show egress paths with arrows.
  - Result: signed notes or a letter, approved, approved with conditions, or disapproved. Attach it to the permit application. Plan review and field inspectors honor it. It lapses if the cited code changes before you file.
  - P: https://www.sf.gov/schedule-pre-application-meeting ; https://media.api.sf.gov/documents/Preapplication_Plan_Review_Packet_9.3.2026.pdf
- **Local equivalency (AB-005).** Use this when you meet the intent of a code section by another means. Several standing equivalencies already exist as bulletins: AB-009 property-line openings, AB-018 EEROs at courts and lightwells, AB-019 fire escapes as egress, AB-020 exiting through a garage in Type V R, and EG-05 for ADUs and legalization. AB-112 infeasibility requests are also filed as AB-005 requests, with two copies of the submittal and AB-005 fees. AB-005's own form and fee: **to verify** (open AB-005 on amlegal, sf_building 0-0-0-93809).
- **Modifications and alternates.** SFEC 89.117 and 89.119 (electrical) and SFMC 302.2 (mechanical) let the Building Official approve an equivalent alternate or a case-specific modification. The Building Code counterparts are SFBC 104A.2.7 (modifications) and 104A.2.8 (alternates). Read their text before citing them: **to verify**, since the SFBC amendment PDF is not public at the expected URL.
- **Surveys.** An electrical survey (SFEC 89.128) or plumbing survey (SFPC 104.3.2.3) gets an inspector on site, for an hourly fee, to establish code status of existing systems. This is useful before buying equipment or closing walls.
- **Board of Examiners.** It hears requests for new materials, alternate methods and code interpretations. It meets only when cases are filed. 49 S. Van Ness, 5th floor; 628-652-3510.

## 8. When to bring in an expediter or code consultant

- **Permit expediter**: worth it when the job needs in-house review or multiple agencies (Planning, Fire, PUC), or when the schedule cost of rechecks exceeds the fee. Not needed for PermitSF online or simple OTC trade permits.
- **Code consultant or architect**: worth it for change of occupancy, unit legalization or ADU, a Level 3 alteration, a 304.5 count near two-thirds of stories, all-electric infeasibility (AB-112 requires independent PE and CEA reviewers), historic CHBC requests, or any equivalency request.
- **Title 24 consultant (CEA/CEPE)**: needed whenever the alteration requires ECC verification or the performance method.
- Check license or credentials and get the scope in writing. The owner remains the party of record.

## 9. Records (Beads)

For each question record:
- the question
- the building facts used (section 1)
- each section cited, with edition, URL and P/S flag
- the result (pass / fail / unknown)
- open items, each with an owner
- the date verified

Record before acting on a consequential answer (ordering equipment, closing walls, serving a tenant notice), and update the record with the outcome. File DBI pre-app notes, survey reports and equivalency approvals in the project hub and link them from Beads.

## Reference index

| File | Covers |
|---|---|
| references/existing-buildings-cebc.md | CEBC methods, repair, Levels 1–3, change of occupancy, additions, SF amendments 304.5/307/503.11, structural triggers, historic |
| references/building-cbc-residential-r2.md | Egress and EEROs, natural light (IE-01), ventilation, ceiling heights and room sizes, unit separation, stairs and guards, bedrooms, closets |
| references/electrical-cec.md | 2025 CEC = NEC 2023 + HCD changes; GFCI, AFCI, 210.52; SF amendments incl. 110.26 deletion, NM, MC, FMC; admin 89.x |
| references/plumbing-cpc.md | SFPC admin and technical amendments, shutoffs, gas piping and testing, water heaters, DWV material limits |
| references/mechanical-cmc.md | Makeup air (resolved), hood, dryer, bath, furnace, venting and SF property-line rules |
| references/energy-title24.md | 2025 alterations: MF 180.2 and SF 150.2 HVAC, ducts, water heating, lighting, ventilation, ECC, forms |
| references/green-calgreen.md | SF Green Building Code thresholds, CALGreen for alterations, AB-093, forms |
| references/fire-and-life-safety.md | SF Fire Code Ord. 39-26, smoke and CO alarms (CRC R310, CBC 907/915), Housing 909/911, disclosures |
| references/housing-and-rental.md | Housing Code heat (corrected), light, room sizes, egress; Civil Code 1954; Rent Ord. 37.9(a)(11), 37.9C, Ord. 3-26; passthroughs |
| references/all-electric-and-gas.md | Ord. 174-25 definitions and exceptions, 80% test, AB-112 (reissued April 2026), M-07, gas-related limits |
| references/open-items.md | What remains to verify, with exact next steps |
