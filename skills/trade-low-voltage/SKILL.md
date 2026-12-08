---
name: "trade-low-voltage"
description: "Use when scoping, bidding or checking low-voltage work for San Francisco residential renovations — data/network cabling, doorbells and intercoms, cameras, thermostat wiring — and deciding if it is C-7, C-10 or C-20 work and needs a permit. Not for line-voltage circuits (trade-electrical)."
version: 2026-12-03-r2
owner: tisa
---


# Trade: low voltage

## 1. What this trade covers
In San Francisco multi-unit residential renovations:
- Data and network: Ethernet runs, structured-media panel, Wi-Fi access points and mesh backhaul, coax, ISP entry (Masonic has had failed Ethernet/mesh — see home-connectivity notes).
- Entry: doorbells, video doorbells, building intercom / door-release (strikes), mailbox/entry panels.
- Cameras: wired PoE cameras, recorders (NVR), exterior mounting.
- Thermostat wiring for furnaces and heat pumps (the active project furnace job).
- Coordinate smart-home/lighting controls and garage-door sensors with the properly licensed installer. In San Francisco, [DBI E-03 p.2](https://www.sf.gov/sites/default/files/2023-11/IS%20E-03.pdf) excludes lighting controls, low-voltage light fixtures/controls and building automation from C-7 communications scope. Route that scope to trade-electrical for the appropriate permit/license determination; do not infer scope solely from voltage. HVAC system controls remain subject to the C-20 scope and DBI review described below.

Hand-offs:
- Any new 120V/240V outlet, transformer feed, power supply circuit, or PoE switch circuit → trade-electrical (C-10).
- Furnace/air handler and its thermostat as part of the HVAC system → HVAC contractor (C-20 covers thermostatic controls in connection with the system).
- Smoke/CO alarms and any **fire alarm system** → trade-electrical (C-10); C-7 expressly excludes low-voltage fire alarm.
- Code questions → sf-code-check. Pre-drywall conduit and box placement → kitchen-rough-in-before-closein.

## 2. License and permit
**Which license (CSLB):**
- **C-7 Low Voltage Systems**: energy-limited systems not over 91 volts — telephone, sound, cable TV, closed-circuit video, satellite, instrumentation and temperature control, low-voltage landscape lighting. **Not** low-voltage fire alarm.
- **C-10 Electrical**: any electrical wiring or equipment, including low voltage and fire alarms. Use a C-10 when the job also needs line-voltage power (new outlet, transformer, door strike power supply on a new circuit).
- **C-20 HVAC**: includes humidity and thermostatic controls connected to the system it installs. A furnace contractor normally runs its own thermostat cable.
- Specialty contractors may do work incidental and supplemental to their class (B&P Code 7059); a C-7 adding a line-voltage circuit is not that — to verify case by case.
- DIR certification is not required for electricians working for a C-7 within its scope, or for connections under 100 volt-amperes.
- The CSLB minor-work threshold is USD 1,000 from 2025-01-01, but it is not a blanket exemption: permit-required work or employing workers defeats it. Confirm total project price and current statutory conditions. See the [CSLB AB 2622 notice](https://www.cslb.ca.gov/Resources/PressReleases/2024/AB2622.FINAL.pdf).

**Permit in SF (SFEC Art. 89):**
- DBI electrical permits go to registered licensed contractors; a C-7 may pull them **for low-voltage work only**.
- **Exempt**: installing data or communications cable and outlets in an R-3 or in an individual residential unit of 3,000 sq ft or less, **if** the system does not monitor or control equipment or life-safety functions (SFEC 89.121(G)). So a plain Ethernet or coax run inside one unit is typically exempt.
- **Not exempt** (permit categories on the DBI worksheet): security systems (by component count), energy management/HVAC/low-voltage controls (by floors), data/communications in common areas or building-wide (by cable count), garage door operators. Building-wide intercom, cameras on a multi-unit building, and thermostats that control equipment are likely permitted work — confirm with sf-code-check and DBI.
- Homeowner permits are for stand-alone single-family dwellings only; both buildings are multi-unit, so a licensed C-7 or C-10 pulls any required permit.

## 3. Scoping it
Collect before bids:
- Floor plans with each drop marked: room, wall, height, type (data, coax, camera, AP, doorbell, intercom station, thermostat). Use the governing drawing (renovation-governing-docs).
- ISP entry point, modem/router location, where the network head-end (patch panel, switch, NVR) will live and whether it has a receptacle (if not, trade-electrical).
- Existing cable photos: types (Cat5e/Cat6, RG6, old phone, thermostat wire conductor count), labels, routes through attic/basement/lightwells.
- Intercom: make/model of existing system, number of stations, door strike type and power, whether each unit's station is shared wiring.
- Cameras: each view, mounting surface, distance to head-end; privacy limits (no views into neighbor or tenant private space — to verify legal limits).
- Thermostat: equipment make/model and the thermostat's wiring needs (C-wire, conductor count) from both manuals (appliance-install-crosscheck).
- Which walls are open now; which are lath and plaster.
- Tenant access needs and which units are affected.

Bidder package: marked plans, device list with models, photos, head-end location, permit expectation, schedule, and the owner-crew split.

## 4. What a complete bid includes
- License class and number (C-7 or C-10), DBI registration if a permit is needed.
- Cable type per run (e.g. Cat6, RG6, 18/5 or 18/8 thermostat), plenum/riser rating where required (to verify with sf-code-check), drop count, termination (jack or patch panel), labeling scheme.
- Testing: certified or verified test results for each data run, delivered as a file.
- Equipment: who supplies switch, APs, NVR, cameras, intercom stations; model numbers; licenses/subscriptions.
- Power: what line-voltage work is needed and who does it (should be priced by a C-10 if not included).
- Permit and inspection fees, or a written statement that the scope is exempt and why.
- Firestopping of penetrations between floors and units.
- Exclusions: drywall/plaster patch, paint, ISP charges, line voltage.
- Warranty on labor and equipment; as-built drop map.

Red flags: no test results; untwisted or stapled-through cable; "no permit needed" for a building-wide intercom or camera system without explanation; a C-7 proposing to add 120V circuits; cameras aimed at tenant doors or windows.

## 5. Sequence and inspections
1. Decide drop locations with the device plan before rough-in; set boxes or low-voltage mounting brackets and pull string/conduit while walls are open.
2. Line-voltage rough (trade-electrical) and low-voltage rough happen in the same open-wall window; keep separation from power wiring per code (sf-code-check).
3. If permitted: rough inspection before cover.
4. Drywall/plaster, paint.
5. Terminate, mount devices, test, label.
6. Final inspection if permitted; deliver test report and as-built.
Thermostat: HVAC contractor sets location and wire with the equipment; tested at HVAC commissioning.

## 6. Old-SF-building issues
- **Balloon framing and lath and plaster**: fishing is slow; use attic/basement and closets; firestop every floor-to-floor penetration.
- **Shared buildings**: intercom and entry wiring is common to all units; work affects every tenant. Plan cutover times and notice.
- **Old phone and doorbell wiring**: reuse is tempting but often undersized; old doorbell transformers are on line voltage — replacing one is electrical work.
- **Lead paint**: pre-1978; cutting plaster or trim over 6 sq ft of painted surface brings EPA RRP — the low-voltage firm needs RRP certification or the RRP-trained owner crew does the cuts.
- **Asbestos**: test plaster or ceiling texture before cutting (to verify BAAQMD triggers).
- **Exterior and lightwells**: weather-rated boxes and drip loops; anchor cameras into structure, not stucco only.
- **Wi-Fi through plaster**: lath and plaster blocks signal; wired backhaul to APs usually beats mesh.

## 7. Quality checks
- Rough: photo every wall with a tape in frame; drops at marked heights; cable not crushed, kinked or stapled; separation from power; pull string left in conduit.
- Final: every data run tests pass with a report; every jack labeled to match the patch panel; doorbell/intercom tested from each unit and door; door strike releases; cameras recording with correct views; thermostat calls heat (and cool) and the C-wire works.
- Keep: permit card and sign-off (or the written exemption basis), test reports, as-built drop map, device manuals, admin credentials stored securely (not in Beads text), warranty, invoices.

## 8. Owner-crew tasks
May do: open and patch walls, blocking for mounts, drill marked access holes, pull string, run conduit or cable in an exempt single-unit data job (still to code — sf-code-check), mount brackets, label, paint.
Must not: touch line-voltage, transformers or door-strike power supplies; work on fire/smoke/CO systems; install on a permitted job unless the permit holder agrees in writing (SFEC 89.122 limits work to the permittee or its employees — to verify how DBI applies this).

## 9. Records
Beads: objective, unit/area, drop plan version, contractor and license, permit number or exemption basis, test results status, open items and owners, tenant notices, credentials location (not the credentials).
Project hub: drop map, bids, photos by wall and stage, test reports, permit documents, manuals, warranty, as-builts.

## Sources (checked 2026-10-27)
- https://www.cslb.ca.gov/About_us/Library/Licensing_Classifications/Licensing_Classifications_Detail.aspx?Class=C-7
- https://regulations.justia.com/states/california/title-16/division-8/article-3/section-832-07 (16 CCR 832.07, secondary copy)
- https://www2.cslb.ca.gov/about_us/library/licensing_classifications/Licensing_Classifications_Detail.aspx?Class=C10
- https://www2.cslb.ca.gov/about_us/library/licensing_classifications/Licensing_Classifications_Detail.aspx?Class=C20
- https://www2.cslb.ca.gov/Resources/GuidesAndPublications/OwnerBuildersPamphlet.pdf
- https://law.justia.com/codes/california/code-bpc/division-3/chapter-9/article-4/section-7059 (search result only; not opened)
- https://sf.gov/apply-electrical-permit
- https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_building/0-0-0-84723 (SFEC Art. 89)
- https://media.api.sf.gov/documents/DBI_Worksheet_for_Electrical_Permits.pdf
- https://dir.ca.gov/dlse/ECU/ecu_faq.htm
- https://www.epa.gov/sites/production/files/documents/sellsheet.pdf

To verify: whether a building-wide intercom/camera job at a 2–4 unit building needs a DBI permit; plenum/riser cable and power-separation requirements; camera privacy limits for rentals; B&P 7059 incidental-work boundary for C-7 adding power; BAAQMD asbestos triggers; owner-crew work under a contractor's permit.
