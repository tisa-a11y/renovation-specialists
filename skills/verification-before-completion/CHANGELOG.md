# Changelog — verification-before-completion

## 2026-12-07-r8
- what: Step 3 adds rendered visual/geometry verification over string grep (`[RUL-20261206-04..-09]`, unmeasured items marked open per `[RUL-20261206-26]`) and subagent canonical-path `SKILL.md` `read_file` verification (`[RUL-20261204-03]`, since Antigravity ignores subagent `skills:` YAML); Step 4 enforces same-turn canonical doc updates over shadow scratchpads (`[RUL-20261204-21]`); Step 5 adds explicit `staged (awaiting Tisa publish review)` state (`[RUL-20261206-11]`). Script and tests unchanged.
- why: Tisa's 2026-12-07 ruling `[RUL-20261207-02]` harvesting Dec 5–7 Claude/Codex takeover findings where Claude caught what Codex missed (bead `jg-6ln`). Who: Antigravity `@ag-unit4-pm-macbook` (`3b859310`).

## 2026-12-04-r7
- what: step 2's universal installer rule (every installer must have a Python main guard, inline unit/parser/wire self-checks and a live-job status receipt) -> prove the real entry point executed with its expected effect; the Python guard and shell exit-status readback are examples; structured receipt where supported. The Nov 12 lesson line is kept.
- why: Core-System-Skills-Content-Audit F7 (one incident overgeneralised). Who: Claude Code `3fdd99f4` (C1 content batch plan jg-gcl.61 comment c8b71f12).

## 2026-12-04-r6
- what: step 4 no longer requires all 5 front-door layers updated and read back; it requires the change saved once in its owning artifact, the owning changelog entry, and a task record naming the affected active surfaces and their state (points to documentation-and-adrs section 0 and baseline §5). Script and tests unchanged.
- why: same contradictory 5-layer clause as documentation-and-adrs r6 (Tisa 2026-12-04 via root, anti-spread). Who: Claude Code `3fdd99f4` (systems; Tisa direction via root, jg-gcl.61/.84).

## 2026-12-03-r5
- what: the `used` state names the intended consumer - a named person or a named agent session - and requires actual-use proof (who, when, observed result), never inferred from publication or installation; publication and adoption stay separate (one line, guard 405 commit c4ff82f2). Matches the accepted cloud VCR guidance. Instruction text only; `scripts/verify_completion_receipt.py` (501d4d64) and tests unchanged. Known residual: the script's `--confirmed-by-user` help text still says "Named human user"; root ruled no executable change here, so it can ride a future script release.
- why: root-requested bounded instruction delta (agents can be the consumer).
- bead: unit4-f03 / jg-gcl.61.

## 2026-12-03-r4
- what: `scripts/verify_completion_receipt.py` e727fb6d... -> 501d4d64... (master-library PR #38, unit4-f03 producer gaps pg5, source review PASS f7632f5b; merged main 2df69c84). Adds an OPT-IN `--canonical-document` route for non-Git canonical documents (docs_or_config + receipt v2, result capped at 'written'): it consumes safe-writer receipts and three-state Git inspection, carries snapshot-bound validated identity + bytes, and validates writer identity and caller pins. The default Git route is unchanged.
- why: Guard-C producer gap (guard owner 405831b5); bytes to be installed by path worker 49c6eff0 (rows 4a/4c; not yet installed at this source revision), metadata by systems 3fdd99f4.
- docs (same r4, guard 405831b5): new sections "Non-Git canonical documents" (`--canonical-document`, safe-writer receipt,
  `written` cap, Git-inspection refusal, pin rules) and "Gate-map cache" (operator-only build -> pinned publish -> consume,
  publication states); the default route is labelled "Repository route". No script change.
- bead: unit4-f03 / jg-gcl.61.

## 2026-12-03-r3
- what: `scripts/verify_completion_receipt.py` 962cfba4... -> e727fb6d... (guard R23n source, frozen non-runtime distribution manifest ff86837f rows 4a/4c). Receipt v2 stays OPT-IN (`--receipt-schema v2`); default v1 output unchanged. v2 adds the full reviewed_sha, `--artifact-label`, evidence materialised to the local 0600 store, and the shared v2_evidence_sha256 encoder. Tests unchanged (1e7e117d).
- why: R23n Guard-C receipt v2 support (guard owner 405831b5); bytes distributed by path worker 49c6eff0, metadata by systems 3fdd99f4.
- fix (same r3): add the required `owner: tisa` frontmatter line; the installed r2/r3 text lacked it, so main failed `tools/check_skill_versions.py` after PR #35.
- bead: unit4-f03 (R23n) / jg-gcl.61.

## 2026-12-03-r2
- what: `scripts/verify_completion_receipt.py` (sha256 962cfba4…) and `tests/test_verify_completion_receipt.py` (1e7e117d…) at the frozen unit4-f03 R21 candidate bytes (master-library 8e2f228, manifest cb5db55613ca), installed by the guard owner (Guard-D1). No prose change.
- why: version line must reflect the installed script/tests (guard owner 405831b5 request); Mac mini installed; MacBook stays 2026-12-03-r1 until the held runtime release, then receives these same bytes.
- bead: unit4-f03 (R21) / jg-gcl.61 (C1 convergence); version bump by claude-code:3fdd99f4.
- correction (2026-12-03 ~16:55 PT, claude-code:405831b5): the line above saying the MacBook stays r1 until the held runtime release is superseded. The coordinator split this verifier correctness fix (installed MacBook a0fffd8e/25d00063 failed its own test_09) from the INV-06 runtime hold; the MacBook received these same r2 bytes as a standalone verifier release. The PreToolUse runtime guard on the MacBook is still held (INV-06, no waiver).

## 2026-12-03-r1
- Candidate-bound receipts and zero-skip outcomes (prior release; see git history).
