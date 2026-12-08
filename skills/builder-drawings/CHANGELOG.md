# Changelog

## 2026-12-08-r8
- What: §3 rules 13-14: electrical sheets in words (no tag arrows, box size not fill sum, no all-caps); take replaced documents off the live site.
- Why: Tisa 2026-12-08: "the skill is outdated and has rulings instead of general building skills. it's awfully sructured"; "skills should not have rulings that happen jsut once"; "The fucking specialist should have the fucking walk through plans and how to go about building the plans".
- Who: Claude root (Opus), from Tisa's 2026-12-08 session audit

## 2026-12-08-r7
- English first: inspect `_ES` pages only once they are made at publishing (owner, Dec 8). Who: Claude Code root seat (Opus 5.5).

## 2026-12-07-r6
- measure_boundary tags stay in data, plain words on sheets; chains include joints, scribes and inside-corner returns; one fact one value; status words (LOCKED only with an owner ruling); order of work that can be followed; fastening and sealing named and sized, adhesive only where needed; devices checked against trim with the real plate size; checker scope. Who: Claude Code root seat (Opus 5.5).

## 2026-12-07-r5
- §3 rule 5: never "1:1" unless a real full-size template; rule 5a readable text (Blocking) pointing to `plan-producer` §4. Who: Claude Code root seat (Opus 5.5).

## 2026-12-07-r4
- three plan names; Guided Plan rules in `plan-producer` §0A. Who: Claude Code root seat (Opus 5.5).

## [2026-12-06-r3] - 2026-12-06
- What: points to the new front door `plan-producer` (reusable) and the project overlay for where to build, rules, review/publish and docs instead of restating them; superseded-PDF rule split by plan location (wiki git history vs P `_superseded/`). Note r2 was recorded in CHANGELOG but frontmatter stayed r1; r3 realigns.
- Why: one authority for plan production (Tisa 2026-12-06, "every agent will know where to write, how to document ... actually call up the skills"). Who: Claude Code side session (Opus 5.5).

## [2026-12-06-r2] - 2026-12-06
- What: one bullet: a new plan's editable HTML lives in `tisa-a11y/unit4-wiki-pages` `plans/<slug>/` on a pushed branch from the first commit; PDF rebuilt from it with plain Chrome; "How to change this plan" note; new plans only. Previous 2026-12-06-r1.
- Why: Tisa, 2026-12-06 16:55–17:05 PT: "they should have all been built on github to begin with" · "so all the agents actually know where the html for the pdf plans live" · "this is only for newer plans". Who: Claude Code side chat `39da1a10`.

## [2026-12-06-r1] - 2026-12-06
- What: §0 bullet: the staged render goes to Tisa before publication; first complete builder plan + PDF is a save point with open items printed as open; her decisions go back to her with context.
- Why: Tisa, 2026-12-06 PT: "i should be the final decider of whether a plan is ready to be published" [RUL-20261206-11]; "the first complete pdf and plan has to be complete, kind of like a save point" [-26]; decisions "brought back to me" with their context [-10, -20]; modules not in hand wait in work-control [-18, -19]; small issues recorded, not fixed [-17]. Who: Claude Code (claude-code-u4-skills-rules), discovered from unit4-h85.

## [2026-12-04-r7] - 2026-12-04
- What: reusable wording. The description says "a focused renovation job" (not "Unit 4"); the overview heading is "Overview" (not "For Tisa"); the plan's readers are "the lead builder and crew" (not John by name). The project's actual audience now lives in the Unit 4 trade overlay (`project-context/unit4-trade-overlays.md`). Labelled Unit 4 examples and companion skill/API names (`unit4-interactive-plan-builder`, `unit4-ux-ui-and-usability`, `safe_unit4_write.py`) are kept. Previous 2026-12-04-r6.
- Why: plugin v6.3.8 final review F2, root release disposition (ff4.18). Who: Claude Code `3fdd99f4` (jg-gcl.61).

## [2026-12-04-r6] - 2026-12-04
- What: No-screw/no-box zones keep the drawing method; the hard-coded Unit 4 subpanel and DW-bay numbers are replaced by a pointer to the governing record (electrical/SPEC.md subpanel lock, observed 2026-12-02). No project record edited. Previous 2026-12-04-r5.
- Why: Unit 4 content audit U5 (e4e562f6): project dimensions in a shared skill were a second, unverified authority. Who: Claude Code `3fdd99f4` (systems producer; Tisa direction via root 01a23a07; C1 content batch Amendment 4 plan r3 0645da23, plan reviews root PASS AMENDMENT4-ROOT-PLAN-REVIEW + 6d0fe0fc PASS b45c3bdd; jg-gcl.61/.84).

## [2026-12-04-r5] - 2026-12-04
- What: restructured around the complete builder plan (Tisa: builder plan -> DIY teaching units -> focused onsite interactive steps; audience and medium separate). New: resolve the artifact and its real source through the current plan mapping (no universal <room>-plan-data.json; standalone static sources keep their own chain), diagnose the failing layer before editing, name writes in the task record, specialists help create through specialist-consultation (relevant ones only; producer integrates), compose for human use before the first render, verification by impact with inspection of the real new pages. Resolved contradictions: fixed 2-page issues -> pagination by legibility; issue metadata (rev/date/status) belongs in the title block while crew names/dates stay out; '1:1' means equal digital X/Y scale, not life-size print (also noted in the reference). Kept: face-on orientation, dual subfloor/AFF heights, measure_boundary tags, dimension-chain tolerance, orthogonal routes, programmatic SVG, separate EN/ES issues, superseded handling, no costs/D04. Review fix (6d A3-1): specialist proposals that differ from an accepted decision, dimension, tolerance, connection or hold stay PROPOSED, go to the governing route (renovation-governing-docs / owner), and are never integrated as accepted until accepted there; unresolved facts stay visibly unresolved. A3-2: the kitchen mapping example is labelled Unit 4-specific.
- Why: C1 content batch Amendment 3 (plan jg-gcl.61 5e74a365 + v2 delta; proposal R3 f394ee2e). Previous version 2026-11-29-r4 (in git history). Who: Claude Code `3fdd99f4`.
