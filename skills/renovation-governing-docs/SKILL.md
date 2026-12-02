---
name: renovation-governing-docs
description: >-
  [Renovation] Enforce room SPEC precedence, finish build-up datum math, retired-dimension bans, and EN/ES crew PDF parity across remodel records. Use before citing dimensions or revising plans. Cite the current governing figure and keep each PDF in one language.
version: 2026-11-14-r1
allowed-tools: drive docs_agent
---
# Renovation - Governing Documents and Datum Hygiene
Version: 2026-11-14-r1

## Overview (What This Skill Is For)

- **Plain-English purpose:** Prevents stale numbers, mixed-datum math errors, and retired layouts from creeping back into the active project or multi-unit property plans, drawings, crew sheets, or Todoist cards.
- **How it triggers:** Load automatically (or invoke `@renovation-governing-docs`) before quoting any renovation dimension, issuing a drawing/schedule, or updating a room `SPEC.md`.
- **Safety boundary:** the project owner's latest explicit decision and the governing room `SPEC.md` win over older Todoist text, chat summaries, or unverified scans; never invent or convert across an unknown finish thickness `t`, and never overwrite canonical Drive File IDs via duplicate file creation.

## When to Use

- Resolving which measurement or revision governs when two project files disagree.
- Converting heights between subfloor (rough-in crew marks) and finished floor (`AFF`).
- Retiring superseded drawings or propagating a locked design update across English and Spanish crew packets.

## Core Precedence & Datum Rules

1. **Strict Authority Precedence:**
   - **Level 1:** The project owner's latest explicit direction (`LOCKED`) and verified field tape measurements with clear photos and named endpoints.
   - **Level 2:** Current governing room `SPEC.md` inside [the active project building](https://drive.google.com/drive/folders/DRIVE_FILE_ID) and selected manufacturer manuals (`appliance-install-crosscheck`) / code sections (`sf-code-check`).
   - **Level 3:** [Magicplan MASTER](https://cloud.magicplan.app/plan/00000000-0000-0000-0000-000000000003) (`00000000-0000-0000-0000-000000000003`) working geometry (verify critical runs against field tape).
   - **Level 4 (Views Only - Never Override Level 1-2):** `STATUS-NOW.md`, `ROADMAP.md`, Todoist task descriptions, and historical session summaries.

2. **Exact Finish Build-Up Arithmetic (`t > 0`):**
   - For positive measured finish floor build-up thickness `t` above subfloor:
     `H_AFF = H_subfloor - t` and `H_subfloor = H_AFF + t`.
   - Always label the datum (`above subfloor` vs. `AFF`), units, and `t` used. If `t` or the field datum is unverified, leave conversion marked `TO VERIFY IN FIELD`.

3. **Zero Retired Figures & Separate EN/ES Revision Parity:**
   - Check retired-dimension notes before publishing any table or sheet so superseded numbers (e.g., retired subpanel amperages or retired chair-rail heights) never reappear.
   - Bump revision letters in lockstep across the editable source, English crew PDF, and separate Spanish crew PDF (English governs), moving retired issued PDFs to `_superseded/`.

## Gotchas

- Classify every dimension by provenance: `field-verified`, `manual-specified`, `owner-locked`, `plan-derived`, or `to measure`.
