---
name: magicplan-live-plan-setup
description: "Set up a safe Magicplan floor-plan workflow using exported Cloud plans/PDFs/SVGs (zero MCP required) or optional remote Magicplan MCP in local IDEs, always duplicating MASTER scans before editing."
version: 2026-12-01-r4
---

# Magicplan Plan Setup & Safe Working-Copy Workflow (Zero MCP Required by Default)

## Overview (What This Skill Is For)

Use this skill to read, duplicate, and share Magicplan room geometry safely without ever mutating an original `MASTER` field scan:
1. **Default Zero-MCP Workflow (ChatGPT Web/iOS/Desktop & Collaborator Accounts):** Work directly from exported Magicplan `2D/3D` PDFs, SVG floor plans, room statistics sheets, or shareable view links stored in Google Drive or attached in chat (paired with `magicplan-web-editing`). **No MCP server is required.**
2. **Optional Local IDE Remote MCP Workflow:** In local desktop IDEs that support remote OAuth MCP (`https://cloud.magicplan.app/mcp`), optionally inspect live project metadata read-only.

## Part 1 — Default Zero-MCP Workflow (Shared Drive Exports + Magicplan Cloud Web)

1. **Never edit, rename, or delete a canonical `MASTER` scan.**
2. **Reading geometry without MCP:**
   - Open the project's exported Magicplan floor-plan PDF/SVG/CSV or canonical room `<room>-plan-data.json` from Google Drive (or user attachment).
   - Cross-check Magicplan rough-scan wall lengths against tape-measured `wall_to_wall` and `clear_between_casings` field notes (treat LiDAR/scan dimensions as approximate until tape-verified).
3. **Creating a dated working copy in Magicplan Cloud (`https://cloud.magicplan.app`):**
   - Check the Projects list first for an existing `<Project> Live Working Copy YYYY-MM-DD` so you do not create duplicates.
   - Duplicate `<Project> MASTER plan` from its project menu, confirm the copy's Plan URL/UUID differs from the `MASTER` plan, and rename only the copy.
   - On the working copy only, open **Files and Sharing -> Get Shareable Link** in **view-only** mode (`2D`, `3D`, photos, and notes enabled as needed) and record the share URL and date in the project's governing docs.

## Part 2 — Optional Remote MCP Reference (Local IDEs Only — Skip When No MCP Is Present)

- If and only if the current host already provides or requests Magicplan's optional remote Streamable HTTP MCP (`https://cloud.magicplan.app/mcp` with OAuth), keep these 3 states distinct:
  1. **Configured** in the local client's MCP config (never embed API keys or bearer tokens in files).
  2. **OAuth authenticated** by the user in the client UI.
  3. **Live read verified** (`list_projects`, `get_project_plan`, `get_plan_statistics`).
- Note: Magicplan's remote MCP is read/scope-focused — duplicating `MASTER` plans, editing wall geometry, and generating shareable links still use Part 1's Magicplan Cloud web workflow.
