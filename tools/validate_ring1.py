#!/usr/bin/env python3
"""Verify Ring-1 zero-PII / zero-project leakage, zero bytecode, suite path closure, and stdlib calculators."""
from __future__ import annotations
import ast
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GENERIC_LEAK_SUBSTRINGS = (
    "/" + "Users/",
    "/" + "Volumes/",
    "@" + "gmail.com",
    ".ts" + ".net",
    "drive.google.com/" + "file/d/",
    "docs.google.com/" + "document/d/",
    "app.todoist" + ".com",
    "$" + "20/hour",
    "20 " + "USD/hour",
)
RAW_DRIVE_ID_RE = re.compile(r"\b1[A-Za-z0-9_-]{25,52}\b")

TEXT_EXTS = {".md", ".py", ".json", ".yaml", ".yml", ".toml", ".txt", ".sh", ".svg", ".html", ".css", ".js"}

def _has_raw_cloud_id(txt: str) -> str | None:
    for m in RAW_DRIVE_ID_RE.finditer(txt):
        tok = m.group(0)
        if tok.count("-") <= 3 and any(c.isupper() for c in tok) and any(c.isdigit() for c in tok):
            return tok
    return None

def main() -> int:
    errors: list[str] = []
    scanned = 0
    for p in sorted(ROOT.rglob("*")):
        if ".git" in p.parts:
            continue
        if "__pycache__" in p.parts or p.suffix in (".pyc", ".pyo"):
            errors.append(f"Tracked/residual bytecode forbidden: {p.relative_to(ROOT)}")
            continue
        if not p.is_file():
            continue
        rel_str = str(p.relative_to(ROOT))
        if p.suffix.lower() not in TEXT_EXTS:
            continue
        raw_txt = p.read_text(encoding="utf-8")
        scanned += 1
        for sub_tok in GENERIC_LEAK_SUBSTRINGS:
            if sub_tok.lower() in raw_txt.lower():
                errors.append(f"Leak in {rel_str}: {sub_tok!r}")
        cid = _has_raw_cloud_id(raw_txt)
        if cid:
            errors.append(f"Cloud ID leak in {rel_str}: {cid!r}")
        if p.suffix == ".py":
            ast.parse(raw_txt, filename=rel_str)
        elif p.suffix == ".json":
            json.loads(raw_txt)

    # Verify every suite catalog reference resolves inside ROOT (including skill_ids, tests, and cli_example execution)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    seen_cli: set[str] = set()
    for sp in sorted((ROOT / "suites/catalog").glob("*.suite.json")):
        sdoc = json.loads(sp.read_text(encoding="utf-8"))
        if not (ROOT / "skills" / sdoc["general_skill_id"] / "SKILL.md").is_file():
            errors.append(f"Missing general_skill_id {sdoc['general_skill_id']}")
        for sub in sdoc["subspecializations"]:
            for sid in sub.get("skill_ids", []):
                if not (ROOT / "skills" / sid / "SKILL.md").is_file():
                    errors.append(f"Missing skill_id {sid} in {sp.name}")
            if not (ROOT / sub["research_pack"]).is_file():
                errors.append(f"Missing research_pack {sub['research_pack']}")
            for pb in sub["playbooks"]:
                if not (ROOT / pb).is_file():
                    errors.append(f"Missing playbook {pb}")
            for calc in sub["calculators"]:
                if not (ROOT / calc["script"]).is_file():
                    errors.append(f"Missing calculator {calc['script']}")
                if calc.get("tests") and not (ROOT / calc["tests"]).is_file():
                    errors.append(f"Missing calculator tests {calc['tests']}")
                cli = calc.get("cli_example", "")
                if cli and cli not in seen_cli:
                    seen_cli.add(cli)
                    argv = shlex.split(cli)
                    if argv and argv[0] in ("python3", "python"):
                        argv = [sys.executable, "-B"] + argv[1:]
                    rc = subprocess.run(argv, cwd=str(ROOT), env=env, capture_output=True, text=True)
                    if "--help" in argv:
                        if rc.returncode != 0:
                            errors.append(f"CLI --help failed ({cli}): {rc.stdout} {rc.stderr}")
                    else:
                        try:
                            parsed_out = json.loads(rc.stdout)
                            if rc.returncode not in (0, 1) or not isinstance(parsed_out, dict):
                                errors.append(f"CLI example unexpected exit {rc.returncode} ({cli}): {rc.stderr}")
                        except Exception:
                            errors.append(f"CLI example did not emit valid JSON ({cli}, rc={rc.returncode}): {rc.stdout} {rc.stderr}")

    # Run all bundled Ring-1 unit tests with -B (PYTHONDONTWRITEBYTECODE=1) so zero .pyc files are ever written!
    test_dirs = sorted({p.parent for p in (ROOT / "skills").rglob("test_*.py")})
    ran_suites = 0
    for td in test_dirs:
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(td), "-v"], env=env, capture_output=True, text=True)
        ran_suites += 1
        if r.returncode != 0:
            errors.append(f"Test failure in {td.relative_to(ROOT)}:\n{r.stdout}\n{r.stderr}")

    # Re-verify zero .pyc files exist even after running tests
    for p in ROOT.rglob("*"):
        if ".git" not in p.parts and ("__pycache__" in p.parts or p.suffix in (".pyc", ".pyo")):
            errors.append(f"Post-test bytecode created: {p.relative_to(ROOT)}")

    report = {
        "status": "PASS" if not errors else "FAIL",
        "files_scanned": scanned,
        "skills_count": len([d for d in (ROOT / "skills").iterdir() if d.is_dir()]),
        "test_suites_passed": ran_suites if not errors else 0,
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1

if __name__ == "__main__":
    raise SystemExit(main())
