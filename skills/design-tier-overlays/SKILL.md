---
name: "design-tier-overlays"
description: "Use when any renovation scope, bid, schedule or selection needs a finish tier. Holds the tier-neutral core and the luxury, budget and high-low overlays, who sets the tier, and per-item upgrade/downgrade calls. Not for code (sf-code-check) or costing (construction-estimating)."
version: 2026-12-04-r1
owner: tisa
---


# Design tier overlays (core + luxury / budget / high-low)

Every trade skill (trade-carpentry, trade-tile, kitchen-design and the rest) is written tier-neutral. This skill is the switch that sits on top of them. Load it whenever a choice depends on how nice something should be.

## 1. Canon first (locked, Tisa's direction)

These come from Tisa. They are not suggestions and an agent must not soften or override them:
- Not every unit is luxury. A luxury component is callable when appropriate; otherwise work to a budget. Read the current project's approved tier from its governing record (section 2); a loaded skill never sets it. *Example:* Unit 4 at 1231 11th Avenue was selected luxury by Tisa; that is Unit 4's record, not a default for other projects.
- Work must feel custom, not builder-grade, in every tier. She is making custom Murphy doors.
- Source collected antiques and salvage when possible (see custom-collected-sourcing).
- She wants depth in picture-frame paneling, moulding, millwork, Edwardian fixtures, cohesive design and color.
- Colors come from the project's governing finish and paint record (see design-color-cohesion). Names that have come up in her projects (Essex Green, Urbane Bronze, Pale Oak, Chantilly Lace, earlier Iron Ore) are examples, not selections, unless that record selects them. *Example:* Unit 4's record locks the Essex Green cabinet direction, with the exact paint line and sheen still pending; its wall, ceiling and trim colors are not finalized.

Everything else in this skill (tier criteria, the decision table, cost and durability notes) is a suggestion until Tisa locks it. An agent drafts; Tisa decides.

## 2. Who sets the tier

- **Only Tisa sets the tier.** She can set it per unit, per room or per item (e.g. "this unit luxury, but the laundry closet budget"). An item-level call beats a room call, which beats a unit call.
- **Where the tier lives:** the project's governing record, found through its source map (renovation-governing-docs): unit/room/item, tier (luxury / budget / high-low), date, Tisa's words as she said them, and any locked exceptions. Agents read it there at startup; they never infer it from a past chat or a vendor quote. If the record lacks a call she already made, add it to that record with her words; already-authorized design work does not wait for a separate Bead copy. Beads tracks engineering and work outcomes where the project uses it, not the tier itself.
- If no tier is recorded, the agent prices both budget and luxury for the item, flags it "tier not set", and asks. It does not pick.
- Changing a tier after rough-in is a change order (see general-contractor). Record the old tier, new tier, reason and cost delta.

## 3. Criteria an agent may use to *suggest* a tier

Give Tisa a one-paragraph recommendation using these, with numbers and sources:
- **Rent target and comps.** What comparable units nearby rent for at each finish level. Use current listings with dates; label them as asking rents, not achieved rents. If the luxury premium does not cover the added cost within a payback period Tisa names, say so.
- **Unit type and tenancy.** Long tenancies under rent control recover finish upgrades slowly. Whether a given cost can be passed through is a Rent Board question: to verify, not assumed.
- **Durability and abuse.** High-turnover or hard-use spots (entries, floors, tub surrounds, laundry) favor durable choices in any tier. Luxury does not mean fragile.
- **Lead time.** Custom millwork, special-order fixtures and imported tile can add weeks. If the unit is vacant and losing rent, compare the rent lost per week against the upgrade.
- **Cash and financing.** Use only financing Tisa has confirmed in writing. **Do not assume 0% financing**: her earlier GoGreen 0% assumption no longer applies. Model any financed slice at the actual quoted rate and fees, or flag "rate unknown, to verify".
- **Building and permit impact.** If a tier choice changes permit scope (moving a wall, a new circuit, a new gas line, an exterior change), name that and send it to sf-code-check.

## 4. What never changes across tiers

Code, life safety, permits, licensing and lead/asbestos rules are identical for budget, luxury and high-low. That includes: permitted electrical, plumbing and gas by licensed trades; GFCI/AFCI and smoke/CO as required; safety glazing; egress; waterproofing behind tile; venting; seismic and structural items; the SF all-electric Major Renovation rule from 2026-07-01; EPA RRP and SF lead-safe work practices in both pre-1979 buildings. A budget tier never cuts these. Specifics go to sf-code-check and the trade skills.

Also the same in every tier: the custom-not-builder-grade test (section 6) and measured, documented work.

## 5. What each overlay changes, by domain

**Budget** = durable, honest, simple materials; custom feel from proportion, paint and a few found pieces. **Luxury** = better materials, more labor-intensive detail, tighter tolerances, more documentation. **High-low** = budget base everywhere, luxury only at focal points Tisa names (typically entry, kitchen wall seen from the living room, bath vanity wall, a mantel).

| Domain | Budget overlay | Luxury overlay |
|---|---|---|
| **Millwork** | Paint-grade poplar or finger-joint pine; MDF only in dry areas. Picture-frame panels from flat stock plus one stock profile. Restore and keep original trim where sound. | Built-up profiles (base with cap and shoe, casing with backband and plinth blocks), panel moulding matched to period, stain-grade species where wood shows. Custom-run knives to match original profiles. |
| **Finishes** | Good mid-line paint, standard sheens, two coats; cabinets sprayed or carefully rolled in a durable enamel. | Premium line paint; cabinets and trim sprayed with a catalyzed or urethane-alkyd enamel; color-drenched rooms in her palette; more prep passes. |
| **Fixtures** | Solid, serviceable new fixtures with parts available; one found piece per room where it fits. | Period-correct fixtures: new reproduction lead-free faucets, salvaged tubs or sinks (refinished), unlacquered or living finishes. |
| **Hardware** | Solid metal, simple period-appropriate shapes; one finish per unit. | Forged, cast or restored antique hardware; mortise locks restored where present; mixed finishes chosen on purpose. |
| **Lighting** | Simple fixtures, warm color temperature, dimmers in living areas. | Restored or reproduction period fixtures (rewired with listed parts by a qualified person); layered light; picture or cabinet lighting. |
| **MEP placement** | Standard heights; outlets and switches where code and use require. | Placement drawn to the millwork: boxes centered in panels or kept out of them, switch plates clear of casing, sconces centered on features, hidden outlets in cabinets. Same code in both. |
| **Sourcing** | Building Resources, Urban Ore, ReStores, her own auction channels; buy commodity items new. | Specialist dealers, curated salvage, Chairish/1stDibs for focal pieces; custom shop work. |
| **Tolerances** (typical trade targets, not code) | Tight trim joints that close up with caulk and paint; reveals consistent by eye. | Reveals held to about 1/16 in; scribed fits to wavy plaster; mitered returns; no caulk joints on stain-grade. |
| **Documentation** | Selections sheet, receipts, photos before and after. | All of that plus shop drawings, elevations with dimensions, finish samples signed off, maintenance notes for each special finish. |

**High-low** takes the budget row everywhere except the focal points Tisa names, which get the luxury row. The agent lists the focal points in Beads and never adds one on its own.

## 6. Custom, not builder-grade, in every tier

Budget does not mean builder-grade. Every tier must pass the tells checklist in custom-collected-sourcing. Cheap ways to pass it: deeper casings and a plinth block, a real base cap, paint in her palette instead of contractor white, one found piece per room, hardware with weight, outlets placed to the design.

## 7. Per-item upgrade/downgrade table (suggestions)

Costs are rough relative bands, typical for the Bay Area, and are not quotes. Get real numbers through construction-estimating and renovation-bid-comparison.

| Item | Downgrade (budget) | Upgrade (luxury) | Cost note | Durability note |
|---|---|---|---|---|
| Interior doors | Restore existing; or salvaged solid panel door | Custom panel or custom Murphy door; restored antique with matched hardware | Restoring is usually cheapest if the door is sound; custom costs most | Solid wood beats hollow-core in every tier; avoid hollow-core |
| Casing and base | Stock profiles, built up two pieces | Custom-run profile matching original | Custom knives add a setup fee, then cost is near stock per foot | MDF base swells in wet areas; use wood or PVC there |
| Picture-frame paneling | Flat stock frames, stock panel moulding | Raised or applied moulding with period profile, dado cap | Mostly labor; layout drawing first saves rework | Both durable once painted with enamel |
| Kitchen cabinets | Painted stock or semi-custom boxes, upgraded doors and hardware | Custom inset or face-frame doors, spray finish in the recorded cabinet color (e.g. Essex Green in Unit 4) | Inset costs more and needs tighter install | Inset doors show seasonal swelling; plan reveals |
| Countertops | Quartz remnant or butcher block | Natural stone or honed marble at a focal run | Remnants cut cost a lot for small runs | Marble etches; tell tenants or choose quartz for rentals |
| Tile | Plain ceramic or porcelain, laid with care | Handmade, natural stone or period mosaic | Labor goes up with small or irregular tile | Natural stone needs sealing; porcelain is lowest-maintenance |
| Faucets | Solid brass core, mid-line, NSF lead-free | Period reproduction, NSF lead-free | Vintage faucets on drinking water are out (see custom-collected-sourcing) | Cartridge parts availability matters for rentals |
| Tub | Refinish existing or new steel | Salvaged cast-iron clawfoot, reglazed | Salvage plus reglaze plus freight can exceed new | Cast iron is heavy; check framing with trade-framing-structural |
| Lighting | Simple new fixtures, warm LED | Restored period fixtures, rewired with listed parts | Rewiring and any certification add cost | Listed new parts reduce failure risk |
| Hardware | Solid metal, one finish | Restored antique or forged | Antique sets vary widely | Old mortise locks need a locksmith for keying |
| Flooring | Refinish existing fir/oak; LVP only where Tisa approves | Refinish with stain; patch with reclaimed matching species | Reclaimed patch stock must be acclimated | Refinished hardwood outlasts most new budget floors |
| Paint | Mid-line, two coats | Premium line, more prep, sprayed trim | Prep is most of the difference | Enamel on trim in both tiers |

## 8. Records (Beads and project hub)

For each unit/room/item: tier and who set it (Tisa, date, her words), focal points for high-low, selections with model, finish and source, price and lead time, financing assumption with the actual rate (never 0% unless confirmed in writing), and any upgrade/downgrade decision with its cost delta and reason. Put selection sheets, samples photos and shop drawings in the Drive project hub and link them from the bead.

## To verify
- Whether finish upgrades can be passed through to rent-controlled tenants (SF Rent Board rules).
- Current financing terms for any financed slice; GoGreen 0% no longer assumed.
- Rent comps for each unit at the time of decision.
- Exact code items per tier choice (send to sf-code-check).

## Sources (checked 2026-10-28)
- https://www.epa.gov/lead/renovation-repair-and-painting-program-do-it-yourselfers (RRP applies to rental owners)
- https://www.sf.gov/information/managing-lead-poisoning-risks-san-francisco-residential-property (SF pre-1979 lead duties apply to jobs of every size)
- https://california.public.law/codes/health_and_safety_code_section_116875 (lead-free plumbing; fixtures for drinking water)
- https://gocodebook.com/us/california/california-existing-building-code/repairs/building-elements-and-materials/glazing-replacement-in-hazardous-locations (2025 CEBC 402.1 safety glazing on replacement)
- Tisa's stated design direction (memory: renovation-design; trade-skills TEMPLATE.md)
