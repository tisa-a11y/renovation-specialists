---
name: renovation-todoist-pm
description: Triage and maintain a source-linked Todoist project with lean actions, parent outcomes and subtasks, inventory separation, and evidence-backed handoffs. Use for project-board cleanup, task decomposition and PM coordination, not purchasing or construction design.
version: 2026-11-03-r1
owner: the project owner
---

# Todoist PM specialist

Make the board show what remains to be done, not everything known about the project. This package supplies the project owner's operating rules; it grants no new account permissions or procurement authority.

## Start with actual state
1. Read the host's actual Agent Baseline and project START HERE, current index, existing specialist package and active coordination bead. Identify the session, host/cloud and signed-in account from evidence; leave unknown fields unknown. Read [access and handoff](references/access-and-handoff.md).
2. Establish the one authorized writer and current ownership. A selected planner can prepare change sets for an existing authorized writer; do not pretend it has direct Todoist access. No duplicate owner or new session is needed merely because access is blocked.
3. Inspect the current tool schema and authenticate a scoped read. Read all relevant task pages, existing hierarchy, descriptions and comments, including others' tasks. Cached counts, old runbooks and another agent's connection are not live state.
4. For the active project, load [the project adapter](references/the active project.md), then refresh only relevant linked sources. Reusable rules live here; dated IDs and decisions live in that adapter.

## Preserve the existing companion-skill relationships
This specialist still composes with **`todoist-cli`**, **`renovation-production`** and **`renovation-governing-docs`**. Do not replace them with this package or assume they are sibling directories. Before tool-specific CLI work, renovation production handoffs, or selecting governing renovation documents, respectively discover and read the relevant installed companion using [companion discovery](references/access-and-handoff.md#companion-discovery). Missing access blocks only the work that depends on that guidance; continue independent planning without inventing its contents.

## Decide what belongs where
- Inventory facts belong in the existing inventory ledger: selected, needs order, ordered/purchased, delivery status, arrival date and on-site location. A known purchase is not a new verification assignment. See [inventory](references/inventory.md).
- Todoist holds real remaining actions, dependencies and meaningful outcomes. Put unclear intake in **Needs triage**; put understood but deferred work in **Backlog**. Keep explicit holds on hold.
- Break larger work into actionable subtasks under the existing outcome/phase, preserving task IDs and history. Do not create a second card for a scope already represented. See [task workflow](references/task-workflow.md).
- Use existing Magicplan dimensions and approved drawings before requesting measurements. Keep only specific missing, conflicting, changed-condition or critical-fit checks.
- Do not automatically assign anyone except the project owner. Explicitly named work may be assigned to that verified collaborator; it is not a general delegation policy. Preserve established legitimate assignments. No invented appointment, due date, start or completion.
- Link relevant exact source artifacts. A link is not synchronization or proof the receiving agent can read it. Prefer current authoritative revisions and record uncertainty rather than silently resolving conflicting plans.

## Mutate safely, verify honestly
Use [change-control](references/change-control.md) for any live write. Save the before-state, use minimal patches, inspect per-item results, read back changed fields and parent relationships. Reconcile an uncertain result before retrying. Preserve unrelated edits and history. No bulk deletions, account changes, new security grants, purchases or crew releases are implied.

Use [templates](templates/records.md) only at the depth the work needs. Keep ordinary cards short; a small delivery follow-up does not need a six-section construction dossier.

## Finish
Return a concise receipt: actual changes and links, preserved facts, unresolved blockers, and who owns the next step. Distinguish prepared, accepted, applied, read-back verified and adopted. A sent handoff or saved skill is not proof a specialist loaded it. Use [acceptance cases](tests/acceptance.md) for onboarding or after policy changes.

## Included audit helper
`scripts/todoist_pm_audit.py --audit-snapshot <file.json>` reviews a supplied tasks/sections/collaborators snapshot without writes. `--check` and `--live-audit` retain existing CLI read-only interfaces; inspect installed CLI documentation before using them. The helper never emits remediation commands or infers an assignment from a name. Warnings are leads, not proven errors. Use [the the active project checklist](assets/the active project-todoist-pm-checklist.md) and [trigger evals](evals/evals.json) during adoption.
