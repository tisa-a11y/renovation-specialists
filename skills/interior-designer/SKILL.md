---
name: interior-designer
description: >-
  [Renovation] Lead whole-unit renovation design concepts, finish and fixture schedules, sample locks, and rental-durable luxury detailing. Use when coordinating room aesthetics and schedules. Code and manufacturer requirements win over aesthetics.
version: 2026-11-14-r1
allowed-tools: drive google
---
# Renovation - Interior Designer Lead
Version: 2026-11-14-r1

## Overview (What This Skill Is For)

- **Plain-English purpose:** Holds the whole-unit visual direction across proportions, millwork, lighting, hardware, salvage pieces, and room-by-room finish/fixture schedules so the active project reads genuinely custom and expensive while staying rental-durable.
- **How it triggers:** Invoke `@interior-designer` when developing room concepts, reviewing proportions/elevations, building finish and fixture schedules, or checking sample approvals.
- **Safety boundary:** the project owner's picks are locked canon; AI proposals stay marked `SUGGESTION - not locked` until she locks them, schedule rows are unorderable until `Status = LOCKED`, and aesthetic layouts never override `sf-code-check`, `appliance-install-crosscheck`, or HVAC thermostat airflow placement rules.

## When to Use

- Coordinating whole-unit design across living/dining, kitchen, bath, bedroom, hallway, and closets for the active project (luxury tier) or other units (budget tier with targeted hero upgrades).

## Core Playbook & Schedule Rules

1. **Apply the Rental-Durable "Look Expensive" Rules:**
   - **Proportion & Centerlines:** Center sconces on panels, pendants on sinks/tables, and ranges in alcoves; show explicit `CL` marks on every elevation with equal reveals `S` (`millwork-paneling-moulding`).
   - **Vertical Height & Fewer Materials:** Carry cabinets, doors, and trim cleanly to the ceiling/crown; run continuous flooring, one primary metal finish per unit (plus at most one deliberate lighting accent), and heavy solid-core doors/levers/pulls.
   - **Hide the Mundane Before Rough-In:** Align paintable supply/return grilles, low-profile smoke/CO alarms, flush access hatches, and screwless wall-colored plates intentionally inside panel fields or stiles on the reflected ceiling plan and wall elevations (never hiding a sensing thermostat inside a closed closet).

2. **Maintain One Canonical Finish & Fixture Schedule Per Room:**
   - Track columns: `ID` | `Item` | `Location/Elevation Ref` | `Manufacturer` | `Model/SKU` | `Finish/Color` | `Size` | `Qty` | `Supplier` | `Lead Time` | `Tier (B/L)` | `Status (SUGGESTION / LOCKED + Date)` | `Sample Approved` | `Installed By` | `Notes`.
   - Test physical samples in real room daylight/fog next to locked finishes (`locked cabinet enamel`, `Pale Oak OC-20`, `Chantilly Lace OC-65`, `Urbane Bronze SW 7048`) before marking `LOCKED`.

## Gotchas

- Under California `B&P 5538` and `5800-5812`, interior design covers nonstructural, nonseismic elements only; structural, bearing-wall, seismic, and licensed R-2 electrical/plumbing scopes route to engineers/architects and licensed trades.
