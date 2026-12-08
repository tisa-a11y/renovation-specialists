# Changelog

## [2026-12-05-r6] - 2026-12-05
- What: task-triggered pointers to the shared inventory and shopping workflow (`renovation-inventory-and-accounting/references/inventory-and-shopping.md`). The materials paragraph of `PM-OPERATING-CONTEXT-ADDENDUM.md` covers prompt facts with source, visible unknowns, and a small stock check for the next work package. The SKILL sprint line points to the current inventory record and shopping view. The same text is in the three Unit 4 pm-source-context overlay copies; they name the skill and file rather than a relative link, and add the Unit 4 adapter and `work-control/inventory/README.md`. Pins are updated. Previous 2026-12-05-r5.
- Why: oversight `PM-INVENTORY-AND-SHOPPING-SYSTEM-PLAN-R1.md` (3d9a6e9f), accepted by root in `INVENTORY-ROOT-IMPLEMENTATION-DECISION-R1.md` (unit4-d34.6). Who: Claude Code `3fdd99f4`.

## [2026-12-05-r5] - 2026-12-05
- What:
  - `references/workers/minutes-intake.md` is now the one governing **capture contract**. It covers:
    - every substantive topic, including no-action discussion;
    - source wording kept apart from interpretation;
    - qualifiers and corrections, which invalidate pending dispatches;
    - progressive saves of the same record, with the last-covered segment;
    - a topic-by-topic coverage check before handoff, independent of save success;
    - triage from the record, not a summary;
    - a compact record shape inside the existing minutes.
  - Its required context and result gain the available and covered segment, plus topic coverage, mirrored in `workers.json`.
  - `voice-and-receipts`, `session-state` and `SKILL.md` add short pointers to the contract. `session-state` also retains the last-covered boundary and coverage state.
  - The archive rule ("every action has a verified disposition") now reads "every substantive item has a recorded disposition and every routed action a verified link". This is changed in SKILL, minutes-intake, publication-follow-through, session-state, worker-context, onboarding, backend-context, readiness, voice-and-receipts and `workers.json`, so no-action items, questions and capture gaps are not dropped.
  - The same text is in the three Unit 4 pm-source-context overlay copies, including their drive-destinations and current-context, with OVERLAY.json pins updated. There is no plugin version change.
  - Previous version: 2026-12-04-r4.
  - **Review R1 repairs** (`PM-CAPTURE-ROOT-INDEPENDENT-REVIEW-R1.md`, a0b17650):
    - **F1:** the remaining operative deferral-to-card clauses now follow the human-trigger card rule: the question, source, reason and return condition are kept in the minutes and briefing, a matching existing card gets the factual update, and a new card needs an actual human request or an approved proposal. This covers `voice-and-receipts` and the overlay `drive-destinations` lines 103 and 110.
    - **F2:** recording dispositions is capture accounting, not archive eligibility. The original moves only when every routed action is verified, no capture gap is unresolved and no proposal or choice is still waiting. A recorded deferral counts as routed unless project rules keep it in intake; a purely factual original moves once its visible receipt exists, and the receipt's review state stays separate. This is applied at all 26 long and 25 short archive sentences.
    - The Unit 4 overlay editions name the rule-8 exception: unresolved decisions and proposals stay in to-triage, and fresh receipts stay visible until seen.
    - Pins are updated.
- Why: oversight `PM-MINUTES-CAPTURE-CORRECTION-PLAN-R1.md` (a85690ec) accepted by root in the P5 amendment (unit4-d34). Tisa and John rely on the minutes, and a successful save proves persistence, not faithful capture. Who: Claude Code `3fdd99f4`.

## [2026-12-04-r4] - 2026-12-04
- What: the briefing paragraph's operational sentence ("turn explicitly deferred decisions into reused-or-created Todoist tasks") is replaced with the governing rule. The deferral is recorded with its question, source, reason and return condition, and no task is needed just to keep it. A matching existing task may get a factual update. A new card needs an actual human request or an approved proposal. The archive paragraph now says "deferred decisions, and their linked tasks if any". The parking sentence in working-with-people and warm-human-guidance no longer routes a deferral to Todoist. The same text is in the three Unit 4 pm-source-context overlay copies, with pins updated. Previous 2026-12-04-r3: r3 corrected the policy paragraph but left this operational paraphrase in the same body.
- Why: oversight residual `PM-Deferral-Operational-Clause-Residual-R2.md` (e5efcdb8) via root. Who: Claude Code `3fdd99f4`.

## [2026-12-04-r3] - 2026-12-04
- What: an explicitly deferred decision is recorded (question, source, reason, return condition) and may update a matching existing card factually. The deferral alone no longer creates or assigns a card: a new card needs an actual human request, or a proposal queued in the intake for the owner to approve and assign. The same clause is replaced in SKILL.md, onboarding, session-state, current-context, worker-context, voice-and-receipts, working-with-people, warm-human-guidance and the briefing-preparation and todoist-operator worker references, and in the Unit 4 pm-source-context overlay copies. Previous 2026-12-04-r2.
- Why: oversight residual `PM-Frontdoor-Deferred-Task-Authority-Residual-R1.md` (8acb9abf) via root; renovation-todoist-pm r5 human-request card rule. Who: Claude Code `3fdd99f4` (unit4-d34).

## [2026-12-04-r2] - 2026-12-04
- What: `references/onboarding.md` and `references/session-state.md` now name `work-control/project-manager-state/CURRENT.md` as the PM front door to read first; dated files in that folder are history. They no longer say "do not assume CURRENT.md exists". The Unit 4 PM source-context copies in the plugin overlay (onboarding, session-state, drive-destinations, current-context; 3 copies each) carry the same change, with pins updated.
- Why: root's work-control/PM disposition R2 (`2bd3e34e`): keep the existing PM home and correct it in place as the one operating front door. Who: Claude Code `3fdd99f4` (unit4-d34 / P5, jg-gcl.61).

## [2026-12-04-r1] - 2026-12-04
- What: the renovation PM's verification links (1 in SKILL.md, 5 in references/workers.json) now point to `renovation-verification-before-completion`, the renovation/PM edition, instead of the coding `verification-before-completion`. No other change. Why: plugin slice (a) decision (b), renovation VBC identity split; requested by 6d0fe0fc before the Unit 4 rename/caller transaction (jg-gcl.61). Who: Claude Code `49c6eff0` (path; systems 3fdd99f4 accountable).
