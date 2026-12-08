# Changelog

## 2026-12-08-r8
- What: lights are planned as their own separate pass, not necessarily last.
- Why: Tisa 2026-12-08: "the lights don't have to be last, they're just not where i started. the lights just need to be done spearately".
- Who: Claude root (Opus).

## 2026-12-08-r7
- What: Restructured: SKILL.md opens with loading the specialist, then the wiring plan step by step (the layers), then how to build the Builder, Guided and Interactive electrical plans, the craft by component, checks, crew tasks; licensing, permits, bids and records moved to references/license-permits-bids-and-records.md. The method no longer holds any project's one-off decisions (Unit 4 kitchen facts removed); projects keep those in their work files.
- Why: Tisa 2026-12-08: "the skill is outdated and has rulings instead of general building skills. it's awfully sructured"; "skills should not have rulings that happen jsut once"; "The fucking specialist should have the fucking walk through plans and how to go about building the plans".
- Who: Claude root (Opus), from Tisa's 2026-12-08 session audit

## [2026-12-08-r6] - 2026-12-08
- What: circuit-walkthrough-method.md rebuilt as layers (room; who/when/order; where it lands and splits, planned early; panel; route with corner-drilling trouble spots; appliances; placement against code, prior design choices, existing work, room, manuals, reach, floor; boxes and wiring; lights last; bringing it to the owner), each with think-about, trouble spots and the kitchen example; kitchen circuits told as stories; checklist with corrected bundling bands; worker brief. Never plan electrical without the specialist's skills, contexts (incl. the Unit 4 Specialization Notebook's electrician knowledge base) and SF code. Open decisions go into the plan as options and never delay publishing. Appliance name/model/manual from the manuals library. Who does each circuit (furnace = HVAC contractor).
- Why: her session audit and corrections: "they're like layers in a cake", splits "considered early on", placement "code, prior design choices", "should absolutely not be done without also invoking the specialist".
- Who: Tisa 2026-12-08 (chat), via Claude root (Opus)

## [2026-12-08-r5] - 2026-12-08
- What: method §0 starts with "look first, then ask": find models and uploaded manuals in the project before asking the owner anything.
- Why: Tisa, 2026-12-08: "don't ask what you can already find. the manuals have already been uploaded". Who: Claude Code root seat (Opus 5.5).

## [2026-12-08-r4] - 2026-12-08
- What: method §0, a general questionnaire asked once before planning (boxes, GFCI approach, orientation, switches and lighting, appliances, panel and routes, stages, connectors, wording) and one open-decisions list kept for the job.
- Why: Tisa, 2026-12-08: "The skill should also encompass open decisions and start with a general questionnaire, like what kind of boxes that should be used". Who: Claude Code root seat (Opus 5.5).

## [2026-12-08-r3] - 2026-12-08
- What: new `references/circuit-walkthrough-method.md` and a §7 pointer: walk every circuit from breaker to last box; routing, drilling, fire caulk and bundling rules; AFCI/GFCI per circuit with reachable GFCIs and maker limits; field-decision placement limits; plastic new-work boxes; presenting choices to the owner.
- Why: Tisa, 2026-12-08: "you need to walk through how every circuit is actually run and wired the way i just did" and "use our sessions and how i walked through it with you to update the electrical plan skills". Who: Claude Code root seat (Opus 5.5).

## [2026-12-03-r2] - 2026-12-03
- What: upstreamed the Unit 4 workspace copy's unique files as exact bytes: `tests/test_cec_box_fill.py`, `tests/test_dwelling_load_vdrop.py`. No other change.
- Why: root decision UNIT4-CANONICAL-DECISION item 2 (jg-gcl.61): master-library skills/ is canonical; the Unit 4 tree becomes a declared distribution. Who: Claude Code `49c6eff0` (path; systems 3fdd99f4 accountable).

