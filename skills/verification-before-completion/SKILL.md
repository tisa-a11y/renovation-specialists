---
name: verification-before-completion
description: >-
  [Coding] Verify candidate-bound receipts, entrypoint execution, rendered visual/geometry truth, subagent skill-path loads, zero-skip tests, and target readbacks before claiming completion. Use before reporting done, staged, installed, or verified.
version: 2026-12-07-r8
owner: tisa
allowed-tools: client drive
---
# Verification before completion (adapted from `obra/superpowers`)
Version: 2026-12-07-r8

## For Tisa (What This Skill Is For)

- **What it is for:** Use when about to claim any code, plan, drawing, fix, rule change, skill update, or task is done, staged, installed or verified, or before closing a Bead, committing, or reporting completion to Tisa.
- **How it loads:** loads when the request matches; nothing runs in the background.

## The Iron Law

**NO COMPLETION CLAIMS WITHOUT VERIFIED CANDIDATE-BOUND EVIDENCE AND CURRENT-STATE READBACK — AND ZERO UNRECORDED RULES, SKILL UPDATES, OR LEARNINGS LEFT ONLY IN CHAT SCROLLBACK.**

Verify exact-candidate integrity and current target state before claiming completion. You may re-read and cite a valid, candidate-bound prior receipt (matching SHA-256 / manifest and unchanged relevant environment) when its assumptions remain true; rerun affected tests whenever code, dependencies, or uncertain/stale conditions changed. Never accept bare old chat claims ("should pass", "looks good", or an unverified prior message), a silent exit `0`, string grep in place of a rendered drawing check, or a local Drive mirror write as proof of remote cloud readback.

## The six-step gate

1. **IDENTIFY.** Name the exact command or candidate-bound receipt that proves the claim: `python3 -B -m unittest`, `git status --short`, `ls -la`, `bd show <id>`, `check_doc_and_adr.py --check-adoption-layers`, rendered multi-page PDF/view inspection, or an authoritative remote cloud/Drive readback.
2. **RUN (or verify candidate-bound receipt), and prove the entry point executed.**
   - A Python file that only defines string constants (`WATCHER_CODE = '''...'''`) and has no top-level `if __name__ == "__main__": raise SystemExit(main())` exits `0` in 0.01 seconds and installs nothing. (Found Nov 12.)
   - Prove that the real entry point executed with the expected effect: for a Python module, a top-level `if __name__ == "__main__":` guard is one such proof point; for a shell installer, its exit status plus a readback of the effect. Print a structured receipt (`ok`, counts, what changed, live readback) where the tool supports it. Language-specific recipes are examples, not universal requirements.
3. **READ the full output, byte sizes, rendered visuals, and subagent skill receipts.**
   - Check the exit code (`0`), the executed test count, the uploaded or downloaded `fileSize` (greater than 0 and equal to local `wc -c`), the symlink target (`resolve()`), `st_nlink == 1` on synced `.md` files, and the physical host (`macbook-pro` or `mac-mini`).
   - **Physical & rendered reality over string checks (`[RUL-20261206-04..-09]`):** For plans, SVG/HTML drawings, PDFs, and UI views, inspect the **actual rendered multi-page PDF or desktop/mobile view** against the governing spec and measured geometry (`measure_boundary`). Never pass a drawing on wording, pin counts, or AI concept rasters; leave unmeasured field dimensions or stock explicitly marked open (`SAVE-POINT.md`, `[RUL-20261206-26]`).
   - **Subagent canonical-path skill proof (`[RUL-20261204-03]`):** When subagents produced plans or specialist work, verify their handback cites `Skills loaded (read_file): <canonical SKILL.md path> (<version>)` (Antigravity ignores subagent `skills:` YAML lists).
4. **VERIFY CROSS-SESSION CONTINUITY & SAME-TURN CANONICAL DOC SYNC (record once, in its owner).**
   - If this turn or session introduced/changed a rule, updated a skill, landed a release/plan stage, or uncovered a non-obvious bug/trap: verify **before replying** that (a) canonical documents touched by the work (`STATUS-NOW.md`, `<room>/SPEC.md`, `TISA-RULINGS.md`, `DOCUMENTATION-MAP.md`, or Hub living map) are updated in the **same turn** (`[RUL-20261204-21]` — never left only in `M/` or scratch folders), (b) the owning changelog has today's entry, and (c) the task Bead and on-disk checkpoint carry the current state (`record-work-and-handoff`).
5. **CLASSIFY the state honestly (Vocabulary + Gate 2 `doc_map_and_done_gate.py`).**
   - `unrecorded` (`chat-only` or `scratch-only`): exists only in chat scrollback or an unregistered scratch folder — **must be persisted in its canonical owner before closing**.
   - `written`: draft/code/doc written locally or on a feature branch. Delegated workers and reviewers may report evidence-backed results for their assigned scope (and independent cross-family reviewers retain explicit `PASS`, `FAIL`, or `UNVERIFIED` verdicts), while never inferring overall parent-task completion, promotion/deployment, or consumer use that they did not verify.
   - `reviewed` (`reviewed by a different model family`): independently verified by a non-author model family with an existing `04 Reviews/*.md` file ending in `VERDICT: PASS`.
   - `staged (awaiting Tisa publish review)` (`[RUL-20261206-11]`): plan/PDF complete (`SAVE-POINT.md`), reviewed, and rendered for Tisa's final publish decision. **Never collapse `staged` into `published` or `done`** unless Tisa explicitly authorized unattended publication for that named work.
   - `installed` / `published`: present at the live runtime path or remote cloud surface with authoritative readback (`fileSize`, SHA-256, and remote release/card ID verified — a local Drive mirror write alone is not remote cloud readback).
   - `live`: committed (`git rev-parse --short HEAD` recorded) and deployed/executed on the target surface with a real live receipt (never `--dry-run` or mock-only).
   - `used`: confirmed opened/used by the intended consumer — a named person (e.g. Tisa or John) or a named agent session — with actual-use proof (who used it, when, and the observed result); never inferred from publication or installation.
   - `sync pending`: a remaining difference between cloud, Drive, MacBook Pro or Mac mini. Keep the owning Bead or dependency visibly open and name the exact target and owner.
6. **REPORT.** Lead with **What Tisa Can Stop Worrying About**, backed by concrete receipts. State any open dependency or staged review item plainly.

## Receipt script in this folder

```bash
set -euo pipefail
python3 ~/Agent-Skills/skills/verification-before-completion/scripts/verify_completion_receipt.py \
  [test_path_or_-] [optional_bead_id] [--beads-dir <dir>] [--unittest] [--require-zero-skips] [--json-exit-zero] \
  [--artifact-class {cli_hook_or_service,visual_svg_ui_or_pdf,docs_or_config,subagent_draft}] \
  [--live-receipt <path>] [--review-file <path>] [--rendered-visual <path>] \
  [--governing-spec <path>] [--change-trigger <id>] [--author-family <str>] [--target-file <path>]
```

- Runs `pytest` (via JUnit XML + end-anchored summary) or stdlib `unittest` (via structured `TestResult` JSON + end-anchored stderr footer — immune to incidental `stdout`/`stderr` noise and safe for `.py` paths with spaces), `bd show` (auto-appending `.beads` when `--beads-dir <repo>` contains `.beads/`), `git status --short`, and `git rev-parse --short HEAD`, recording `tests_run`, `tests_executed` (`passed + xpassed`; `xfail` is excluded because `pytest.mark.xfail(run=False)` does not execute the test), `tests_skipped`, `tests_xfailed`, and `tests_xpassed`.
- Repository route (default): allows `verified` (exit code `0`) **only** when the working tree is clean (`uncommitted_files == []`), `tests_executed >= 1`, `--require-zero-skips` has `tests_skipped == 0` and `tests_xfailed == 0`, `bd show` exits `0`, and all artifact-class proofs pass; otherwise exits `2` (unless `--json-exit-zero` is passed) so `set -euo pipefail` halts immediately. Unreviewed drafts (`--artifact-class subagent_draft`) record `allowed_delivery_state="written"` without restricting earned reviewer `PASS`/`FAIL`/`UNVERIFIED` verdicts or scoped worker test receipts. Never ignore `"allowed_delivery_state": "not_verified"`.

## Non-Git canonical documents (shared project folders)

Use this only for a document written with the project's safe writer (`work-control/safe_unit4_write.py`) outside any Git
repository, for example Unit 4 `work-control/documentation-map.json`. Repository files keep the route above.

```bash
python3 ~/Agent-Skills/skills/verification-before-completion/scripts/verify_completion_receipt.py - <bead_id> \
  --beads-dir <beads repo> --artifact-class docs_or_config --receipt-schema v2 --canonical-document \
  --target-file <doc> --write-receipt <safe-writer JSON receipt> --artifact-label "<name your claim will use>" \
  [--expect-before-sha256 <doc>=<sha256>] [--expect-after-sha256 <doc>=<sha256>]
```

- Save the safe writer's JSON output as the receipt, one per target. Receipts are unsigned. The route checks that they
  are present, current and consistent: the target still holds the written bytes on the same inode, the backup holds the
  old bytes, and the receipt names the installed writer. It does not prove who wrote them.
- It refuses when Git says the target is inside a repository, or when Git cannot tell (missing or erroring). Never run
  it from another repository to borrow a clean tree.
- The strongest state it records is `written` (write plus readback). It never yields `reviewed`, `live` or `used`;
  those still need their own evidence.
- Every pin you pass must be well formed and name a `--target-file`. Malformed, unused or conflicting pins refuse.

## Gate-map cache (`~/.config/tisa-gates/compiled-maps.json`): reviewed maintenance route only

Never hand-edit this file. It is Layer-4 protected, and only the reviewed publisher writes it. The operator is whoever
runs that authorized route, which can be an authorized local CLI agent; no extra human or named-seat gate applies. Never
bypass an actual Antigravity or platform denial. After a canonical documentation map changes, the operator runs the
reviewed package
`~/.local/share/tisa-agent-gateway/operator-releases/compile-maps-<commit>-<sha12>/compile_maps.py` on each Mac:
1. `build`.
2. Check the printed `source_digest`.
3. `publish`, pinned to that digest, the current cache hash, the operator hash and `--target`.
4. Confirm `publication_state: applied_verified` and the receipt.
5. Confirm the guard now recognises the change.

How to read the outcome:
- A refusal (`not_applied`) changed nothing.
- `applied_unverified` or `applied_receipt_failed` means the new cache is in place. Act on the reported hashes; never
  retry blindly.
- Gate-mode and policy changes always refuse here: they are separate reviewed decisions.

Full steps are in master-library `tools/guard-runtime/COMPILE-MAPS-RUNBOOK.md`.

## Per-assistant notes

- **Gemini:** tonight's header listed `allowed-tools: client drive` (Gemini tool names).
