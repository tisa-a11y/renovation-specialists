---
name: renovation-bid-comparison
description: >-
  [Renovation] Compare contractor quotes row-by-row, normalize excluded scope with labeled allowances, and flag disputed deductions. Use when evaluating HVAC, electrical, or trade bids. Price excluded scope as a cost. Do not contact subs without explicit project owner approval.
version: 2026-11-14-r1
allowed-tools: drive google
---
# Renovation - Contractor Bid Comparison
Version: 2026-11-14-r1

## Overview (What This Skill Is For)

- **Plain-English purpose:** Normalizes and compares contractor quotes side by side so the project owner can choose a contractor without re-reading email threads and so no bid looks cheaper simply because it left out permits, patching, or ducting.
- **How it triggers:** Invoke `@renovation-bid-comparison` when collecting or comparing electrical, HVAC, plumbing, or GC quotes.
- **Safety boundary:** Keeps bid pricing inside the project owner's private/authorized records (never in shared crew packets), treats contractor-proposed scope cuts or equipment models as unapproved proposals, and never sends follow-up questions to contractors without explicit project owner approval.

## When to Use

- Comparing electrical (`C-10`), HVAC (`C-20`), plumbing (`C-36`), or general contractor (`B`) quotes for the active project building or multi-unit Edwardian buildings.

## Core Steps

1. **Track One Complete Row Per Contractor:**
   - Record contractor name, license class/status, exact scope-package revision sent (e.g., Electrical Rev A, HVAC Rev P2), honest delivery state (`drafted`, `sent`, `delivered`, `acknowledged`, `site-visited`, `quoted`), site-visit date, and raw quote total.

2. **Normalize Scope Apples-to-Apples:**
   - Check every bid against the full package checklist: equipment model, ducting/venting route, gas, electrical, mechanical/electrical permits, inspections, Title 24/ECC commissioning, haul-away, and drywall/plaster patching.
   - Mark each line `included`, `excluded`, `unpriced`, or `unclear`, and add an explicitly labeled `Allowance (Estimate)` for excluded/unpriced items to compute a normalized comparison total.

3. **Flag Disputed Deductions & Prepare Exact Follow-Ups:**
   - Flag contractor substitutions, scope deletions, or constraint violations (budget cap, no roof penetration, rebate rules via `rebate-reservation-guard`).
   - Lead the report with what is settled, show the normalized comparison table, list the exact clarification questions per bidder, and wait for the project owner's approval before sending.

## Gotchas

- Re-verify financing rates and rebate rules (`rebate-reservation-guard`) whenever a bidder proposes changing equipment fuel or efficiency tier.
