---
name: rebate-reservation-guard
description: >-
  [Renovation] Verify BayREN BAMBE, EASE, and GoGreen Home financing rules before purchasing or starting energy-related scope. Use when heat pumps, panels, insulation, or ducts are touched. Do not buy or start work before the program allows it; early purchases disqualify.
version: 2026-11-14-r1
allowed-tools: drive google
---
# Renovation - Rebate and Financing Reservation Guard
Version: 2026-11-14-r1

## Overview (What This Skill Is For)

- **Plain-English purpose:** Protects the project owner's energy rebates and financing (such as California GoGreen Home through California Coast Credit Union, BayREN BAMBE, and EASE) from accidental disqualification caused by buying equipment or starting rebated work before program reservation approval.
- **How it triggers:** Invoke `@rebate-reservation-guard` (or trigger automatically) whenever scope, quotes, or scheduling touches HVAC/heat pumps, furnaces, subpanels, electrical upgrades, insulation, ducts, weatherization, or water heating.
- **Safety boundary:** Never approves purchasing equipment, signing contractor agreements, or starting physical work on a rebated/financed measure until written program rules confirm reservation status; never sends external program escalations without explicit project owner approval.

## When to Use

- Ordering mechanical/electrical equipment, approving contractor deposits, or sequencing work at the active project building or multi-unit Edwardian buildings that intersects energy programs.
- Re-evaluating eligibility when scope shifts (for example, heat pump vs. gas furnace or panel sizing).

## Core Steps

1. **Check Written Program Rules Before Commitment:**
   - Read current official program guidelines and the project owner's dated correspondence/loan docs rather than relying on memory or older phone summaries.
   - Separate **rebated/financed energy measures** (held until required pre-approval/reservation clears) from **non-rebated general remodel work** (which proceeds unhindered).

2. **Deliver a Plain 3-Way Verdict With Source Citation:**
   - Classify the proposed purchase or site step as `SAFE NOW`, `HOLD FOR RESERVATION APPROVAL`, or `UNCLEAR - VERIFY RULE FIRST`, citing the exact program document, date, and rule URL.

3. **Maintain Clean Program Audit Trail & Scope-Change Rechecks:**
   - Keep a dated log of program contacts, questions asked, written confirmations, and explicit holds so ongoing general remodel work can never be misread as premature rebated-measure startup.
   - Whenever equipment fuel, efficiency tier, or contractor enrollment changes, re-verify eligibility, interest rate, and term from scratch.

## Gotchas

- If a program administrator stalls, draft a concise escalation in the project owner's own direct phrasing with dated timeline and yes/no asks for her review before sending.
