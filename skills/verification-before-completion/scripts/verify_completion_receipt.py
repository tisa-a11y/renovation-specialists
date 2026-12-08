#!/usr/bin/env python3
"""Run fresh pytest (or stdlib unittest fallback) + bd show + git status + artifact-class proof checks.

Emits an UNSIGNED JSON receipt enforcing the Four-State completion model (`written`, `reviewed`, `live`, `used`):
  - Default (2-arg legacy compatible): "verified" requires valid git repo with clean tree, passing tests (>=1 test ran),
    AND bd show exit 0.
  - `--artifact-class cli_hook_or_service`: also requires non-empty real `--live-receipt` (positive proof, rejects
    dry-run/mock/placeholder/failed JSON objects or arrays), `--author-family`, AND existing non-author `04 Reviews/`
    `--review-file` with `VERDICT: PASS` and recognized distinct reviewer model family.
  - `--artifact-class visual_svg_ui_or_pdf`: also requires >=1 valid rendered image/PDF (`--rendered-visual`, strict
    extension allowlist + PNG IHDR/IEND / PDF EOF structure), existing `--governing-spec` affirmatively verified in
    `--review-file`, `--author-family`, AND existing non-author `04 Reviews/` `VERDICT: PASS`.
  - `--artifact-class docs_or_config`: requires >=1 `--target-file` + inode preservation proof (`--before-inode` or
    `--write-receipt`), auto-matches `change_triggers` from `compiled-maps.json` even if `--change-trigger` is omitted,
    and verifies co-updates (including `AGENTS.md == CLAUDE.md` byte parity AND verified `[RUL-YYYYMMDD-NN]` citations in
    `continuity/TISA-RULINGS.md` for `unit4_standing_rule`).
  - `--artifact-class subagent_draft`: ALWAYS capped at `allowed_delivery_state = "written"`.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple
import unicodedata
import xml.etree.ElementTree as ET
import zlib

ARTIFACT_CLASSES = (
    "cli_hook_or_service",
    "visual_svg_ui_or_pdf",
    "docs_or_config",
    "subagent_draft",
)
ALLOWED_VISUAL_EXTS = frozenset({".png", ".pdf", ".jpg", ".jpeg", ".webp", ".svg"})

_VERDICT_RE = re.compile(r"\bVERDICT\s*:\s*(PASS|FAIL)\b", re.IGNORECASE)
_BAD_RECEIPT_RE = re.compile(
    r'(?:--dry-run|\bdry[-_ ]?run\b|"dry_run"\s*:\s*true|\bmock(?:ed)?[-_ ]?only\b|"mock"\s*:\s*true|\bsimulated[-_ ]?only\b|\bplaceholder\b)',
    re.IGNORECASE,
)
_TEXT_FAIL_RE = re.compile(
    r"\b(?:fail|failed|failure|error|denied|timeout|traceback|exception|exit_code\s*[:=]\s*[1-9])\b",
    re.IGNORECASE,
)
_TEXT_POS_LIVE_RE = re.compile(
    r"(?:\bexit_code\s*[:=]\s*0\b|\bexit\s+0\b|\bstatus\s*[:=]\s*(?:live|ok|pass|passed|running|active|healthy)\b|\bok\s*[:=]\s*true\b|\bpid\s*[:=]\s*\d+\b|\bran\s+[1-9]\d*\s+test|\bhttp/?\d(?:\.\d)?\s+200\b|\bverdict\s*[:=]\s*pass\b)",
    re.IGNORECASE,
)
_SPEC_NEG_RE = re.compile(
    r"\b(?:did\s+not\s+(?:inspect|check|verify|review|read|compare)|not\s+(?:inspected|checked|verified|reviewed|examined|compared)|unexamined|skipped|without\s+(?:checking|inspecting|verifying)|no\s+spec\s+check)\b",
    re.IGNORECASE,
)
_SPEC_POS_RE = re.compile(
    r"\b(?:checked|verified|compared|matches|matched|against|aligned|inspected|audited|reviewed)\b",
    re.IGNORECASE,
)
_UNITTEST_FOOTER_RE = re.compile(
    r"(?:^|\r?\n)(?:-{70}\r?\n)?Ran\s+(\d+)\s+tests?\s+in\s+\d+(?:\.\d+)?s[ \t]*\r?\n\r?\n(OK|FAILED)(?:[ \t]*\(([^)\r\n]+)\))?[ \t]*\Z"
)
_PYTEST_SUMMARY_LINE_RE = re.compile(
    r"^(?:=+[ \t]*)?((?:\d+\s+(?:passed|failed|skipped|xfailed|xpassed|errors?|warnings?|deselected|rerun)(?:,\s*)?)+)\s+in\s+\d+(?:\.\d+)?s(?:\s*\([^)]*\))?(?:[ \t]*=+)?$"
)
_PYTEST_CLAUSE_RE = re.compile(r"\b(\d+)\s+(passed|failed|skipped|xfailed|xpassed|errors?)\b")
_TISA_LOCK_RE = re.compile(r"\btisa(?:'s)?[\s_-]+lock\b", re.IGNORECASE)
_RULING_ID_RE = re.compile(r"\[(RUL-\d{8}-\d{2,})\]")
_RULING_PLAIN_RE = re.compile(r"\b(RUL-\d{8}-\d{2,})\b")
_MARKDOWN_INLINE_RE = re.compile(r"(\*\*|__|\*|_|`|~~)")
_TISA_LOCK_NEWLINE_RE = re.compile(r"\b(tisa(?:'s)?)[ \t]*\r?\n[ \t]*(lock)\b", re.IGNORECASE)


def sh(cmd: Sequence[str], env: Optional[Dict[str, str]] = None) -> Tuple[Optional[int], str, str]:
    try:
        p = subprocess.run(list(cmd), capture_output=True, text=True, env=env)
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return None, "", f"{cmd[0]}: not installed or not on PATH"


def _has_pytest() -> bool:
    return importlib.util.find_spec("pytest") is not None


def _canonical_model_family(text: str) -> Optional[str]:
    """Symmetric canonical model-family resolver across author/reviewer strings (B-9)."""
    low = str(text or "").strip().lower()
    if not low:
        return None
    if any(k in low for k in ("gemini", "antigravity", "google")):
        return "gemini"
    if any(k in low for k in ("claude", "anthropic", "opus", "sonnet", "haiku")):
        return "claude"
    if any(k in low for k in ("openai", "codex", "gpt-", "gpt4", "gpt5", "gpt6", "chatgpt")):
        return "openai"
    if any(k in low for k in ("ollama", "gemma", "llama", "qwen", "mistral")):
        return "local"
    return None


def _normalize_ruling_text(text: str) -> str:
    nfkc = unicodedata.normalize("NFKC", str(text or ""))
    no_cf = "".join(ch for ch in nfkc if unicodedata.category(ch) != "Cf")
    cleaned = _MARKDOWN_INLINE_RE.sub("", no_cf)
    return _TISA_LOCK_NEWLINE_RE.sub(r"\1 \2", cleaned)


def _resolve_beads_dir(raw_beads_dir: Optional[str]) -> Optional[str]:
    if not raw_beads_dir:
        return None
    p = Path(raw_beads_dir).expanduser()
    if p.name != ".beads" and (p / ".beads").is_dir():
        return str(p / ".beads")
    return str(p)


_UNITTEST_HARNESS = (
    "def _vcr_run():\n"
    "    import importlib.util, json, pathlib, sys, unittest\n"
    "    mode, target, _stats_out = sys.argv[1], sys.argv[2], sys.argv[3]\n"
    "    sys.argv[1:] = [target]\n"
    "    loader = unittest.defaultTestLoader\n"
    "    if mode == 'file_id':\n"
    "        p = pathlib.Path(target)\n"
    "        suite = loader.discover(start_dir=str(p.parent), pattern=p.name)\n"
    "    elif mode == 'file_space':\n"
    "        spec = importlib.util.spec_from_file_location('_vcr_space_test', target)\n"
    "        mod = importlib.util.module_from_spec(spec)\n"
    "        spec.loader.exec_module(mod)\n"
    "        suite = loader.loadTestsFromModule(mod)\n"
    "    elif mode == 'dir':\n"
    "        suite = loader.discover(start_dir=target, pattern='test_*.py')\n"
    "    else:\n"
    "        suite = loader.loadTestsFromName(target)\n"
    "    res = unittest.TextTestRunner(verbosity=2).run(suite)\n"
    "    if _stats_out:\n"
    "        pathlib.Path(_stats_out).write_text(json.dumps({\n"
    "            'tests_run': res.testsRun,\n"
    "            'tests_skipped': len(res.skipped),\n"
    "            'tests_xfailed': len(res.expectedFailures),\n"
    "            'tests_xpassed': len(res.unexpectedSuccesses),\n"
    "            'tests_failed': len(res.failures),\n"
    "            'tests_errors': len(res.errors),\n"
    "        }), encoding='utf-8')\n"
    "    sys.exit(0 if res.wasSuccessful() else 1)\n"
    "_vcr_run()\n"
)


_ZERO_TEST_OUTCOMES: Dict[str, int] = {
    "tests_run": 0,
    "tests_executed": 0,
    "tests_skipped": 0,
    "tests_xfailed": 0,
    "tests_xpassed": 0,
    "tests_failed": 0,
    "tests_errors": 0,
}
_NONNEG_INT_STR_RE = re.compile(r"^[0-9]+$")
_UNITTEST_STATS_KEYS = frozenset(
    {"tests_run", "tests_skipped", "tests_xfailed", "tests_xpassed", "tests_failed", "tests_errors"}
)


def _normalize_test_outcomes(
    runner: str,
    *,
    tests_run: int,
    tests_executed: int,
    tests_skipped: int,
    tests_xfailed: int,
    tests_xpassed: int,
    tests_failed: int,
    tests_errors: int,
) -> Optional[Dict[str, int]]:
    """Validate structural/counter consistency and return canonical 7-field test outcome dict (or None)."""
    vals = (tests_run, tests_executed, tests_skipped, tests_xfailed, tests_xpassed, tests_failed, tests_errors)
    if not all(type(v) is int and v >= 0 for v in vals):
        return None
    if runner == "unittest":
        if tests_skipped + tests_xfailed + tests_xpassed + tests_failed > tests_run:
            return None
        if tests_errors > max(1, tests_run * 2):
            return None
        if tests_executed > tests_run - tests_skipped - tests_xfailed - tests_xpassed - tests_failed:
            return None
    else:
        if tests_skipped + tests_xfailed + tests_executed > tests_run:
            return None
        if tests_xpassed > tests_executed:
            return None
    return {
        "tests_run": tests_run,
        "tests_executed": tests_executed,
        "tests_skipped": tests_skipped,
        "tests_xfailed": tests_xfailed,
        "tests_xpassed": tests_xpassed,
        "tests_failed": tests_failed,
        "tests_errors": tests_errors,
    }


def _parse_unittest_stats_file(stats_path: Path) -> Optional[Dict[str, int]]:
    if not stats_path.is_file() or stats_path.stat().st_size == 0:
        return None
    try:
        raw_st = json.loads(stats_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(raw_st, dict) or set(raw_st.keys()) != _UNITTEST_STATS_KEYS:
        return None
    if not all(type(raw_st[k]) is int and raw_st[k] >= 0 for k in _UNITTEST_STATS_KEYS):
        return None
    s_ran = raw_st["tests_run"]
    s_skip = raw_st["tests_skipped"]
    s_xf = raw_st["tests_xfailed"]
    s_xp = raw_st["tests_xpassed"]
    s_fail = raw_st["tests_failed"]
    s_err = raw_st["tests_errors"]
    executed = max(0, s_ran - s_skip - s_xf - s_xp - s_fail - s_err)
    return _normalize_test_outcomes(
        "unittest",
        tests_run=s_ran,
        tests_executed=executed,
        tests_skipped=s_skip,
        tests_xfailed=s_xf,
        tests_xpassed=s_xp,
        tests_failed=s_fail,
        tests_errors=s_err,
    )


def _build_test_cmd(
    test: str,
    *,
    use_pytest: bool,
    stats_file: Optional[str] = None,
    junit_xml: Optional[str] = None,
) -> List[str]:
    if use_pytest:
        cmd = [sys.executable, "-B", "-m", "pytest", test, "-q"]
        if junit_xml:
            cmd.extend(["-o", "junit_family=xunit2", f"--junitxml={junit_xml}"])
        return cmd
    p = Path(test)
    if p.is_file() and p.suffix == ".py":
        resolved = p.resolve()
        if stats_file:
            mode = "file_id" if resolved.stem.isidentifier() else "file_space"
            return [sys.executable, "-B", "-c", _UNITTEST_HARNESS, mode, str(resolved), stats_file]
        if resolved.stem.isidentifier():
            return [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(resolved.parent), "-p", resolved.name]
        return [sys.executable, "-B", "-c", _UNITTEST_HARNESS, "file_space", str(resolved), ""]
    if p.is_dir():
        resolved_dir = str(p.resolve())
        if stats_file:
            return [sys.executable, "-B", "-c", _UNITTEST_HARNESS, "dir", resolved_dir, stats_file]
        return [sys.executable, "-B", "-m", "unittest", "discover", "-s", resolved_dir, "-p", "test_*.py"]
    if stats_file:
        return [sys.executable, "-B", "-c", _UNITTEST_HARNESS, "name", test, stats_file]
    return [sys.executable, "-B", "-m", "unittest", test]


def _parse_pytest_junit_xml(xml_path: Path, stdout_text: str) -> Optional[Dict[str, int]]:
    if not xml_path.is_file() or xml_path.stat().st_size == 0:
        return None
    try:
        root = ET.fromstring(xml_path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None
    if root.tag == "testsuite":
        suites = [root]
    elif root.tag == "testsuites":
        children = list(root)
        if not children or any(ch.tag != "testsuite" for ch in children):
            return None
        suites = children
    else:
        return None

    allowed_suite_tags = frozenset({"properties", "testcase", "system-out", "system-err"})
    allowed_case_tags = frozenset({"failure", "error", "skipped", "properties", "system-out", "system-err"})

    total = 0
    failed = 0
    errors = 0
    skipped = 0
    xfailed = 0
    passed_cases = 0

    for s in suites:
        raw_tests = s.attrib.get("tests")
        raw_failures = s.attrib.get("failures", "0")
        raw_errors = s.attrib.get("errors", "0")
        raw_skipped = s.attrib.get("skipped")
        if raw_tests is None or not _NONNEG_INT_STR_RE.fullmatch(raw_tests):
            return None
        if not _NONNEG_INT_STR_RE.fullmatch(raw_failures) or not _NONNEG_INT_STR_RE.fullmatch(raw_errors):
            return None
        if raw_skipped is not None and not _NONNEG_INT_STR_RE.fullmatch(raw_skipped):
            return None

        s_tests = int(raw_tests)
        s_failures = int(raw_failures)
        s_errors = int(raw_errors)
        s_skipped = int(raw_skipped) if raw_skipped is not None else None

        s_children = list(s)
        if any(ch.tag not in allowed_suite_tags for ch in s_children):
            return None
        cases = [ch for ch in s_children if ch.tag == "testcase"]
        if len(cases) != s_tests:
            return None

        suite_fail_nodes = 0
        suite_err_nodes = 0
        suite_skip_nodes = 0
        for c in cases:
            c_children = list(c)
            if any(ch.tag not in allowed_case_tags for ch in c_children):
                return None
            c_fails = [ch for ch in c_children if ch.tag == "failure"]
            c_errs = [ch for ch in c_children if ch.tag == "error"]
            c_skips = [ch for ch in c_children if ch.tag == "skipped"]
            if len(c_fails) > 1 or len(c_errs) > 1 or len(c_skips) > 1:
                return None
            if c_skips and (c_fails or c_errs):
                return None
            suite_fail_nodes += len(c_fails)
            suite_err_nodes += len(c_errs)
            suite_skip_nodes += len(c_skips)
            if c_fails or c_errs:
                continue
            if c_skips:
                sk_type = (c_skips[0].attrib.get("type") or "").lower()
                if "xfail" in sk_type:
                    xfailed += 1
                else:
                    skipped += 1
            else:
                passed_cases += 1

        if suite_fail_nodes != s_failures or suite_err_nodes != s_errors:
            return None
        if s_skipped is not None and suite_skip_nodes != s_skipped:
            return None

        total += s_tests
        failed += s_failures
        errors += s_errors

    term = _extract_test_counts_detailed(stdout_text, "pytest")
    raw_xp = int(term.get("tests_xpassed", 0))
    xpassed = raw_xp if (term.get("tests_run") == total and 0 <= raw_xp <= passed_cases) else 0
    return _normalize_test_outcomes(
        "pytest",
        tests_run=total,
        tests_executed=passed_cases,
        tests_skipped=skipped,
        tests_xfailed=xfailed,
        tests_xpassed=xpassed,
        tests_failed=failed,
        tests_errors=errors,
    )


def _extract_test_counts_detailed(
    output: str,
    runner: str,
    *,
    stderr: Optional[str] = None,
) -> Dict[str, int]:
    """Parse authoritative terminal summary line/footer and validate counter consistency."""
    zero = dict(_ZERO_TEST_OUTCOMES)
    if runner == "pytest":
        non_empty = [ln.strip() for ln in (output or "").splitlines() if ln.strip()]
        for ln in reversed(non_empty[-5:]):
            m_sum = _PYTEST_SUMMARY_LINE_RE.match(ln)
            if not m_sum:
                continue
            counts: Dict[str, int] = {}
            for c_m in _PYTEST_CLAUSE_RE.finditer(m_sum.group(1)):
                key = c_m.group(2)
                if key == "error":
                    key = "errors"
                counts[key] = counts.get(key, 0) + int(c_m.group(1))
            passed = counts.get("passed", 0)
            failed = counts.get("failed", 0)
            errors = counts.get("errors", 0)
            skipped = counts.get("skipped", 0)
            xfailed = counts.get("xfailed", 0)
            xpassed = counts.get("xpassed", 0)
            total = passed + failed + errors + skipped + xfailed + xpassed
            # pytest xfail(run=False) does not execute the test body; only passed + xpassed prove execution
            executed = passed + xpassed
            norm = _normalize_test_outcomes(
                "pytest",
                tests_run=total,
                tests_executed=executed,
                tests_skipped=skipped,
                tests_xfailed=xfailed,
                tests_xpassed=xpassed,
                tests_failed=failed,
                tests_errors=errors,
            )
            return norm if norm is not None else zero
        return zero

    stream = stderr if (stderr is not None and stderr.strip()) else (output or "")
    trimmed = stream.rstrip()
    m_foot = _UNITTEST_FOOTER_RE.search(trimmed)
    if not m_foot:
        return zero
    ran = int(m_foot.group(1))
    status_word = m_foot.group(2)
    details = m_foot.group(3) or ""
    allowed_ut_keys = {"skipped", "expected failures", "unexpected successes", "failures", "errors"}
    kv: Dict[str, int] = {}
    if details.strip():
        for part in details.split(","):
            if "=" not in part:
                return zero
            k, v = part.strip().rsplit("=", 1)
            k_clean = k.strip().lower()
            v_clean = v.strip()
            if k_clean not in allowed_ut_keys or not _NONNEG_INT_STR_RE.fullmatch(v_clean):
                return zero
            kv[k_clean] = int(v_clean)
    skipped = kv.get("skipped", 0)
    xfailed = kv.get("expected failures", 0)
    xpassed = kv.get("unexpected successes", 0)
    failed = kv.get("failures", 0)
    errors = kv.get("errors", 0)
    if status_word == "OK" and (failed > 0 or errors > 0 or xpassed > 0):
        return zero
    if status_word == "FAILED" and (failed + errors + xpassed) == 0:
        return zero
    executed = max(0, ran - skipped - xfailed - xpassed - failed - errors)
    norm = _normalize_test_outcomes(
        "unittest",
        tests_run=ran,
        tests_executed=executed,
        tests_skipped=skipped,
        tests_xfailed=xfailed,
        tests_xpassed=xpassed,
        tests_failed=failed,
        tests_errors=errors,
    )
    return norm if norm is not None else zero


def _extract_test_counts(output: str, runner: str, *, stderr: Optional[str] = None) -> Tuple[int, int, int]:
    """Return `(tests_run, tests_executed, tests_skipped)` for pytest or stdlib unittest."""
    d = _extract_test_counts_detailed(output, runner, stderr=stderr)
    return d["tests_run"], d["tests_executed"], d["tests_skipped"]


def _extract_tests_run_count(output: str, runner: str) -> int:
    return _extract_test_counts(output, runner)[0]


BoundRecord = Tuple[str, bytes]  # (resolved identity recorded at validation, the validated bytes)


def _v2_files_digest(paths: Sequence[Optional[str]],
                     bound: Optional[Sequence[BoundRecord]] = None) -> Tuple[str, List[str]]:
    """v2 file digest: for each existing file, resolved path + NUL + bytes; returns (hex or "", resolved inputs).
    ``bound`` records (canonical-document inputs) are appended exactly as validated: their identity is never
    re-resolved and their path is never reopened."""
    h = hashlib.sha256()
    used: List[str] = []
    for cand_p in paths:
        if cand_p:
            cp = Path(str(cand_p)).expanduser()
            if cp.is_file():
                h.update(str(cp.resolve()).encode("utf-8") + b"\0")
                h.update(cp.read_bytes())
                used.append(str(cp.resolve()))
    for key, data in bound or ():
        h.update(key.encode("utf-8") + b"\0")
        h.update(data)
        used.append(key)
    return (h.hexdigest() if used else ""), used


def v2_evidence_sha256(evidence_paths: Sequence[Optional[str]], observed_result: Optional[str], reviewer_id: Optional[str],
                       review_file: Optional[str],
                       bound: Optional[Sequence[BoundRecord]] = None) -> Tuple[str, List[str]]:
    """THE v2 evidence encoder (shared contract; Gate 2's consumer recomputes exactly this from evidence_inputs):
    JSON envelope {files: v2 file digest, observed_result, reviewer_id, review_file}, sorted keys, sha256.
    Returns ("", inputs) when there is no evidence at all."""
    files, inputs = _v2_files_digest(evidence_paths, bound)
    if files or str(observed_result or "").strip() or str(reviewer_id or "").strip() or review_file:
        return hashlib.sha256(json.dumps({
            "files": files, "observed_result": str(observed_result or "").strip(),
            "reviewer_id": str(reviewer_id or "").strip(), "review_file": str(review_file or ""),
        }, sort_keys=True).encode("utf-8")).hexdigest(), inputs
    return "", inputs


def v2_materialize_evidence(inputs: Sequence[str], home_dir: str,
                            bound: Optional[Sequence[BoundRecord]] = None) -> List[Dict[str, Any]]:
    """Copy each evidence input's bytes into the local private content-addressed store
    (<home>/.local/share/tisa-agent-gateway/receipts/evidence/<sha256>, 0600 in 0700 dirs) so Gate 2 can recompute the
    evidence digest from bounded LOCAL data without opening the original (possibly remote) paths."""
    store = Path(home_dir) / ".local" / "share" / "tisa-agent-gateway" / "receipts" / "evidence"
    store.mkdir(parents=True, mode=0o700, exist_ok=True)
    blobs: List[Dict[str, Any]] = []
    bound_list = list(bound or ())
    path_inputs = list(inputs)[:len(inputs) - len(bound_list)] if bound_list else list(inputs)
    if bound_list and [k for k, _ in bound_list] != list(inputs)[len(path_inputs):]:
        raise ValueError("bound evidence records do not match the evidence inputs they were encoded as")
    items = [(p, None) for p in path_inputs] + [(k, d) for k, d in bound_list]
    for path, held in items:
        data = held if held is not None else Path(path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        dest = store / digest
        if not dest.is_file() or dest.is_symlink():
            tmp = store / (".%s.%d.tmp" % (digest, os.getpid()))
            fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            os.replace(tmp, dest)
        blobs.append({"path": path, "sha256": digest, "bytes": len(data)})
    return blobs


def _full_head() -> str:
    rc, out, _ = sh(["git", "rev-parse", "HEAD"])
    return out.strip() if rc == 0 else ""


def _validate_review_file(
    review_file: Optional[str],
    author_family: Optional[str],
    *,
    require_author_family: bool = True,
) -> Tuple[bool, str, str]:
    if require_author_family and not (author_family and author_family.strip()):
        return False, "missing --author-family (required to prove non-author model family review)", ""
    if not review_file:
        return False, "missing --review-file (required existing non-author 04 Reviews/*.md file)", ""
    p = Path(review_file).expanduser()
    norm_str = str(p).replace("\\", "/")
    if "04 Reviews/" not in norm_str:
        return False, f"--review-file must live inside 04 Reviews/ (got {review_file!r})", ""
    if not p.is_file():
        return False, f"--review-file does not exist: {review_file!r}", ""
    if p.stat().st_size == 0:
        return False, f"--review-file is empty: {review_file!r}", ""
    text = p.read_text(encoding="utf-8", errors="replace")
    verdicts = _VERDICT_RE.findall(text)
    if not verdicts:
        return False, f"--review-file has no VERDICT: PASS line: {review_file!r}", ""
    if verdicts[-1].upper() != "PASS":
        return False, f"--review-file final verdict is {verdicts[-1].upper()} (not PASS): {review_file!r}", ""

    reviewer_lines: List[str] = []
    embedded_author_lines: List[str] = []
    for raw_ln in text.splitlines()[:50]:
        low_ln = raw_ln.strip().lower()
        if re.match(r"^(?:[-*#>\s]*)(?:reviewer(?:\s+identity|\s+family)?|reviewed\s+by|independent\s+reviewer|model)\s*:", low_ln):
            split_parts = re.split(r"(?:[,;|]\s*|\s+)author(?:\s+family|\s+session)?\s*[:=]", low_ln, maxsplit=1)
            reviewer_lines.append(split_parts[0])
            if len(split_parts) > 1:
                embedded_author_lines.append(split_parts[1])
        elif re.match(r"^(?:[-*#>\s]*)author(?:\s+family)?\s*:", low_ln):
            embedded_author_lines.append(low_ln)
        elif re.match(r"^(?:[-*#>\s]*)(?:openai\s+codex|codex\s+cli|claude\s+|anthropic\s+|gemini\s+).*independent.*reviewer", low_ln):
            reviewer_lines.append(low_ln)
    if not reviewer_lines:
        return False, f"--review-file lacks explicit Reviewer identity header: {review_file!r}", ""

    reviewer_fam = _canonical_model_family("\n".join(reviewer_lines))
    if reviewer_fam is None:
        return False, f"--review-file has unrecognized Reviewer model family (cannot verify cross-family independence): {review_file!r}", ""

    if embedded_author_lines:
        emb_fam = _canonical_model_family("\n".join(embedded_author_lines))
        if emb_fam and emb_fam == reviewer_fam:
            return False, f"--review-file has matching reviewer & embedded author family ({reviewer_fam!r}): {review_file!r}", ""

    if author_family and author_family.strip():
        caller_fam = _canonical_model_family(author_family) or author_family.strip().lower()
        if caller_fam == reviewer_fam:
            return False, f"--review-file appears written by same model family {caller_fam!r}", ""
    return True, str(p), text


def _validate_live_json_dict(obj: Mapping[str, Any], live_receipt: str) -> Tuple[bool, str]:
    if obj.get("dry_run") is True or obj.get("mock") is True:
        return False, f"--live-receipt has dry_run/mock=true (rejected): {live_receipt!r}"
    if obj.get("ok") is False:
        return False, f"--live-receipt has ok=false (rejected): {live_receipt!r}"
    ec = obj.get("exit_code")
    if ec is not None and ec != 0:
        return False, f"--live-receipt has non-zero exit_code={ec!r} (rejected): {live_receipt!r}"
    st = str(obj.get("status") or obj.get("verdict") or "").strip().lower()
    if st in ("fail", "failed", "failure", "error", "denied", "timeout", "dry_run"):
        return False, f"--live-receipt has failing status={st!r} (rejected): {live_receipt!r}"
    has_pos = (
        obj.get("ok") is True
        or ec == 0
        or st in ("live", "ok", "pass", "passed", "running", "active", "healthy")
        or bool(obj.get("pid"))
    )
    if not has_pos:
        return False, f"--live-receipt lacks positive live execution proof (status/ok/exit_code/pid): {live_receipt!r}"
    return True, live_receipt


def _validate_live_receipt(live_receipt: Optional[str]) -> Tuple[bool, str]:
    if not live_receipt:
        return False, "missing --live-receipt (required real live execution receipt for cli_hook_or_service)"
    p = Path(live_receipt).expanduser()
    if not p.is_file():
        return False, f"--live-receipt does not exist: {live_receipt!r}"
    if p.stat().st_size == 0:
        return False, f"--live-receipt is empty: {live_receipt!r}"
    text = p.read_text(encoding="utf-8", errors="replace").strip()
    if not text:
        return False, f"--live-receipt is whitespace-only: {live_receipt!r}"
    if _BAD_RECEIPT_RE.search(text):
        return False, f"--live-receipt indicates dry-run, mock, or placeholder output (rejected): {live_receipt!r}"
    if text.startswith("{") or text.startswith("["):
        try:
            obj = json.loads(text)
        except ValueError as exc:
            return False, f"--live-receipt invalid JSON: {exc}"
        # Reject empty or failing JSON arrays (B-15)
        if isinstance(obj, dict):
            ok_d, msg_d = _validate_live_json_dict(obj, live_receipt)
            return (ok_d, str(p) if ok_d else msg_d)
        if isinstance(obj, list):
            if not obj:
                return False, f"--live-receipt is an empty JSON array (rejected): {live_receipt!r}"
            for item in obj:
                if not isinstance(item, dict):
                    return False, f"--live-receipt JSON array contains non-object item (rejected): {live_receipt!r}"
                ok_d, msg_d = _validate_live_json_dict(item, live_receipt)
                if not ok_d:
                    return False, msg_d
            return True, str(p)
        return False, f"--live-receipt JSON must be an object or non-empty array of passing objects: {live_receipt!r}"

    # Plain-text receipt: case-insensitive failure check + mandatory positive execution evidence (B-15)
    if _TEXT_FAIL_RE.search(text):
        return False, f"--live-receipt text indicates failure/error (rejected): {live_receipt!r}"
    if not _TEXT_POS_LIVE_RE.search(text):
        return False, f"--live-receipt plain text lacks positive execution proof (exit_code=0, status=live/ok/pass, pid=, etc.): {live_receipt!r}"
    return True, str(p)


def _validate_rendered_visual_file(vpath: str) -> Tuple[bool, str]:
    p = Path(vpath).expanduser()
    if not p.is_file() or p.stat().st_size == 0:
        return False, f"missing or empty: {vpath!r}"
    ext = p.suffix.lower()
    if ext not in ALLOWED_VISUAL_EXTS:
        return False, f"unsupported visual extension {ext!r} (expected one of {sorted(ALLOWED_VISUAL_EXTS)}): {vpath!r}"
    data = p.read_bytes()
    if ext == ".png":
        if len(data) < 33 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            return False, f"invalid or truncated PNG file (<33 bytes or bad signature): {vpath!r}"
        # Parse PNG chunks to prove IHDR (>0x0), >=1 valid decompressible IDAT, and IEND (B-15)
        pos = 8
        saw_ihdr = False
        saw_plte = False
        plte_entries = 0
        saw_idat = False
        saw_iend = False
        width = 0
        height = 0
        bit_depth = 0
        color_type = -1
        interlace = -1
        idat_chunks: List[bytes] = []
        while pos + 12 <= len(data):
            chunk_len = struct.unpack(">I", data[pos:pos + 4])[0]
            chunk_type = data[pos + 4:pos + 8]
            chunk_end = pos + 12 + chunk_len
            if chunk_end > len(data):
                return False, f"truncated PNG chunk {chunk_type!r}: {vpath!r}"
            chunk_data = data[pos + 8:pos + 8 + chunk_len]
            chunk_crc = struct.unpack(">I", data[pos + 8 + chunk_len:chunk_end])[0]
            calc_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
            if chunk_crc != calc_crc:
                return False, f"PNG chunk {chunk_type!r} CRC mismatch: {vpath!r}"
            if not saw_ihdr and chunk_type != b"IHDR":
                return False, f"PNG first chunk must be IHDR (got {chunk_type!r}): {vpath!r}"
            if chunk_type == b"IHDR":
                if saw_ihdr or chunk_len != 13:
                    return False, f"malformed or duplicate PNG IHDR chunk: {vpath!r}"
                width, height, bit_depth, color_type, comp_m, filt_m, interlace = struct.unpack(">IIBBBBB", chunk_data)
                if comp_m != 0 or filt_m != 0 or interlace not in (0, 1):
                    return False, f"invalid PNG IHDR method flags: {vpath!r}"
                saw_ihdr = True
            elif chunk_type == b"PLTE":
                if saw_plte or saw_idat or color_type in (0, 4):
                    return False, f"invalid PLTE chunk placement or duplicate/forbidden for color_type={color_type}: {vpath!r}"
                if chunk_len == 0 or (chunk_len % 3 != 0):
                    return False, f"invalid PNG PLTE length {chunk_len}: {vpath!r}"
                plte_entries = chunk_len // 3
                max_entries = min(256, 1 << bit_depth) if color_type == 3 else 256
                if plte_entries > max_entries:
                    return False, f"PNG PLTE has {plte_entries} entries (max {max_entries} for color_type={color_type}, bit_depth={bit_depth}): {vpath!r}"
                saw_plte = True
            elif chunk_type == b"IDAT":
                saw_idat = True
                if chunk_len > 0:
                    idat_chunks.append(chunk_data)
            elif chunk_type == b"IEND":
                if chunk_len != 0:
                    return False, f"non-empty PNG IEND chunk: {vpath!r}"
                saw_iend = True
                pos = chunk_end
                break
            pos = chunk_end
        if not saw_ihdr or width == 0 or height == 0:
            return False, f"PNG missing valid IHDR with non-zero dimensions ({width}x{height}): {vpath!r}"
        channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
        valid_depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}.get(color_type, ())
        if channels is None or bit_depth not in valid_depths:
            return False, f"invalid PNG color_type/bit_depth ({color_type}/{bit_depth}): {vpath!r}"
        if color_type == 3 and not saw_plte:
            return False, f"indexed-color PNG missing valid PLTE chunk: {vpath!r}"
        if not idat_chunks:
            return False, f"PNG missing IDAT image data chunk: {vpath!r}"
        try:
            raw_pixels = zlib.decompress(b"".join(idat_chunks))
        except zlib.error as exc:
            return False, f"PNG IDAT zlib decompression failed ({exc}): {vpath!r}"
        # Validate exact decompressed scanline length, filter bytes (0..4), AND indexed-color palette indices (W3C PNG §7, §9, §11.2.2 — B-15)
        pass_dims: List[Tuple[int, int]] = []
        if interlace == 0:
            pass_dims.append((width, height))
        else:
            for x0, dx, y0, dy in ((0, 8, 0, 8), (4, 8, 0, 8), (0, 4, 4, 8), (2, 4, 0, 4), (0, 2, 2, 4), (1, 2, 0, 2), (0, 1, 1, 2)):
                pw = (width - x0 + dx - 1) // dx if width > x0 else 0
                ph = (height - y0 + dy - 1) // dy if height > y0 else 0
                if pw > 0 and ph > 0:
                    pass_dims.append((pw, ph))
        expected_bytes = sum(ph * (1 + (pw * channels * bit_depth + 7) // 8) for pw, ph in pass_dims)
        if len(raw_pixels) != expected_bytes:
            return False, f"PNG IDAT decompressed size mismatch ({len(raw_pixels)} != expected {expected_bytes} bytes): {vpath!r}"
        off = 0
        for pw, ph in pass_dims:
            row_len = (pw * channels * bit_depth + 7) // 8
            prev_row = bytes(row_len)
            for _row in range(ph):
                ftype = raw_pixels[off]
                if ftype > 4:
                    return False, f"PNG invalid scanline filter type {ftype} (must be 0..4): {vpath!r}"
                if color_type == 3:
                    # Unfilter scanline (bpp=1 for indexed color) and verify every pixel index < plte_entries
                    filt_row = raw_pixels[off + 1:off + 1 + row_len]
                    recon = bytearray(row_len)
                    if ftype == 0:
                        recon[:] = filt_row
                    elif ftype == 1:
                        for i in range(row_len):
                            a = recon[i - 1] if i > 0 else 0
                            recon[i] = (filt_row[i] + a) & 0xFF
                    elif ftype == 2:
                        for i in range(row_len):
                            recon[i] = (filt_row[i] + prev_row[i]) & 0xFF
                    elif ftype == 3:
                        for i in range(row_len):
                            a = recon[i - 1] if i > 0 else 0
                            recon[i] = (filt_row[i] + ((a + prev_row[i]) >> 1)) & 0xFF
                    else:  # ftype == 4 (Paeth)
                        for i in range(row_len):
                            a = recon[i - 1] if i > 0 else 0
                            b = prev_row[i]
                            c = prev_row[i - 1] if i > 0 else 0
                            p_val = a + b - c
                            pa, pb, pc = abs(p_val - a), abs(p_val - b), abs(p_val - c)
                            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                            recon[i] = (filt_row[i] + pr) & 0xFF
                    if bit_depth == 8:
                        for idx_val in recon[:pw]:
                            if idx_val >= plte_entries:
                                return False, f"PNG pixel palette index {idx_val} >= PLTE entries {plte_entries}: {vpath!r}"
                    else:
                        ppb = 8 // bit_depth
                        mask = (1 << bit_depth) - 1
                        for px in range(pw):
                            bval = recon[px // ppb]
                            shift = 8 - bit_depth * ((px % ppb) + 1)
                            idx_val = (bval >> shift) & mask
                            if idx_val >= plte_entries:
                                return False, f"PNG pixel palette index {idx_val} >= PLTE entries {plte_entries}: {vpath!r}"
                    prev_row = bytes(recon)
                off += 1 + row_len
        if not saw_iend:
            return False, f"PNG missing IEND trailer chunk: {vpath!r}"
    elif ext == ".pdf":
        if len(data) < 64 or not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
            return False, f"invalid or truncated PDF file (missing %PDF- or %%EOF): {vpath!r}"
    elif ext in (".jpg", ".jpeg"):
        if len(data) < 32 or not data.startswith(b"\xff\xd8\xff") or not data.endswith(b"\xff\xd9"):
            return False, f"invalid or truncated JPEG file: {vpath!r}"
    elif ext == ".webp":
        if len(data) < 20 or not (data.startswith(b"RIFF") and b"WEBP" in data[:16]):
            return False, f"invalid WEBP file: {vpath!r}"
    elif ext == ".svg":
        txt = data[:8192].decode("utf-8", errors="replace").lower()
        if "<svg" not in txt or "</svg>" not in data[-4096:].decode("utf-8", errors="replace").lower():
            return False, f"invalid or incomplete SVG content: {vpath!r}"
    return True, str(p)


def _review_verifies_governing_spec(rv_text: str, governing_spec: str) -> Tuple[bool, str]:
    """Ensure --review-file affirmatively verifies the governing spec (rejecting 'Did not inspect ...' — B-15)."""
    sp = Path(governing_spec).expanduser()
    room_spec = f"{sp.parent.name}/{sp.name}".lower()
    sp_name = sp.name.lower()
    room_name = sp.parent.name.lower()

    matching_lines: List[str] = []
    for ln in rv_text.splitlines():
        low = ln.lower()
        if room_spec in low or sp_name in low or (room_name and room_name in low and "spec" in low):
            matching_lines.append(ln)
    if not matching_lines:
        return False, f"--review-file does not reference governing spec ({sp.parent.name}/{sp.name})"
    for ln in matching_lines:
        if _SPEC_NEG_RE.search(ln):
            return False, f"--review-file explicitly states governing spec was not inspected ({ln.strip()[:120]!r})"
    if not any(_SPEC_POS_RE.search(ln) for ln in matching_lines):
        return False, f"--review-file mentions governing spec without affirmative inspection/comparison wording ({sp.parent.name}/{sp.name})"
    return True, "governing spec affirmatively verified in review"


def _load_compiled_maps_for_vcr(home_dir: Optional[str] = None) -> Optional[Dict[str, Any]]:
    eff_home = home_dir or os.path.expanduser("~")
    cm_path = Path(eff_home) / ".config" / "tisa-gates" / "compiled-maps.json"
    if not cm_path.is_file():
        return None
    try:
        obj = json.loads(cm_path.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def _safe_fnmatch(name: str, pat: str) -> bool:
    try:
        return fnmatch.fnmatch(name, pat)
    except re.error:
        return False


def _glob_matches_path(t_low: str, tp: Path, glob_pat: str) -> bool:
    gp = str(glob_pat).replace("\\", "/").casefold()
    if gp.startswith("**/"):
        sub = gp[3:]
        if sub.endswith("/**"):
            seg = "/" + sub[:-3].strip("/") + "/"
            return seg in t_low
        if "/" not in sub:
            return _safe_fnmatch(tp.name.casefold(), sub)
        return _safe_fnmatch(t_low, "*/" + sub) or t_low.endswith("/" + sub)
    if gp.startswith("/"):
        if gp.endswith("/**"):
            base_pref = gp[:-3].rstrip("/")
            return t_low == base_pref or t_low.startswith(base_pref + "/")
        return _safe_fnmatch(t_low, gp)
    rel_pair = f"{tp.parent.name}/{tp.name}".casefold()
    return _safe_fnmatch(tp.name.casefold(), gp) or _safe_fnmatch(rel_pair, gp)


def _auto_detect_triggers_for_targets(
    target_files: Sequence[str],
    compiled: Optional[Mapping[str, Any]],
) -> List[Tuple[str, Path]]:
    """Auto-match BOTH systems_map AND project change_triggers from compiled-maps.json against --target-file paths (B-14)."""
    if not compiled or not target_files:
        return []
    found: List[Tuple[str, Path]] = []
    all_trigs: List[Tuple[bool, Dict[str, Any]]] = []
    sm = compiled.get("systems_map") or {}
    for t in (sm.get("change_triggers") or []):
        if isinstance(t, dict):
            all_trigs.append((True, t))
    for proj in (compiled.get("projects") or {}).values():
        if isinstance(proj, dict):
            for t in (proj.get("change_triggers") or []):
                if isinstance(t, dict):
                    all_trigs.append((False, t))

    for tf in target_files:
        tp = Path(tf).expanduser().resolve()
        t_low = str(tp).replace("\\", "/").casefold()
        for is_sys, trig in all_trigs:
            tid = str(trig.get("id") or "")
            if not tid:
                continue
            for glob_pat in trig.get("match_globs") or []:
                if _glob_matches_path(t_low, tp, str(glob_pat)):
                    gp_s = str(glob_pat)
                    proj_root = tp.parent.parent if (not is_sys and "/" in gp_s and not gp_s.startswith("/")) else tp.parent
                    found.append((tid, proj_root))
                    break
    dedup: List[Tuple[str, Path]] = []
    seen: set[Tuple[str, str]] = set()
    for tid, pr in found:
        key = (tid, str(pr))
        if key not in seen:
            seen.add(key)
            dedup.append((tid, pr))
    return dedup


def _validate_standing_rule_rulings_parity(base_dir: Path) -> Tuple[bool, str]:
    """Verify AGENTS.md == CLAUDE.md byte parity AND every 'Tisa Lock' cites an existing ruling in continuity/TISA-RULINGS.md (B-14)."""
    ag = base_dir / "AGENTS.md"
    cl = base_dir / "CLAUDE.md"
    rul = base_dir / "continuity" / "TISA-RULINGS.md"
    for req in (ag, cl, rul):
        if not req.is_file() or req.stat().st_size == 0:
            return False, f"unit4_standing_rule missing required co-update file: {req}"
    if hashlib.sha256(ag.read_bytes()).hexdigest() != hashlib.sha256(cl.read_bytes()).hexdigest():
        return False, "unit4_standing_rule failed: AGENTS.md and CLAUDE.md are not byte-identical"

    known_ids = set(_RULING_PLAIN_RE.findall(rul.read_text(encoding="utf-8", errors="replace")))
    for fname in ("START-HERE.md", "AGENTS.md", "CLAUDE.md"):
        fp = base_dir / fname
        if not fp.is_file():
            continue
        norm_txt = _normalize_ruling_text(fp.read_text(encoding="utf-8", errors="replace"))
        for ln in norm_txt.splitlines():
            if not _TISA_LOCK_RE.search(ln):
                continue
            for clause in re.split(r"(?<=[.!?])\s+|\s*;\s*", ln):
                if not _TISA_LOCK_RE.search(clause):
                    continue
                rids = _RULING_ID_RE.findall(clause)
                if not rids:
                    return False, f"unit4_standing_rule failed: uncited 'Tisa Lock' in {fname} ({clause.strip()[:100]!r})"
                missing_ids = [r for r in rids if r not in known_ids]
                if missing_ids:
                    return False, f"unit4_standing_rule failed: ruling ID(s) {missing_ids!r} in {fname} missing from continuity/TISA-RULINGS.md"
    return True, "verified unit4_standing_rule parity (AGENTS.md == CLAUDE.md + all Tisa Lock rulings in TISA-RULINGS.md)"


def _validate_change_trigger(
    trigger_id: str,
    *,
    project_root: Optional[str] = None,
    home_dir: Optional[str] = None,
) -> Tuple[bool, str]:
    cm = _load_compiled_maps_for_vcr(home_dir)
    if cm is None:
        return False, f"compiled-maps.json missing; cannot validate --change-trigger {trigger_id!r}"
    all_triggers: List[Dict[str, Any]] = []
    sm = cm.get("systems_map") or {}
    all_triggers.extend(t for t in (sm.get("change_triggers") or []) if isinstance(t, dict))
    for proj in (cm.get("projects") or {}).values():
        if isinstance(proj, dict):
            all_triggers.extend(t for t in (proj.get("change_triggers") or []) if isinstance(t, dict))
    matched = [t for t in all_triggers if t.get("id") == trigger_id]
    if not matched:
        return False, f"unknown --change-trigger {trigger_id!r} (not in compiled-maps.json)"

    trig = matched[0]
    base_dir = Path(project_root).expanduser() if project_root else Path.cwd()
    missing_files: List[str] = []
    for req in list(trig.get("required_local_files") or []) + list(trig.get("required_co_updates") or []):
        rp = Path(str(req)).expanduser()
        if not rp.is_absolute():
            rp = base_dir / rp
        if not rp.is_file() or rp.stat().st_size == 0:
            missing_files.append(str(req))
    if missing_files:
        return False, f"change_trigger {trigger_id!r} missing required co-update file(s): {missing_files!r}"

    if trigger_id == "unit4_standing_rule":
        return _validate_standing_rule_rulings_parity(base_dir)
    return True, f"verified change_trigger {trigger_id!r} co-update parity"


CANONICAL_WRITE_RECEIPT_SCHEMA = "tisa-safe-write-receipt/1"


_SHA256_RE = re.compile(r"[0-9a-f]{64}")
_NOT_A_REPO_RE = re.compile(r"fatal: not a git repository \(or any of the parent directories\): \.git")


def _git_inspection(directory: Path) -> Tuple[str, str]:
    """Three states: ('repository', ''), ('non_git', ''), or ('error', diagnostic). Only Git's own positive
    "not a git repository" answer (searching across filesystems, with caller GIT_* overrides removed) establishes
    'non_git'; any other result (Git missing, unreadable metadata, dubious ownership, ...) is an inspection error."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_DISCOVERY_ACROSS_FILESYSTEM"] = "1"
    env["LC_ALL"] = "C"  # Git's messages are localised; only the C-locale answer is recognised
    rc, out, err = sh(["git", "-C", str(directory), "rev-parse", "--is-inside-work-tree"], env=env)
    if rc == 0 and out.strip() in ("true", "false"):  # 'false' = inside a .git directory: still repository
        return "repository", ""
    if rc == 128 and _NOT_A_REPO_RE.fullmatch((err or "").strip()):
        return "non_git", ""
    return "error", f"git rc={rc}: {(err or out or '').strip()[:200]}"


def _parse_pins(items: Optional[Sequence[str]], kind: str, targets: Mapping[str, str]) -> Tuple[Dict[str, str], List[str]]:
    """Validate every caller pin: '<path>=<64 lowercase hex>', path must be one of the requested targets, no
    conflicting duplicates. Nothing supplied is silently ignored."""
    pins: Dict[str, str] = {}
    errors: List[str] = []
    for item in items or []:
        kp, sep, val = str(item).rpartition("=")
        val = val.strip()
        if not sep or not kp.strip() or not _SHA256_RE.fullmatch(val):
            errors.append(f"canonical: malformed --expect-{kind}-sha256 {item!r} (want <path>=<64 lowercase hex>)")
            continue
        key = str(Path(kp.strip()).expanduser().resolve())
        if key not in targets:
            errors.append(f"canonical: --expect-{kind}-sha256 names {kp.strip()!r}, which is not a --target-file")
            continue
        if key in pins and pins[key] != val:
            errors.append(f"canonical: conflicting --expect-{kind}-sha256 pins for {kp.strip()!r}")
            continue
        pins[key] = val
    return pins, errors


def _read_snapshot(path: Path) -> Tuple[bytes, os.stat_result]:
    """One bound read: open without following a final symlink, fstat the SAME descriptor, read all of it."""
    fd = os.open(str(path), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        st = os.fstat(fd)
        chunks = []
        while True:
            c = os.read(fd, 1 << 16)
            if not c:
                break
            chunks.append(c)
    finally:
        os.close(fd)
    return b"".join(chunks), st


def check_canonical_documents(target_files: Sequence[str], write_receipts: Sequence[str],
                              expect_before: Optional[Sequence[str]] = None,
                              expect_after: Optional[Sequence[str]] = None
                              ) -> Tuple[List[str], List[Dict[str, Any]], Dict[str, bytes]]:
    # snapshots: {resolved identity recorded at validation -> validated bytes}; callers build BoundRecords from it
    """unit4-f03 Gap B: non-Git canonical documents written by the safe writer. Missing/stale/mismatched controls only
    (receipts are unsigned local JSON): receipt bound to the target, current readback == after, backup == before,
    caller pins, canonical writer identity. Each target and receipt is read ONCE; returns (errors, per-target proof,
    snapshots {resolved path: validated bytes}) so every emitted hash and blob uses exactly the validated bytes."""
    errors: List[str] = []
    proofs: List[Dict[str, Any]] = []
    snapshots: Dict[str, bytes] = {}
    by_path: Dict[str, Tuple[str, Dict[str, Any], bytes]] = {}
    for rp_s in write_receipts:
        rp = Path(rp_s).expanduser()
        if rp.is_symlink() or not rp.is_file():
            errors.append(f"canonical: write receipt missing or symlink: {rp_s!r}")
            continue
        try:
            rbytes, _ = _read_snapshot(rp)
            obj = json.loads(rbytes.decode("utf-8"))
        except (OSError, ValueError):
            errors.append(f"canonical: write receipt is not readable JSON: {rp_s!r}")
            continue
        if not isinstance(obj, dict) or not isinstance(obj.get("path"), str):
            errors.append(f"canonical: write receipt has no path: {rp_s!r}")
            continue
        by_path[str(Path(obj["path"]).expanduser().resolve())] = (str(rp.resolve()), obj, rbytes)
    targets = {str(Path(t).expanduser().resolve()): t for t in target_files}
    pins_before, e1 = _parse_pins(expect_before, "before", targets)
    pins_after, e2 = _parse_pins(expect_after, "after", targets)
    errors += e1 + e2
    for key, tf in targets.items():
        tp = Path(tf).expanduser()
        if tp.is_symlink() or not tp.is_file():
            errors.append(f"canonical: target missing or symlink: {tf!r}")
            continue
        state, diag = _git_inspection(tp.resolve().parent)
        if state == "repository":
            errors.append(f"canonical: {tf!r} is inside a Git work tree; repository files use the Git route")
            continue
        if state != "non_git":
            errors.append(f"canonical: {tf!r}: Git inspection failed, non-Git not established ({diag})")
            continue
        if key not in by_path:
            errors.append(f"canonical: no write receipt bound to {tf!r}")
            continue
        rpath, w, rbytes = by_path[key]
        bad: List[str] = []
        if w.get("schema") != CANONICAL_WRITE_RECEIPT_SCHEMA:
            bad.append(f"receipt schema {w.get('schema')!r} != {CANONICAL_WRITE_RECEIPT_SCHEMA!r}")
        need = ("ok", "changed", "ino_before", "ino_after", "sha256_before", "sha256_after", "bytes", "u4_root",
                "host", "writer_sha256", "ts")
        missing = [k for k in need if k not in w]
        if missing:
            bad.append(f"receipt fields missing {missing}")
        for k in ("sha256_before", "sha256_after", "writer_sha256"):
            if k in w and not (isinstance(w[k], str) and _SHA256_RE.fullmatch(w[k])):
                bad.append(f"receipt {k} is not a 64-hex sha256")
        if "host" in w and not (isinstance(w["host"], str) and w["host"].strip()):
            bad.append("receipt host is empty")
        if bad:
            errors.append(f"canonical: {tf!r}: " + "; ".join(bad))
            continue
        try:
            data, st = _read_snapshot(tp)
        except OSError as exc:
            errors.append(f"canonical: {tf!r}: cannot read target: {exc}")
            continue
        cur_sha = hashlib.sha256(data).hexdigest()
        u4 = Path(str(w["u4_root"])).expanduser().resolve()
        if w.get("ok") is not True:
            bad.append("receipt ok is not true")
        if u4 not in tp.resolve().parents:
            bad.append(f"target is not inside receipt u4_root {str(u4)!r}")
        if cur_sha != w["sha256_after"] or len(data) != w["bytes"]:
            bad.append(f"stale: current sha256 {cur_sha[:12]} / {len(data)} B != receipt after "
                       f"{str(w['sha256_after'])[:12]} / {w['bytes']} B")
        if not (st.st_ino == w["ino_after"] == w["ino_before"]) or st.st_nlink != 1:
            bad.append(f"inode/link mismatch (now {st.st_ino}, nlink {st.st_nlink}; receipt {w['ino_before']}->{w['ino_after']})")
        if w["changed"]:
            bk = Path(str(w.get("backup") or "")).expanduser()
            sup = (u4 / "continuity" / "_superseded").resolve()
            if not w.get("backup") or bk.is_symlink() or not bk.is_file() or sup not in bk.resolve().parents:
                bad.append("backup missing or not under continuity/_superseded")
            elif hashlib.sha256(_read_snapshot(bk)[0]).hexdigest() != w["sha256_before"]:
                bad.append("backup bytes != receipt sha256_before")
        elif w["sha256_before"] != w["sha256_after"]:
            bad.append("unchanged receipt with different before/after hashes")
        if key in pins_before and pins_before[key] != w["sha256_before"]:
            bad.append("before sha256 != caller pin")
        if key in pins_after and pins_after[key] != w["sha256_after"]:
            bad.append("after sha256 != caller pin")
        writer = u4 / "work-control" / "safe_unit4_write.py"
        if writer.is_symlink() or not writer.is_file():
            bad.append(f"installed canonical writer missing or not a regular file: {str(writer)!r}")
        else:
            writer_now = hashlib.sha256(_read_snapshot(writer)[0]).hexdigest()
            if w["writer_sha256"] != writer_now:
                bad.append(f"writer {w['writer_sha256'][:12]} != installed canonical writer {writer_now[:12]}")
        if bad:
            errors.append(f"canonical: {tf!r}: " + "; ".join(bad))
            continue
        snapshots[key] = data
        snapshots[rpath] = rbytes
        proofs.append({"path": key, "before_sha256": w["sha256_before"], "after_sha256": cur_sha,
                       "inode": st.st_ino, "changed": bool(w["changed"]), "writer_sha256": w["writer_sha256"],
                       "writer_host": w["host"], "writer_actor": w.get("actor", ""), "written_at": w["ts"],
                       "write_receipt": rpath, "write_receipt_sha256": hashlib.sha256(rbytes).hexdigest()})
    return errors, proofs, snapshots


def receipt(
    test: Optional[str] = None,
    bead: Optional[str] = None,
    *,
    beads_dir: Optional[str] = None,
    force_unittest: bool = False,
    artifact_class: Optional[str] = None,
    live_receipt: Optional[str] = None,
    review_file: Optional[str] = None,
    rendered_visuals: Optional[Sequence[str]] = None,
    governing_spec: Optional[str] = None,
    change_trigger: Optional[str] = None,
    author_family: Optional[str] = None,
    target_files: Optional[Sequence[str]] = None,
    before_inodes: Optional[Sequence[str]] = None,
    write_receipt: Optional[str] = None,
    project_root: Optional[str] = None,
    home_dir: Optional[str] = None,
    require_zero_skips: bool = False,
    confirmed_by_user: Optional[str] = None,
    compact_receipt_out: Optional[str] = None,
    reviewer_id: Optional[str] = None,
    observed_result: Optional[str] = None,
    receipt_schema: str = "v1",
    artifact_label: Optional[str] = None,
    canonical_document: bool = False,
    expect_before_sha256: Optional[Sequence[str]] = None,
    expect_after_sha256: Optional[Sequence[str]] = None,
) -> Dict[str, object]:
    write_receipts: List[str] = ([write_receipt] if isinstance(write_receipt, str) else list(write_receipt or []))
    write_receipt = write_receipts[0] if write_receipts else None
    st_rc, st, st_err = sh(["git", "status", "--short"])
    hd_rc, head, hd_err = sh(["git", "rev-parse", "--short", "HEAD"])
    git_ok = (st_rc == 0) and (hd_rc == 0) and bool(head.strip())
    uncommitted: List[str] = st.strip().splitlines() if (st_rc == 0 and st.strip()) else []

    py: Dict[str, object] = {
        "ran": False,
        "tests_run": 0,
        "tests_executed": 0,
        "tests_skipped": 0,
        "tests_xfailed": 0,
        "tests_xpassed": 0,
        "tests_failed": 0,
        "tests_errors": 0,
    }
    if test:
        use_pytest = (not force_unittest) and _has_pytest()
        runner = "pytest" if use_pytest else "unittest"
        with tempfile.TemporaryDirectory(prefix="vcr_stats_") as stats_dir:
            stats_file = str(Path(stats_dir) / "unittest_stats.json") if not use_pytest else None
            junit_xml = str(Path(stats_dir) / "pytest_junit.xml") if use_pytest else None
            cmd = _build_test_cmd(test, use_pytest=use_pytest, stats_file=stats_file, junit_xml=junit_xml)
            rc, o, e = sh(cmd)
            structured: Optional[Dict[str, int]] = None
            if not use_pytest and stats_file:
                structured = _parse_unittest_stats_file(Path(stats_file))
            elif use_pytest and junit_xml:
                structured = _parse_pytest_junit_xml(Path(junit_xml), o)

            structured_ok = structured is not None
            if structured is None:
                structured = dict(_ZERO_TEST_OUTCOMES)

        combined = (o + "\n" + e).strip()
        py = {
            "ran": rc is not None,
            "runner": runner,
            "command": cmd,
            "exit_code": rc,
            "structured_ok": structured_ok,
            "tests_run": structured["tests_run"],
            "tests_executed": structured["tests_executed"],
            "tests_skipped": structured["tests_skipped"],
            "tests_xfailed": structured["tests_xfailed"],
            "tests_xpassed": structured["tests_xpassed"],
            "tests_failed": structured["tests_failed"],
            "tests_errors": structured["tests_errors"],
            "summary": combined.splitlines()[-5:],
        }

    bd: Dict[str, object] = {"ran": False}
    if bead:
        bd_env = dict(os.environ)
        eff_beads_dir = _resolve_beads_dir(beads_dir or bd_env.get("BEADS_DIR"))
        if eff_beads_dir:
            bd_env["BEADS_DIR"] = eff_beads_dir
        rc, o, e = sh(["bd", "show", bead], env=bd_env)
        bd = {
            "ran": rc is not None,
            "beads_dir": eff_beads_dir,
            "exit_code": rc,
            "output": (o or e).strip()[:400],
        }

    if artifact_class == "subagent_draft":
        return {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "host": socket.gethostname(),
            "signed": False,
            "artifact_class": artifact_class,
            "git_ok": git_ok,
            "git_head": head.strip() if hd_rc == 0 else "",
            "uncommitted_files": uncommitted,
            "pytest": py,
            "bead_readback": bd,
            "artifact_proof": {"subagent_draft": "capped at written"},
            "authorized_state": "written",
            "allowed_delivery_state": "written",
            "not_verified_because": "subagent_draft is capped at state 'written' (never 'verified' or 'live')",
        }

    tests_required = artifact_class not in ("docs_or_config", "subagent_draft")
    n_skipped_val = int(py.get("tests_skipped") or 0)
    n_xfailed_val = int(py.get("tests_xfailed") or 0)
    n_xpassed_val = int(py.get("tests_xpassed") or 0)
    n_failed_val = int(py.get("tests_failed") or 0)
    n_errors_val = int(py.get("tests_errors") or 0)
    unittest_unexpected_success = bool(py.get("runner") == "unittest" and n_xpassed_val > 0)
    reported_failure = bool(n_failed_val > 0 or n_errors_val > 0 or unittest_unexpected_success)
    skip_violation = bool(require_zero_skips and (n_skipped_val > 0 or n_xfailed_val > 0))
    structured_ok_flag = bool(py.get("structured_ok"))
    tests_ok = (
        structured_ok_flag
        and not reported_failure
        and py.get("exit_code") == 0
        and int(py.get("tests_executed") or 0) >= 1
        and not skip_violation
    ) if (tests_required or test) else True
    bead_ok = bd.get("exit_code") == 0
    clean_tree = git_ok and len(uncommitted) == 0

    class_checks: Dict[str, object] = {}
    class_errors: List[str] = []

    if artifact_class == "cli_hook_or_service":
        lr_ok, lr_msg = _validate_live_receipt(live_receipt)
        class_checks["live_receipt"] = {"ok": lr_ok, "detail": lr_msg}
        if not lr_ok:
            class_errors.append(lr_msg)
        rv_ok, rv_msg, _ = _validate_review_file(review_file, author_family, require_author_family=True)
        class_checks["review_file"] = {"ok": rv_ok, "detail": rv_msg}
        if not rv_ok:
            class_errors.append(rv_msg)
    elif artifact_class == "visual_svg_ui_or_pdf":
        vis_list = list(rendered_visuals or [])
        if not vis_list:
            class_errors.append("missing --rendered-visual (at least one valid rendered image/PDF required)")
            class_checks["rendered_visuals"] = {"ok": False, "paths": []}
        else:
            bad_vis: List[str] = []
            for v in vis_list:
                v_ok, v_msg = _validate_rendered_visual_file(v)
                if not v_ok:
                    bad_vis.append(v_msg)
            class_checks["rendered_visuals"] = {"ok": not bad_vis, "paths": vis_list, "errors": bad_vis}
            if bad_vis:
                class_errors.append(f"--rendered-visual validation failed: {bad_vis!r}")
        spec_ok = bool(governing_spec and Path(governing_spec).expanduser().is_file() and Path(governing_spec).expanduser().stat().st_size > 0)
        class_checks["governing_spec"] = {"ok": spec_ok, "path": governing_spec}
        if not spec_ok:
            class_errors.append(f"missing or empty --governing-spec: {governing_spec!r}")
        rv_ok, rv_msg, rv_text = _validate_review_file(review_file, author_family, require_author_family=True)
        class_checks["review_file"] = {"ok": rv_ok, "detail": rv_msg}
        if not rv_ok:
            class_errors.append(rv_msg)
        elif spec_ok and governing_spec:
            sp_ok, sp_msg = _review_verifies_governing_spec(rv_text, governing_spec)
            class_checks["governing_spec_checked_in_review"] = {"ok": sp_ok, "detail": sp_msg}
            if not sp_ok:
                class_errors.append(sp_msg)
    elif artifact_class == "docs_or_config":
        t_list = list(target_files or [])
        if not t_list:
            class_errors.append("docs_or_config requires at least one --target-file")
            class_checks["inode_preserved"] = {"ok": False, "reason": "no --target-file supplied"}
        else:
            expected_by_path: Dict[str, int] = {}
            single_ino: Optional[int] = None
            for item in (before_inodes or []):
                s = str(item).strip()
                if "=" in s:
                    kp, vi = s.rsplit("=", 1)
                    if vi.strip().isdigit():
                        expected_by_path[str(Path(kp.strip()).expanduser().resolve())] = int(vi.strip())
                elif s.isdigit():
                    single_ino = int(s)
            for write_receipt in write_receipts:
                wrp = Path(write_receipt).expanduser()
                if wrp.is_file():
                    try:
                        wobj = json.loads(wrp.read_text(encoding="utf-8"))
                        if isinstance(wobj, dict) and wobj.get("inode_preserved") is True and wobj.get("ino_before") == wobj.get("ino_after"):
                            wp = str(Path(str(wobj.get("path") or "")).expanduser().resolve())
                            expected_by_path[wp] = int(wobj["ino_after"])
                    except Exception:
                        class_errors.append(f"invalid --write-receipt JSON: {write_receipt!r}")
                else:
                    class_errors.append(f"--write-receipt does not exist: {write_receipt!r}")

            bad_inodes: List[str] = []
            for tf in t_list:
                tp = Path(tf).expanduser()
                if not tp.is_file() or tp.is_symlink():
                    bad_inodes.append(f"{tf} (missing or symlink)")
                    continue
                st_t = tp.stat()
                if st_t.st_nlink != 1:
                    bad_inodes.append(f"{tf} (st_nlink={st_t.st_nlink} != 1)")
                    continue
                exp_ino = expected_by_path.get(str(tp.resolve()), single_ino)
                if exp_ino is None:
                    bad_inodes.append(f"{tf} (missing --before-inode or --write-receipt proving inode preservation)")
                elif st_t.st_ino != exp_ino:
                    bad_inodes.append(f"{tf} (inode changed: before={exp_ino} after={st_t.st_ino})")
            class_checks["inode_preserved"] = {"ok": not bad_inodes, "targets": t_list, "failed": bad_inodes}
            if bad_inodes:
                class_errors.append(f"docs_or_config inode preservation failed: {bad_inodes!r}")

        # ALWAYS run auto-detected triggers preserving EACH detected root AND any explicit --change-trigger (B-14)
        triggers_to_check: List[Tuple[str, Optional[str]]] = []
        seen_pairs: set[Tuple[str, str]] = set()
        if change_trigger:
            eff_pr = str(Path(project_root).expanduser().resolve()) if project_root else ""
            triggers_to_check.append((change_trigger, project_root))
            seen_pairs.add((change_trigger, eff_pr))
        cm_auto = _load_compiled_maps_for_vcr(home_dir)
        for auto_tid, auto_root in _auto_detect_triggers_for_targets(t_list, cm_auto):
            eff_root_str = str(auto_root.resolve())
            pair_key = (auto_tid, eff_root_str)
            if pair_key not in seen_pairs:
                triggers_to_check.append((auto_tid, str(auto_root)))
                seen_pairs.add(pair_key)
        if triggers_to_check:
            trig_results: List[Dict[str, Any]] = []
            for tid, proot in triggers_to_check:
                ct_ok, ct_msg = _validate_change_trigger(tid, project_root=proot, home_dir=home_dir)
                trig_results.append({"trigger": tid, "ok": ct_ok, "detail": ct_msg})
                if not ct_ok:
                    class_errors.append(ct_msg)
            class_checks["change_triggers"] = trig_results

    canonical_proofs: List[Dict[str, Any]] = []
    canonical_snapshots: Optional[Dict[str, bytes]] = None
    if canonical_document:
        if artifact_class != "docs_or_config" or receipt_schema != "v2":
            class_errors.append("--canonical-document requires --artifact-class docs_or_config and --receipt-schema v2")
        else:
            c_errs, canonical_proofs, canonical_snapshots = check_canonical_documents(
                list(target_files or []), write_receipts, expect_before_sha256, expect_after_sha256)
            class_checks["canonical_document"] = {"ok": not c_errs, "targets": canonical_proofs, "errors": c_errs}
            class_errors.extend(c_errs)
        # a canonical document is not repository code: the cwd's Git state is neither required nor evidence
        clean_tree = True

    missing = []
    if tests_required and not test:
        missing.append("pytest")
    if not bead:
        missing.append("bead_id")

    ok = tests_ok and bead_ok and clean_tree and not missing and not class_errors

    reason: Optional[str] = None
    if not ok:
        if class_errors:
            reason = "; ".join(class_errors)
        elif missing:
            reason = f"missing: {', '.join(missing)}"
        elif not git_ok and not canonical_document:
            reason = f"git repo check failed (status_rc={st_rc}, head_rc={hd_rc}: {(st_err or hd_err).strip()[:120]})"
        elif not clean_tree:
            reason = f"uncommitted_files present ({len(uncommitted)})"
        elif not tests_ok:
            if not structured_ok_flag:
                reason = (
                    f"test runner ({py.get('runner', 'test')}) structured test results missing, malformed, or inconsistent "
                    f"(exit={py.get('exit_code')})"
                )
            elif reported_failure:
                reason = (
                    f"test runner ({py.get('runner', 'test')}) reported failures={n_failed_val}, "
                    f"errors={n_errors_val}, unexpected_successes={n_xpassed_val} (exit={py.get('exit_code')})"
                )
            elif skip_violation:
                reason = (
                    f"test runner ({py.get('runner', 'test')}) skipped={n_skipped_val}, xfailed={n_xfailed_val} "
                    "(--require-zero-skips enforced)"
                )
            elif py.get("exit_code") == 0 and int(py.get("tests_executed") or 0) == 0:
                if n_skipped_val > 0 or n_xfailed_val > 0:
                    reason = (
                        f"test runner ({py.get('runner', 'test')}) exited 0 but executed 0 passing/xpassed tests "
                        f"(skipped={n_skipped_val}, xfailed={n_xfailed_val})"
                    )
                else:
                    reason = f"test runner ({py.get('runner', 'test')}) exited 0 but ran 0 tests"
            else:
                reason = f"test runner ({py.get('runner', 'test')}) failed (exit={py.get('exit_code')})"
        else:
            reason = f"bd show failed (exit={bd.get('exit_code')})"

    if ok:
        if confirmed_by_user and str(confirmed_by_user).strip():
            auth_state = "used"
        elif artifact_class == "cli_hook_or_service":
            auth_state = "live"
        elif artifact_class == "visual_svg_ui_or_pdf":
            auth_state = "reviewed"
        else:
            auth_state = "live" if not review_file else "reviewed"
    else:
        auth_state = "written"
    if canonical_document:
        # write + readback is what this route proves; stronger states need their own binding (not in this release)
        auth_state = "written"

    if receipt_schema not in ("v1", "v2"):
        raise ValueError("receipt_schema must be 'v1' or 'v2'")
    evidence_sha256 = ""
    if receipt_schema == "v1":  # default: unchanged R21/R22b digest semantics (review B9)
        # Compute deterministic artifact_sha256 across verified artifact inputs for Stage D compact receipt (INV-02 / INV-05)
        hasher = hashlib.sha256()
        hashed_inputs: List[str] = []
        for cand_p in (
            list(target_files or [])
            + ([live_receipt] if live_receipt else [])
            + list(rendered_visuals or [])
            + ([review_file] if review_file else [])
        ):
            if cand_p:
                cp = Path(str(cand_p)).expanduser()
                if cp.is_file():
                    hasher.update(cp.read_bytes())
                    hashed_inputs.append(str(cp.resolve()))
        if not hashed_inputs and hd_rc == 0 and head.strip():
            hasher.update(head.strip().encode("utf-8"))
            hashed_inputs.append(f"git:{head.strip()}")
        artifact_sha256 = hasher.hexdigest() if hashed_inputs else ""
    else:
        # Guard-C receipt v2: artifact_sha256 binds ONLY the artifact (target files, else git HEAD); evidence_sha256 binds
        # the evidence (live receipt, rendered visuals, review file) separately, so evidence cannot stand in for the artifact.
        if canonical_document:  # exactly the validated identities and bytes; target paths are not consulted again
            artifact_sha256, hashed_inputs = _v2_files_digest(
                [], [(p["path"], (canonical_snapshots or {})[p["path"]]) for p in canonical_proofs])
        else:
            artifact_sha256, hashed_inputs = _v2_files_digest(list(target_files or []))
        if not hashed_inputs and hd_rc == 0 and head.strip() and not canonical_document:
            artifact_sha256 = hashlib.sha256(("git:" + head.strip()).encode("utf-8")).hexdigest()
            hashed_inputs = [f"git:{head.strip()}"]
        # Receipt fields are recorded as given; Gate 2 (schema v2) decides what a claim needs (reviewer, observed result).
        evidence_bound: Optional[List[BoundRecord]] = (
            [(p["write_receipt"], (canonical_snapshots or {})[p["write_receipt"]]) for p in canonical_proofs]
            if canonical_document else None)
        evidence_sha256, evidence_inputs = v2_evidence_sha256(
            ([live_receipt] if live_receipt else []) + list(rendered_visuals or []) + ([review_file] if review_file else []),
            observed_result, reviewer_id, review_file, evidence_bound)
        # v2 records a state only when its evidence is present
        if auth_state in ("live", "used") and not str(observed_result or "").strip():
            auth_state = "reviewed" if (review_file and str(reviewer_id or "").strip()) else "written"
        if auth_state == "reviewed" and not str(reviewer_id or "").strip():
            auth_state = "written"

    compact_receipt_path_written: Optional[str] = None
    if ok and artifact_sha256:
        eff_home = home_dir or os.path.expanduser("~")
        log_dest = Path(
            compact_receipt_out
            or os.path.join(eff_home, ".local", "share", "tisa-agent-gateway", "receipts", "completion-receipts.jsonl")
        )
        try:
            if log_dest.is_symlink():
                raise OSError(f"refusing symlink receipt path {log_dest}")
            log_dest.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            if receipt_schema == "v1":
                compact_entry = {
                    "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "bead_id": bead or "",
                    "artifact_class": artifact_class or "general",
                    "artifact_sha256": artifact_sha256,
                    "authorized_state": auth_state,
                    "allowed_delivery_state": "verified",
                    "verifier_result": "PASS",
                    "review_file": str(review_file or ""),
                    "confirmed_by_user": str(confirmed_by_user or "").strip(),
                }
            else:
                compact_entry = {
                    "schema": "tisa-completion-receipt/2",
                    "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "host": socket.gethostname(),
                    "bead_id": bead or "",
                    "artifact_class": artifact_class or "general",
                    "artifact_sha256": artifact_sha256,
                    "artifact_inputs": hashed_inputs,
                    "evidence_sha256": evidence_sha256,
                    "evidence_blobs": v2_materialize_evidence(evidence_inputs, eff_home, evidence_bound),
                    "evidence_inputs": evidence_inputs,
                    "state": auth_state,
                    "authorized_state": auth_state,
                    "allowed_delivery_state": "verified",
                    "verifier_result": "PASS",
                    "reviewer_id": str(reviewer_id or "").strip(),
                    # v2 records the FULL revision so a claim may cite it at any length >= 7 (short claims still match)
                    "reviewed_sha": (_full_head() if (review_file and hd_rc == 0 and not canonical_document) else ""),
                    "observed_result": str(observed_result or "").strip(),
                    "artifact_label": " ".join(str(artifact_label or "").split())[:120],
                    **({"source_mode": "canonical_document", "canonical_targets": canonical_proofs}
                       if canonical_document else {}),
                    "review_file": str(review_file or ""),
                    "confirmed_by_user": str(confirmed_by_user or "").strip(),
                }
                compact_entry["receipt_id"] = hashlib.sha256(
                    json.dumps(compact_entry, sort_keys=True).encode("utf-8")).hexdigest()[:16]
            open_flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
            fd = os.open(str(log_dest), open_flags, 0o600)
            try:
                os.fchmod(fd, 0o600)
                st_rec = os.fstat(fd)
                if (st_rec.st_mode & 0o777) != 0o600:
                    raise OSError(f"receipt permissions {oct(st_rec.st_mode & 0o777)} != 0o600")
                os.write(fd, (json.dumps(compact_entry, sort_keys=True) + "\n").encode("utf-8"))
            finally:
                os.close(fd)
            compact_receipt_path_written = str(log_dest)
        except OSError as exc:
            compact_receipt_path_written = None
            ok = False
            auth_state = "not_verified"
            reason = (f"{reason}; " if reason else "") + f"compact receipt 0600 enforcement failed: {exc}"

    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "host": socket.gethostname(),
        "signed": False,
        "artifact_class": artifact_class,
        "artifact_sha256": artifact_sha256,
        "evidence_sha256": evidence_sha256,
        "receipt_schema": receipt_schema,
        "receipt_id": (compact_entry.get("receipt_id") if compact_receipt_path_written else None),
        "compact_receipt_path": compact_receipt_path_written,
        "git_ok": git_ok,
        "git_head": head.strip() if (hd_rc == 0 and not canonical_document) else "",
        "source_mode": "canonical_document" if canonical_document else "repository",
        "uncommitted_files": uncommitted,
        "pytest": py,
        "bead_readback": bd,
        "artifact_proof": class_checks,
        "authorized_state": auth_state,
        "allowed_delivery_state": "verified" if ok else "not_verified",
        "not_verified_because": reason,
    }


def _build_parser(*, add_help: bool = True) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, add_help=add_help)
    parser.add_argument("test_path", nargs="?", default=None, help="Test file/dir path (or '-' to skip)")
    parser.add_argument("bead_id", nargs="?", default=None, help="Bead ID (or '-' to skip)")
    parser.add_argument("--beads-dir", default=None, help="Explicit beads repo or .beads directory (auto-appends .beads)")
    parser.add_argument("--unittest", action="store_true", help="Force stdlib unittest runner")
    parser.add_argument("--artifact-class", choices=ARTIFACT_CLASSES, default=None, help="Artifact proof class from compiled-maps.json")
    parser.add_argument("--live-receipt", default=None, help="Path to real live E2E receipt (for cli_hook_or_service)")
    parser.add_argument("--review-file", default=None, help="Path to non-author 04 Reviews/*.md file with VERDICT: PASS")
    parser.add_argument("--rendered-visual", action="append", default=[], help="Path to rendered PNG/PDF visual (repeatable)")
    parser.add_argument("--governing-spec", default=None, help="Path to governing <room>/SPEC.md")
    parser.add_argument("--change-trigger", default=None, help="Change trigger ID from compiled-maps.json")
    parser.add_argument("--author-family", default=None, help="Author model family (to reject self-family review)")
    parser.add_argument("--target-file", action="append", default=[], help="Target doc/config file for inode check (repeatable)")
    parser.add_argument("--before-inode", action="append", default=[], help="Expected inode before write (<ino> or <path>=<ino>)")
    parser.add_argument("--write-receipt", action="append", default=[],
                        help="safe_unit4_write.py JSON receipt (inode proof; one per target with --canonical-document)")
    parser.add_argument("--canonical-document", action="store_true",
                        help="Non-Git canonical document route (docs_or_config + v2): verifies the safe-writer receipt, "
                             "current readback, backup and writer identity instead of the cwd Git state; caps at 'written'")
    parser.add_argument("--expect-before-sha256", action="append", default=[], help="<path>=<sha256> pin (canonical route)")
    parser.add_argument("--expect-after-sha256", action="append", default=[], help="<path>=<sha256> pin (canonical route)")
    parser.add_argument("--project-root", default=None, help="Project root for resolving relative change-trigger co-updates")
    parser.add_argument("--trusted-home", default=None, help="Optional isolated home directory for receipt storage")
    parser.add_argument("--require-zero-skips", action="store_true", help="Fail closed if the test runner skipped or xfailed >=1 test")
    parser.add_argument("--json-exit-zero", action="store_true", help="Return exit code 0 even when allowed_delivery_state != 'verified'")
    parser.add_argument("--confirmed-by-user", default=None, help="Named human user who confirmed using the artifact (for state 'used')")
    parser.add_argument("--receipt-schema", choices=("v1", "v2"), default="v1", help="Compact receipt schema (v2 = artifact/evidence split, state/host/reviewer binding; opt-in)")
    parser.add_argument("--reviewer-id", default=None, help="Non-author reviewer identity bound into receipt v2 (state 'reviewed')")
    parser.add_argument("--artifact-label", default=None,
                        help="v2: the artifact's name as claims will state it (Gate 2 binds a claim's subject to it)")
    parser.add_argument("--observed-result", default=None, help="Observed live/used result bound into receipt v2 (states 'live'/'used')")
    parser.add_argument("--compact-receipt-out", default=None, help="Optional explicit output path for Stage D compact receipt JSONL")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if "--help" in raw_args or "-h" in raw_args:
        _build_parser(add_help=True).parse_args(raw_args)
        return 0

    ns, _ = _build_parser(add_help=False).parse_known_args(raw_args)
    t_arg = None if ns.test_path in (None, "-") else ns.test_path
    b_arg = None if ns.bead_id in (None, "-") else ns.bead_id
    out = receipt(
        t_arg,
        b_arg,
        beads_dir=ns.beads_dir,
        force_unittest=ns.unittest,
        artifact_class=ns.artifact_class,
        live_receipt=ns.live_receipt,
        review_file=ns.review_file,
        rendered_visuals=ns.rendered_visual,
        governing_spec=ns.governing_spec,
        change_trigger=ns.change_trigger,
        author_family=ns.author_family,
        target_files=ns.target_file,
        before_inodes=ns.before_inode,
        write_receipt=ns.write_receipt,
        project_root=ns.project_root,
        home_dir=ns.trusted_home,
        require_zero_skips=ns.require_zero_skips,
        confirmed_by_user=ns.confirmed_by_user,
        compact_receipt_out=ns.compact_receipt_out,
        reviewer_id=ns.reviewer_id,
        observed_result=ns.observed_result,
        artifact_label=ns.artifact_label,
        receipt_schema=ns.receipt_schema,
        canonical_document=ns.canonical_document,
        expect_before_sha256=ns.expect_before_sha256,
        expect_after_sha256=ns.expect_after_sha256,
    )
    print(json.dumps(out, indent=2))
    if ns.json_exit_zero or out.get("allowed_delivery_state") == "verified":
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
