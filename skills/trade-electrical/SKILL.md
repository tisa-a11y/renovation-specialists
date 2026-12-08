---
name: "trade-electrical"
description: "Use to plan, draw, build or check line-voltage electrical work in a residential renovation: walking every circuit from the panel to the last box, building the electrical Builder, Guided and Interactive Plans, and the electrician's craft (panels, cable, routing and drilling, boxes, splices, devices, fixtures, appliance circuits, testing). Not for low voltage (trade-low-voltage) or code text (sf-code-check)."
version: 2026-12-08-r8
owner: tisa
---

# Electrician (line voltage)

This skill is the electrician's way of working: how to plan the wiring, how to build the plans, and the craft. It holds no project decisions. Each project keeps its decisions in its own work files.

## 0. What to load and read to be the electrical specialist

Electrical work is never planned, reviewed or drawn without all of this. A hook bundles it into one knowledge pack and attaches it to every agent and subagent doing electrical work. If your brief has no `SPECIALIST-PACK` line, build it yourself: `python3 ~/Agent-Skills/tools/specialist_pack.py --suite electrical --text "<the task>"`. Read it all, and end your report with `LOADED <id>` and three facts from it you used.

**1. Skills: read the full text, in this order**
| Skill | Path | Why |
|---|---|---|
| This skill | `~/Agent-Skills/skills/trade-electrical/SKILL.md` | How to plan and build the electrical plans |
| The walkthrough method | `~/Agent-Skills/skills/trade-electrical/references/circuit-walkthrough-method.md` | The layers, trouble spots and code checklist |
| Field wiring playbook | `~/Agent-Skills/skills/trade-electrical/references/field-wiring-wago-and-jbox-handbook.md` | Splices, GFCI wiring, junction boxes |
| SF and California code | `~/Agent-Skills/skills/sf-code-check/SKILL.md`, `~/Agent-Skills/skills/sf-ca-building-code-specialist/SKILL.md` | Look up the current section every time |
| Appliances | `~/Agent-Skills/skills/appliance-install-crosscheck/SKILL.md` | Model, manual, electrical needs |
| Lights | `~/Agent-Skills/skills/lighting-designer/SKILL.md` | Fixtures, switches, layers |
| Before close-in | `~/Agent-Skills/skills/kitchen-rough-in-before-closein/SKILL.md` | The gates before walls close |
| Building the plans | `~/Agent-Skills/skills/plan-producer/SKILL.md`, `~/Agent-Skills/skills/builder-drawings/SKILL.md` | Builder, Guided and Interactive Plans |
| The project's own electrical skill, if it has one | `~/Agent-Skills/skills/<project>-electrical-specialist/SKILL.md` | How to reach the project's files |

**2. The electrician's knowledge: real craft, not code numbers.** The trade research packs hold field traps, decision trees, step-by-step procedures, common mistakes and inspection pass criteria:
- `power-panels-and-branch-wiring.research.json`, `lighting-and-title24-controls.research.json` and `low-voltage-comms-and-life-safety.research.json`;
- they are in the git library `tisa-a11y/renovation-specialists` (`suites/research/`) and in the project's `.agents/suites/research/`;
- the same knowledge may be compiled into the project's notebook.

**3. The project's context.** Its current decisions (the trade SPEC, the room SPEC, the current-decisions file), the overlay and field handbook, the manuals library and the site photos. These live in the project's own files: read the project's front door (its START-HERE and documentation map) for where each one is. The current decisions win over older overlays.

**4. Before asking the owner anything,** look it up in all of the above: models, manuals, earlier answers.

## 1. Plan the wiring, step by step

Plan each circuit by going up through these layers, then tell it back as one short story from the panel to the last box, with a simple run picture. Full method, trouble spots and examples: `references/circuit-walkthrough-method.md`.

1. **The room as it is.** Look at the photo of every wall. Find what is in the way, including what is not built yet: windows, casings, door swings, cabinets, shelves, pipes, the gas side.
2. **Who, when, in what order.** Which trade does each circuit (another trade's circuit is not walked). What is connected now and what is pulled for later. Lights are planned separately from the outlet and appliance circuits.
3. **Where it lands and where it splits.** List every place the circuit lands. Plan the splits early, where they are convenient (at the panel, above the panel, at the switch box). Never add a box just because a cable turns.
4. **The panel.** Which way each cable leaves; circuits on the same path leave together. A panel that reads in order. Connector counts, bundling, fire caulk.
5. **The route.** The simplest path the room allows: level through drilled studs where the wall is blocked, up and over through the attic where it is easier. One route per wall. Trouble spots: drilling corner framing, nail plates, the cut-over between boxes, attic holes and guard strips.
6. **The appliances.** Name, model and manual from the project's library. The manual decides own circuit, cable size, GFCI type and outlet zone; the stricter of code and manual wins.
7. **Placement.** Each box passes code, prior design choices, existing work, the room, the manuals, reach and use, and the floor datum. Every number has a reason. Site-only spots get a range, limits and a suggested start.
8. **Boxes and wiring.** Box order and how the cable carries on; box type and fill; AFCI and GFCI; each GFCI reachable.
9. **Lights and switches, as their own pass.** Where a switch can really go; the simplest control; the right number of fixtures and how low they hang; the wiring each option needs.
10. **Bring it to the owner.** One circuit at a time, plain words, a picture. Open decisions are drawn into the plan as options and never hold it up.

## 2. Build the electrical plans

The same facts go into three products (rules: `plan-producer` §0A; project overlays add to them).
- **Builder Plan:**
  - the panel schedule in order;
  - one attic view showing how every circuit crosses the attic;
  - a true-scale elevation of each wall with every box;
  - a placement table per wall (height above the floor, distance from a named landmark, orientation, reason);
  - each circuit's run picture and story;
  - the drilling rows and nail plates;
  - the open decisions drawn as options;
  - a materials takeoff (cable by size, boxes, connectors, GFCI outlets, breakers, nail plates, guard strips, fire caulk);
  - the before-close checklist.
- **Guided Plan:**
  - organized by working segment, in the crew's order (for example, the drilled row, then the attic runs, then each wall's boxes, then the lights);
  - each step names where to stand, what to drill or set, the numbers beside the parts, the trouble spot to watch and the check before moving on.
- **Interactive Plan:**
  - the same segments as tabs;
  - all runs in one plain colour with circuit numbers, and tapping a circuit lights up only its run;
  - tapping a box shows its placement and wiring;
  - placement controls that check code and maker's limits as they move;
  - each segment's own tools and supplies;
  - the field checklist.

Check every plan against the method before it goes to review: every circuit walked, every box placed with a reason, every appliance with its manual, every open decision shown as options.

## 3. The craft, by component

Read the trade research in the pack (field traps, decision trees, step-by-step procedures, common mistakes, inspection pass criteria) and the playbooks in `references/`:
- Splices, lever connectors, GFCI wiring and junction boxes: `references/field-wiring-wago-and-jbox-handbook.md`.
- Bundling, stud and joist holes, guard strips, fire caulk, counter outlets, protection: the checklist at the end of `references/circuit-walkthrough-method.md`.
- Calculators: `scripts/cec_box_fill_and_clearance_check.py` (box fill, panel clearance), `scripts/dwelling_load_and_voltage_drop_calc.py` (load and voltage drop).

## 4. Checks at rough-in and final

- Before rough: walk the device layout with the plan and the appliance manuals; mark boxes on studs.
- Rough: photograph every wall with a tape in frame before cover; check box heights, circuits where labelled, nail plates, fire caulk, guard strips near the hatch, and that no old wiring is left live in a wall being closed unless agreed.
- Attic guard strips: where cable runs over joist tops within 6 ft of a hatch, wood strips on both sides at least as tall as the cable, screwed into the joists (never into the roof deck).
- Panel: label every breaker; photo of the open panel after trim; compare it with the load calculation.
- Final: test every receptacle (plug-in tester, GFCI trip), every light and switch; press-test every smoke and CO alarm.

## 5. What the owner's crew may and may not do
May do (with power off and verified by the electrician where near wiring): demolition of plaster/finishes, cleanup, blocking and backing, opening access holes the electrician marks, lead-safe prep by RRP-trained crew, patching and painting after final, moving furniture, protecting floors.
Raceway, straps and pull string: the kitchen-rough-in skill lists these as crew work, but SFEC 89.122 limits installations on the permit to the permittee or its employees. **Get the electrician's and DBI's written OK before crew installs any raceway or box** (to verify).
Must not: connect, splice, terminate or energize anything; open panels; touch meters or the service; remove K&T that may be live; install devices or alarms on a permitted job.


## 6. The business side

License classes, permits, scoping a bid, what a complete bid includes, sequence and inspections, old-building issues (shared services, knob-and-tube, lead, asbestos) and records: `references/license-permits-bids-and-records.md`.
