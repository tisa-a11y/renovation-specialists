# Master C-10 Field Electrical Playbook — Wago 221 Splices, Slim GFCIs, Deep Metal J-Boxes & 2025 CEC / SFEC

## 1. UL 486C Wago `221-4xx` Transparent Lever-Splice Craft (`24–12 AWG`, `20A / 600V`)
1. **Exact `11 mm` (`7/16"`) Strip Gauge:** Check every stripped solid or stranded copper wire against the `11 mm` (`7/16"`) strip gauge molded on the clear Wago side body. Never pre-twist solid conductors and never solder-tin stranded fixture leads.
2. **Full `90°` Lever Open -> Single Wire to Stop -> Flat `0°` Close:** Insert **strictly 1 conductor per port** until bare copper touches the clear top backstop and insulation sits inside the entry collar (`0` bare copper outside collar, `0` insulation pinched under busbar). Snap unused levers closed (`0°`) and tug-test every conductor individually.
3. **`>5`-Conductor Jumper Chaining & Gauge Rules (`CEC 240.4(D)`):**
   - Whenever `6–8` conductors of the same group meet in one box, bridge **Port 5 of `221-415` #1 to Port 1 of `221-415` #2** with a `6"` solid copper jumper (`#12 AWG` if any `20A` circuit enters; `#14 AWG` if `100%` `15A`) yielding `8` UL-listed ports.
   - **NEVER** mix `#14 AWG` current-carrying Hots or Neutrals onto a `20A` circuit! Mixing `#12`, `#14`, and `#16–#18` equipment grounds in separate ports of one `Wago 221` ground block is `100%` UL-listed.

## 2. Wall-Reset Hybrid AFCI + Slim Self-Test TR GFCI Architecture (`Zero Double-GFCI`)
- Pairing AFCI-only panel breakers with accessible room-level **Slim Self-Test Tamper-Resistant (`TR`) GFCIs** prevents nuisance dual-sensor trips and lets occupants reset tripped kitchen/bath circuits locally.
- **LINE vs. LOAD Discipline:** Land incoming supply on uncovered **`LINE` (`LÍNEA`)** screw-driven compression plates (`Brass = Black Hot`, `Silver = White Neutral`, `1/2"` straight strip, `14–16 in-lb` — **zero spring push-in backstabs**). Keep factory yellow tape over **`LOAD` (`CARGA`)** unless intentionally protecting downstream outlets or an over-tub exhaust fan; keep room lighting switches **off** GFCI `LOAD`.
- **Multi-Circuit Shared Boxes:** Never tie White neutrals from two different branch circuits together.

## 3. Deep `4-11/16" × 2-1/8"` Metal Junction Boxes (`42.0 cu in`, `2025 CEC 314.16`, `314.29`, `250.148`)
- Standard `4"×4"×1-1/2"` (`21 cu in`) boxes fail `CEC 314.16(B)` when `4–6` NM-B cables splice inside. Standardize multi-cable overhead hubs on **`4-11/16" × 2-1/8"` deep square steel boxes (`42.0 cu in`)** with external `3/8"` UL NM clamps (`>= 1/4"` intact sheath inside), listed green `#10-32` ground screw + solid copper pigtail, permanent Sharpie circuit map on both faces of the blank steel cover, and permanent accessibility above insulation (`CEC 314.29`).
- **2023 NEC / 2025 CEC `314.16(B)(5)` EGC Update:** Count `1.0×` largest EGC volume for `1–4` equipment grounds, plus **`0.25×` largest EGC volume for each additional EGC beyond `4`**.
- **Flat-Roof Cavities (`CEC 300.4(E)`):** Keep boxes and cables **`>= 1-1/2"` below the underside of flat roof decking** (`zero screws into roof sheathing`).

## 4. 2025 San Francisco Electrical Code (`SFEC`) & Rough-In Gates
- **`SFEC 110.26(A)` Working Space:** San Francisco **deletes** CEC Exception 2 height reductions — every new/relocated subpanel requires **`30" W × 36" D × 78" (`6.5 ft`) H`** clear headroom, `>= 90°` door swing, top breaker handle `<= 79"` AFF (`CEC 240.24(A)`), and a protected backside stud-bay red zone.
- **`SFEC 362.10` ENT & `CEC 300.4` Nail Plates:** Staple NM-B `<= 8"` (unclamped `1g`) / `<= 12"` (clamped) and `<= 4.5 ft` along framing; install `1/16"` steel nail plates wherever bores/cables sit `< 1-1/4"` from framing faces; firestop all top/bottom-plate penetrations (`CBC 718.2`); install permanent breaker handle lock-offs (`CEC 422.31(B)`) on hardwired hoods/appliances; include White neutral leads on `Title 24 §160.5(a)` vacancy dimmers.

## 5. Accessible Attic `1×2` Wooden Cable Guard Strips (`2025 CEC 334.23 -> CEC 320.23(A)`)
- **Mandatory Electrical Plan & Shopping Item:** Every electrical rough-in plan with accessible attic NM-B wiring MUST include **ordinary `1×2 × 8 ft` wood furring lumber (`3/4" × 1-1/2"` actual) + `#8 × 1-1/2"`–`2"` wood screws** on its BOM/shopping list.
- **Where Installed:** Fasten raised wooden guard strips along **both sides** of exposed NM-B cables running across ceiling joist tops (or rafters/studs `< 7 ft`) within **`6 ft` (`72"`)** of any attic hatch/scuttle opening and along accessible catwalk / `4-11/16"` J-box service approaches. Screw **exclusively into ceiling joists/framing (`ZERO` screws into flat roof decking per `CEC 300.4(E)`)**.
- **Height Rule (`Installed Guard Height >= Cable Height`):** Installed guards **must stand at least as high as the cables** — lay `1×2` flat (`3/4"` high) beside single flat NM-B runs (`~0.24"–0.35"`); set `1×2` **on edge (`1-1/2"` high)** or stack two flat strips wherever cables cross or bundle `> 3/4"`.
- **Physics Basis:** Guard strips act strictly as **physical barriers** against feet, knees, tools, and stored items; **the cable's own NM-B jacket provides electrical insulation**, which is why ordinary `1×2` wood furring lumber is the exact material required.
