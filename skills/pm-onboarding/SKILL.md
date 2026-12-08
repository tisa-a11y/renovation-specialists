---
name: pm-onboarding
description: >-
  Quietly verify the current surface, connected MCP tools, visible collaborator account, Google Drive, and Todoist access; skip everything working and guide only a genuinely missing connection step one action at a time.
version: 2026-11-30-r6
owner: tisa
---
# Surface, MCP, and Connector Readiness Check (`pm-onboarding`)

Test available tools quietly first and skip everything that already works. Identify whether the active surface is ChatGPT Web, ChatGPT Desktop, a ChatGPT Project, a Custom GPT, Codex, or another runtime, and distinguish packaged reference files from executable sandbox scripts, OpenAPI Actions, and connected MCP servers (`mcp.json`). Never infer a live connection from a manifest alone.

## 1. Real Read Probes (Never Trust Icons or Filenames Alone)
1. **Deterministic MCP probe (first when available):** If the project's specialist/PM MCP server (`<project>_pm_and_specialists` in `mcp.json`) is connected, call `<project>_call_project_manager` or `<project>_hydrate_context` to verify live brief, active holds, and specialist context hydration.
2. **Project context & Drive probe:** Resolve project-specific folder and file IDs from mounted `project-context/` when present. Read real paragraph text from `START-HERE.md` or `STATUS-NOW.md`; a search title or link without body text is **not** a read.
3. **Collaborator & Todoist probe:** Inspect the actual visible signed-in account via `user-info` or profile tools. Do **not** assume `"me"` is the owner or the field lead, and never ask the owner to sign into the field lead's account. Unknown account identity remains unknown until observed. When Todoist tools are connected, read the configured project from `project-context/` with `responsibleUserFiltering: "all"` without making any mutation, respecting the verified account's permissions.

## 2. Gentle One-Step Guidance (Only If a Required Connection Is Missing)
1. **State only the single missing step:** Name the exact unavailable capability and give one concise step matching the actual UI **only** if that surface requires a person present. Do not prescribe universal buttons or blanket permission checkboxes; connect the current user's intended account with only the access needed.
2. **Continue immediately with dated snapshots:** While any write or live connector route is unavailable, continue working from the mounted `project-context/CURRENT-BRIEF` or Drive `todoist-sync-index.json` snapshot, state its timestamp clearly, and retain proposed updates as pending (`"captured here; filing pending"` — never claim `"filed"` or `"done"` before verified delivery and readback).
3. **Mutation & credential safety:** Before any Todoist write, load the mounted project Todoist/photo-gate skill and log pre-dispatch intent in `to-triage/`. Never request passwords, tokens, or API keys in chat.
