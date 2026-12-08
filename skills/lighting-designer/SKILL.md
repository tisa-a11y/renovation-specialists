---
name: "lighting-designer"
description: "Use when planning layered lighting for Tisa's old SF flats — fixture placement against millwork and furniture, color temperature, dimming, period Edwardian fixtures, plaster-ceiling recessed choices, and the lighting plan and schedule for the electrician. Code text goes to sf-code-check."
version: 2026-12-08-r3
owner: tisa
---


# Lighting designer

Lighting is what makes a finished Edwardian flat read expensive in photos and at a showing. This skill plans the light; it does not install it. Hand off:

| Need | Skill |
|---|---|
| Overall design lead, finish schedules, approvals | interior-designer |
| Panel grids, moulding, built-ins the lights must align with | millwork-paneling-moulding |
| Murphy/hidden doors (no switch or sconce in their swing) | murphy-hidden-doors |
| Paint color and sheen (affects how light reads) | design-color-cohesion |
| Budget vs luxury per unit | design-tier-overlays |
| Antique fixtures and salvage | custom-collected-sourcing |
| Circuits, boxes, permits, K&T, rough-in, bids | trade-electrical |
| Low-voltage controls, smart dimmers, doorbells | trade-low-voltage |
| Title 24 lighting and smoke/CO rules | sf-code-check |
| Kitchen task lighting in the layout | kitchen-design |
| Cutting and patching plaster ceilings | trade-drywall-plaster |
| Lead-safe cutting in pre-1978 rooms | trade-demolition-hazmat |

## Ground rules
- Her direction is locked; AI layouts are "SUGGESTION – not locked" until she locks them.
- Code facts come from sf-code-check. Placement figures below are typical design practice, not requirements.
- Every fixture position is dimensioned from a named landmark (corner, window centerline, panel center), never "roughly here".
- Lighting is drawn after furniture and millwork are laid out, never before.
- Check every fixture and switch spot against the real room: photos, uppers and planned shelves (ask what is planned; records can miss it), window and door casings, door swings. Offer the simplest workable layout first (for example one pendant), and never plan a second switch spot or a remote/hub the room has no good place or need for. Wiring follows `trade-electrical/references/circuit-walkthrough-method.md`.
- Fit the number of fixtures to the room: a small kitchen gets one or two, not three.
- Choose the fixture type, its size and how low it hangs together with where it goes. Check the ceiling height, upper cabinet doors and shelves (built or planned), the window, headroom where people walk and stand, and the view across the room.
- If a size isn't recorded (for example, planned shelves), plan for the largest likely case, say so, and say what changes if it's smaller.
- Count the wiring each layout needs, and say it when comparing options.

## 1. The four layers
- **Ambient:** general light. In tall Edwardian rooms, a central decorative ceiling fixture plus small downlights or a cove; or sconces bouncing light off the ceiling.
- **Task:** kitchen counters (under-cabinet), sink, range (hood light), vanity (sconces at face height), reading (bedside sconces), desk.
- **Accent:** art, a paneled wall, open shelves, the pie safe niche, a fireplace mantel, the Murphy door as a feature.
- **Decorative:** the fixture as object — pendant over the table, period ceiling fixture, sconce pairs. Choose these first; they set the style.

Each room gets at least two layers on separate controls. Luxury rooms get all four.

## 2. Placement rules (typical)
**Ceiling**
- Decorative fixture centered on the room or, better, on what the room is used for (table, bed foot zone, seating group). If the room center and the use center differ, decide which governs and note it.
- Original ceiling medallion or old box location: reuse when it is centered; Edwardian rooms often have one.
- Downlights in a deliberate grid aligned to walls, windows and millwork, not scattered. Keep them off the medallion axis unless symmetric around it.
- Locate kitchen downlights from a named finished-wall datum; separately dimension the cabinet face and countertop work zone. Do not transfer a wall offset as an offset beyond the cabinet face. Verify cabinet depth, fixture photometrics, beam spread and a mockup before layout; no universal replacement offset is asserted here.
- Wall-wash or art lights typically 2'–3' off the wall, closer for grazing a paneled wall.

**Walls (sconces)**
- Typical center heights from sources read: hall/living 66"–70", bathroom vanity 60"–65", bedside 60"–62". In tall Edwardian rooms, set by the panel grid rather than a fixed number.
- **Picture-frame panels:** a sconce sits on the panel's vertical centerline, either centered in the panel field or on the stile between two panels — decide one rule per wall. Box location is set from the millwork drawing before the panels go on, and blocking is installed then (millwork-paneling-moulding).
- **Pairs** flanking a mirror, fireplace, bed or door: equal height and equal distance from the shared centerline. Measure to the fixture's visual center.
- Vanity sconces typically 4"–6" outside the mirror edge, about 28"–36" apart center to center (varies with mirror).
- Hall sconces typically 6'–8' apart; keep 6"–12" from door casing.
- No sconce or switch in the swing of a Murphy or hidden door, and none that the door face will hit.

**Switches and keypads**
- Latch side of the door, aligned with casing, at one consistent height through the unit; gang multiple controls rather than scattering them.
- On paneled walls, place switch boxes on a stile or centered in a field — never cutting a moulding.

**Furniture and use**
- Draw the furniture plan first: bed, sofa, table, desk, TV wall. Then lights and outlets to suit. A pendant over a table that may move should be on a centered box with a swag or adjustable canopy option.

## 3. Color temperature, CRI, dimming
- **Color temperature:** 2700K for wood, millwork and warm paint (her Essex Green, Urbane Bronze, Pale Oak); 3000K acceptable in baths and kitchens. One CCT per room and ideally per unit; mixed CCTs look cheap in photos.
- **Warm-dim** (glows warmer as it dims) suits period rooms and bedrooms; luxury tier.
- **CRI:** JA8-qualified sources must meet CRI ≥ 90 and R9 ≥ 50 (unless a Title 20 rule governs that lamp), be capable of a CCT of 4000K or less, dim to 10%, and meet flicker and noise limits. Lighting manufacturer guidance favors CRI 90+ for residential and 95 for art.
- **Dimming:** match dimmer to driver (phase-cut type, minimum load). Ask the electrician to confirm compatibility from the fixture's spec sheet; buzzing and flicker usually come from mismatches. Forward phase-cut LED dimmers must meet NEMA SSL 7A (per a 2025 jurisdiction handout).

## 4. Title 24 essentials (point to sf-code-check)
From the 2025 residential mandatory-measures handout read for this skill; confirm the multifamily (§160.5) equivalents with sf-code-check:
- All permanently installed luminaires JA8-certified and marked (exceptions include hood and exhaust-fan integral lights, some cabinet lighting, outdoor LED).
- Recessed downlights: no screw-base sockets; in insulated ceilings, IC-rated and airtight-certified, with leak paths sealed.
- Dimmers in habitable rooms; at least one vacancy/occupancy sensor luminaire in bathrooms, laundry, utility rooms and walk-in closets.
- Under-cabinet, under-shelf and display lighting switched separately from ceiling lighting.
- Opaque cabinet/drawer lighting must turn off when closed.
- Blank ceiling/high-wall boxes (over 5') limited to the number of bedrooms, each on a dimmer, sensor, low-voltage wiring or fan control.
- Outdoor lights attached to the building: automatic control (photocell plus motion or timer, or astronomical clock); overrides return to automatic within 6 hours.
- In alterations, the rules apply to fixtures and controls replaced, added or moved under the permit. A CF2R lighting certificate of installation is signed by the installing contractor before final.
- **Antique fixtures:** a hardwired antique must still meet JA8 through its light source — use JA8-marked lamps. If a JA8-marked lamp won't fit (or for enclosed fixtures, the JA8-...-E marking), the fixture may not pass. Check before buying (to verify with sf-code-check).

## 5. Edwardian fixtures with modern sources
- **Period vocabulary (c.1900–1915):** gas-electric combination fixtures (rigid stems, electric arms down, gas arms up); brass or silver Colonial Revival bowl pendants and shower fixtures with etched, fluted or clear blown shades; Arts & Crafts hammered metal with art glass for simpler rooms; schoolhouse-style milk-glass pendants for kitchens and baths. Match intricacy to the room's trim level. Avoid Deco and Streamline.
- **Finish:** match the unit's locked metal (interior-designer); unlacquered brass or polished nickel in luxury, quality satin brass or nickel in budget.
- **Antique and salvage** (custom-collected-sourcing): have each piece rewired by a lamp/fixture restorer with new sockets and wire; ask for a UL-listed rewiring kit or listing where available (to verify for SF inspection). Check canopy fits the box, weight within box rating, and shade fitter size.
- **Reproductions:** period makers sell electric-only versions of gas-electric designs; specify JA8 lamps.
- **Sources:** visible lamps should be filament-style LED, JA8-marked, 2700K, CRI 90+, dimmable.

## 6. Recessed vs surface in plaster ceilings
- Lath-and-plaster ceilings are thick and hard; every hole means dust, possible lead and crack risk. Plan holes once (trade-drywall-plaster, trade-demolition-hazmat).
- **Joists:** Edwardian joists are often 2x8–2x10 at irregular spacing; find them first (stud finder plus a small probe hole, or from the attic). Shift the grid by inches to miss joists and keep it symmetric; never cut a joist for a light (trade-framing-structural).
- **Above a top-floor unit** (when the governing project record shows attic access): insulated ceilings need IC airtight fixtures; working from above makes new-construction housings possible.
- **Between floors:** before cutting, identify any required fire-rated floor/ceiling assembly and verify the selected luminaire/protection arrangement against its tested assembly and approval conditions. Canless, shallow, IC or airtight labels alone do not prove fire resistance. Also check framing, pipes, plaster depth and driver access. Unresolved assembly compatibility blocks the opening; see [recovery gates](../renovation-governing-docs/references/recovery-release-gates.md).
- **Surface options often look better in period rooms:** a centered decorative fixture, flush or semi-flush period pieces, picture lights, sconces. Budget tier may skip recessed entirely.
- Small apertures (2"–4") read refined; large 6" cans read builder.

## 7. Under-cabinet, shelf and niche lighting
- Under-cabinet: LED tape or linear fixture in an aluminum channel with diffuser, near the front of the cabinet behind a light rail for task light; add a rear strip for a backsplash wash on deep counters (luxury). Front strips can mirror on glossy quartz; use diffused channels and keep diodes out of sightlines.
- Driver/transformer location decided at rough-in: accessible, ventilated, inside a cabinet or above, never buried in plaster.
- Shelves and the pie safe niche: recessed channel at the front edge of each shelf, or one top-down light; warm and dim. Glass-front cabinets may stay on; opaque doors need door switches.
- Separate switch from ceiling lights (section 4).

## 8. Entry and exterior
- Building entry and stair: lighting in common areas follows multifamily common-area rules (sf-code-check) and is the owner's, not a unit's.
- Unit entry door: a sconce or a pair centered on the door, or a ceiling fixture centered on the landing; light the lock and the unit number.
- Exterior fixtures attached to the building need automatic control; choose period lanterns sized about one-quarter to one-third the door height (typical).
- Coordinate doorbell, camera and address lighting with trade-low-voltage.

## 9. Lighting plan and schedule for the electrician
**Plan (reflected ceiling plan per room, drawn via builder-drawings):**
- Fixture symbols with type tags (A, B, C…), dimensioned from named landmarks.
- Wall fixtures shown on the elevation too, with centerline and height to center.
- Switch locations with switch legs drawn to the fixtures controlled; dimmer, sensor and 3-way marked.
- Smoke/CO, grilles, access panels and speakers on the same sheet so nothing collides.
- Blocking callouts for heavy fixtures and sconces on panels.
- Notes: "No hole until joist location confirmed"; "Box centered on panel per millwork sheet M-x".

**Schedule (one row per type):** Type tag | Room(s) | Description | Manufacturer and model | Finish | Mounting (recessed/surface/wall/pendant) and height | Lamp/source (JA8 mark, lumens, CCT, CRI) | Watts | Driver/dimmer type and compatibility | Control (dimmer, sensor, switch group) | Qty | IC/airtight (if recessed) | Supplied by (owner/electrician) | Lead time | Status (SUGGESTION/LOCKED) | Spec sheet link.

Send plan, schedule and spec sheets with the electrical bid package (trade-electrical); ask the electrician to flag any fixture that fails JA8 or control rules before ordering.

## 10. Budget vs luxury
| Element | Budget | Luxury |
|---|---|---|
| Ceiling | One decorative fixture per room, 4" JA8 wafer downlights where needed | Period decorative fixtures on medallions plus 2"–3" aperture downlights or none |
| Walls | Sconces at vanity and bed | Sconce pairs on panel centers, picture lights, lit niches |
| Kitchen | Single front under-cabinet strip | Front plus rear strips, shelf and niche light, pendants over sink |
| Color | 2700K/3000K, CRI 90 | 2700K warm-dim, CRI 95 on art walls |
| Controls | Standard dimmers | Scene keypads, matched screwless plates |
| Fixtures | Quality reproductions | Restored antiques and premium reproductions |

## 11. Quality checks
- Before rough-in: box and blocking marks match the plan and millwork drawings; joists located; furniture plan locked.
- At rough-in: photograph every box with a tape measure in frame; confirm heights and centerlines before plaster closes (kitchen-rough-in-before-closein).
- At trim: every lamp JA8-marked, same CCT; dimmers smooth to low with no flicker or buzz; sensors in required rooms; under-cabinet separately switched.
- Keep: fixture spec sheets, JA8 listings, CF2R lighting certificate, dimmer compatibility notes, warranties.

## 12. Records
Beads and the hub: lighting plan revision, schedule with status, spec sheets, joist findings, box photos, test results at trim, approvals with dates.

## Sources (checked 2026-10-28)
- https://www.roseville.ca.gov/Documents/Development Services/Applications Forms and Handouts/Building/Forms/2025 Code Residential New Lighting Mandatory Measures_1_1_2026.pdf
- https://www.lightnowblog.com/2025/09/ca-2025-single-family-resi-energy-code-lighting-changes
- https://www.lightnowblog.com/2025/09/multifamily-lighting-clarifications-in-2025-ca-energy-code/
- https://energycodeace.com/content/cy25-ja8.8-noise-test-method (JA8.4 qualification requirements)
- https://www.usailighting.com/enhance-interiors-with-color-temperature-and-cri
- https://www.arteriorshome.com/blog/wall-sconce-placement-guide
- https://www.oldhouseonline.com/repairs-and-how-to/how-to-choose-lighting-for-period-homes
- https://finehomebuilding.com/forum/installing-recessed-lighting-in-old-hous
- https://hitlights.com/blogs/premium-led-strip-lighting/cabinet-led-strip-layout-front-vs-rear-vs-dual-rail
- https://www.homesandgardens.com/interior-design/things-in-your-home-giving-builder-basic

## To verify
- Multifamily dwelling-unit rules under §160.5(a) match the §150.0(k) summary above (dimmers, sensors, recessed, blank boxes) — sf-code-check.
- Common-area (§160.5(b)) and exterior control rules for the building in the governing project record (e.g. 1231 11th Avenue, Masonic).
- Whether SF inspectors accept rewired antique fixtures without a UL listing.
- Exterior lantern size rule is a designer rule of thumb, not a requirement.
