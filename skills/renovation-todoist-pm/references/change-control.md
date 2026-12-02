# Safe live changes and readback

## Preflight
Confirm the exact project, scoped task IDs, target account, authorized writer and authority for this change. Refresh current data just before mutation. Preserve a before-state of fields being changed and related parent/section IDs, plus description/comments/labels needed to avoid loss. Record the observed timestamp. A cached desktop database is a lead, not the authoritative mutation base.

Inspect current provider schema. At package creation, connected Todoist tools exposed:
- `find_tasks`: specify `responsibleUserFiltering: "all"` for full project review; default excludes others. Follow `nextCursor` while `hasMore`, using the same filters. Project/container and raw filter combinations have restrictions; consult actual schema.
- `update_tasks`: maximum 25 per call, send only changed fields. `labels` replaces the entire list; `description` is a replacement, so merge safely. Priorities are `p1`–`p4` strings.
- `parentId` changes hierarchy. Sending `projectId` lifts a task from its section and parent; sending `sectionId` lifts it from its parent. Do not send unchanged container fields. Readback must verify hierarchy after intended moves.
- Assign only a verified collaborator, using the tool's supported field. `"me"` means the authenticated user, not automatically the project owner. Read the account first. Never guess identifier/null semantics across CLI, API and connector.
These observations are dated 2026-11-02; inspect live schemas before use. They are not claims of Antigravity tool availability.

## Durable intent and result log
Before a mutation-intended Todoist worker dispatch or direct task mutation, save/read back intent in the originating to-triage record or that session’s own intake minutes. Include input identity, scoped action/changed fields, task IDs/links when known, actual worker/person ownership, source and intended state. Parent provides the verified file/entry anchor if the worker cannot write documents. Mark dispatched and annotate task readbacks/results in the same log as verified/pending/conflict/failed/uncertain. State/backend/Beads alone is insufficient. Log uncertainty blocks dependent mutation until reconciled; ordinary read-only lookup/synthetic probes do not need a new log.

## Patch protocol
1. Build a concise change set: task ID, expected before, changed fields, reason/source, authorization basis, expected after and rollback plan. Prefer updates/reparenting over recreation. State any completion separately from wording cleanup.
2. Check for concurrent edits. If current values differ from expected, reread and merge or stop that item; do not overwrite a user's edits.
3. Execute bounded changes with the authorized writer. No new grants or credential extraction. A planner sends the change set; only one writer applies it. Do not issue parallel writes to the same project scope.
4. Inspect per-item success/failure. A successful batch wrapper is not proof every task changed. On timeout/unknown result, query the affected task IDs and operation evidence; never blindly repeat creates/completions/comments.
5. Read back title, description, assignee, project/section/parent, labels and other changed fields as relevant. Confirm siblings/history were not lost. Record exact IDs and links. Rerunning the same reconcile should produce zero changes.
6. If a correction is needed, restore only fields this operation changed after checking for intervening edits. Do not bulk restore old snapshots over newer legitimate work. Deletion is not a routine rollback.

## Stop conditions
Complete when the requested changes have readback receipts and remaining uncertainty is explicitly recorded. Stop dependent writes on authentication/permission failure, ownership conflict, unresolved write outcome, ambiguous destructive operation or missing required approval. Continue independent read-only analysis. Report exact blocker without secret tokens. Never bypass by silently switching accounts or execution routes, adding a new connector or extracting a token from local configuration.
