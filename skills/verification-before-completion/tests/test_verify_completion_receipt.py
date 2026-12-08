#!/usr/bin/env python3
"""TDD unit tests for verify_completion_receipt.py (unittest fallback + --beads-dir + dirty-tree guard)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import verify_completion_receipt as vcr  # noqa: E402
assert Path(vcr.__file__).resolve() == (SCRIPT_DIR / "verify_completion_receipt.py").resolve(), vcr.__file__


class TestVerifyCompletionReceipt(unittest.TestCase):
    def test_01_falls_back_to_unittest_when_pytest_unavailable_and_honors_beads_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)

            tests_dir = repo / "tests"
            tests_dir.mkdir()
            (tests_dir / "__init__.py").write_text("", encoding="utf-8")
            tfile = tests_dir / "test_sample.py"
            tfile.write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertEqual(1 + 1, 2)\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            # Fake bd binary that requires BEADS_DIR to equal expected path
            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            beads_dir = Path(tmp) / "external-beads" / ".beads"
            beads_dir.mkdir(parents=True)
            fake_bd = bin_dir / "bd"
            fake_bd.write_text(
                f"#!/bin/sh\nif [ \"$BEADS_DIR\" = \"{beads_dir}\" ] && [ \"$1\" = \"show\" ] && [ \"$2\" = \"unit4-845\" ]; then\n"
                "  echo '✓ unit4-845 · Sample [CLOSED]'\n  exit 0\nfi\n"
                "echo 'Error: no beads database found' >&2\nexit 1\n",
                encoding="utf-8",
            )
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                rep = vcr.receipt(
                    test="tests/test_sample.py",
                    bead="unit4-845",
                    beads_dir=str(beads_dir),
                    force_unittest=True,
                    home_dir=str(Path(tmp) / "home"),
                )
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(rep["allowed_delivery_state"], "verified", rep)
            self.assertIsNone(rep["not_verified_because"])
            self.assertEqual(rep["bead_readback"]["exit_code"], 0)
            self.assertEqual(rep["uncommitted_files"], [])

    def test_02_refuses_verified_when_working_tree_dirty(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            tfile = repo / "test_ok.py"
            tfile.write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertTrue(True)\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)
            # Dirty untracked file
            (repo / "dirty.txt").write_text("uncommitted", encoding="utf-8")

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                rep = vcr.receipt(test="test_ok.py", bead="unit4-1", force_unittest=True, home_dir=str(Path(tmp) / "home"))
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(rep["allowed_delivery_state"], "not_verified", rep)
            self.assertIn("uncommitted", str(rep["not_verified_because"]))

    def test_03_all_skipped_unittest_suite_executes_zero_tests_and_refuses_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            tfile = repo / "test_all_skipped.py"
            tfile.write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    @unittest.skip('UNIT4_LIVE_HEALTH not set')\n"
                "    def test_live_a(self): self.fail('should skip')\n"
                "    @unittest.skip('UNIT4_SMB_CHECK not set')\n"
                "    def test_live_b(self): self.fail('should skip')\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                rep = vcr.receipt(test="test_all_skipped.py", bead="unit4-2", force_unittest=True, home_dir=str(Path(tmp) / "home"))
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(rep["pytest"]["tests_run"], 2, rep)
            self.assertEqual(rep["pytest"]["tests_skipped"], 2, rep)
            self.assertEqual(rep["pytest"]["tests_executed"], 0, rep)
            self.assertEqual(rep["allowed_delivery_state"], "not_verified", rep)
            self.assertIn("executed 0", str(rep["not_verified_because"]))

    def test_04_require_zero_skips_rejects_partial_skip_suite_and_cli_flag_roundtrips(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            tfile = repo / "test_partial_skip.py"
            tfile.write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_offline_ok(self): self.assertTrue(True)\n"
                "    @unittest.skip('UNIT4_LIVE_HEALTH not set')\n"
                "    def test_live_skipped(self): self.fail('should skip')\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                thome = str(Path(tmp) / "home")
                rep_default = vcr.receipt(test="test_partial_skip.py", bead="unit4-3", force_unittest=True, home_dir=thome)
                rep_strict = vcr.receipt(
                    test="test_partial_skip.py",
                    bead="unit4-3",
                    force_unittest=True,
                    require_zero_skips=True,
                    home_dir=thome,
                )
                cli_proc = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT_DIR / "verify_completion_receipt.py"),
                        "test_partial_skip.py",
                        "unit4-3",
                        "--unittest",
                        "--require-zero-skips",
                        "--trusted-home",
                        thome,
                    ],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                cli_json_zero = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT_DIR / "verify_completion_receipt.py"),
                        "test_partial_skip.py",
                        "unit4-3",
                        "--unittest",
                        "--require-zero-skips",
                        "--json-exit-zero",
                        "--trusted-home",
                        thome,
                    ],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(rep_default["allowed_delivery_state"], "verified", rep_default)
            self.assertEqual(rep_default["pytest"]["tests_executed"], 1)
            self.assertEqual(rep_default["pytest"]["tests_skipped"], 1)

            self.assertEqual(rep_strict["allowed_delivery_state"], "not_verified", rep_strict)
            self.assertIn("--require-zero-skips", str(rep_strict["not_verified_because"]))

            # CLI MUST return non-zero when not_verified so `set -euo pipefail` stops!
            self.assertNotEqual(cli_proc.returncode, 0, cli_proc.stdout)
            cli_rep = json.loads(cli_proc.stdout)
            self.assertEqual(cli_rep["allowed_delivery_state"], "not_verified", cli_rep)
            self.assertEqual(cli_rep["pytest"]["tests_skipped"], 1)
            # Explicit --json-exit-zero opt-in returns 0 for JSON scrapers
            self.assertEqual(cli_json_zero.returncode, 0, cli_json_zero.stderr)
            self.assertEqual(json.loads(cli_json_zero.stdout)["allowed_delivery_state"], "not_verified")

    def test_05_extract_test_counts_handles_pytest_passed_skipped_xfail_and_xpass(self):
        total, executed, skipped = vcr._extract_test_counts("10 passed, 8 skipped in 0.42s", "pytest")
        self.assertEqual((total, executed, skipped), (18, 10, 8))
        total0, exec0, skip0 = vcr._extract_test_counts("8 skipped in 0.12s", "pytest")
        self.assertEqual((total0, exec0, skip0), (8, 0, 8))

        # Pytest xfail / xpass explicit accounting & noise resistance (Codex R1 Finding 1 & 5)
        d_xfail_only = vcr._extract_test_counts_detailed("======= 1 xfailed in 0.05s =======", "pytest")
        self.assertEqual(
            (d_xfail_only["tests_run"], d_xfail_only["tests_executed"], d_xfail_only["tests_skipped"], d_xfail_only["tests_xfailed"], d_xfail_only["tests_xpassed"]),
            (1, 0, 0, 1, 0),
        )
        d_xpass_only = vcr._extract_test_counts_detailed("======= 1 xpassed in 0.05s =======", "pytest")
        self.assertEqual(
            (d_xpass_only["tests_run"], d_xpass_only["tests_executed"], d_xpass_only["tests_skipped"], d_xpass_only["tests_xfailed"], d_xpass_only["tests_xpassed"]),
            (1, 1, 0, 0, 1),
        )
        d_mix = vcr._extract_test_counts_detailed("1 passed, 1 xfailed, 2 skipped in 0.09s", "pytest")
        self.assertEqual(
            (d_mix["tests_run"], d_mix["tests_executed"], d_mix["tests_skipped"], d_mix["tests_xfailed"], d_mix["tests_xpassed"]),
            (4, 1, 2, 1, 0),
        )
        # Incidental stdout before final pytest summary MUST NOT spoof counts
        noisy_pytest = "configuration: 10 passed, 0 skipped in 0.01s\n======= 2 skipped in 0.03s =======\n"
        self.assertEqual(vcr._extract_test_counts(noisy_pytest, "pytest"), (2, 0, 2))

    def test_06_incidental_stdout_and_stderr_noise_cannot_spoof_all_skipped_unittest_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            tfile = repo / "test_spoof_noise.py"
            tfile.write_text(
                "import sys, unittest\n"
                "print('configuration: skipped=0')\n"
                "print('Ran 99 tests in 0.001s\\n\\nOK')\n"
                "sys.stderr.write('early stderr: skipped=0\\n')\n"
                "class T(unittest.TestCase):\n"
                "    @unittest.skip('skip reason mentioning skipped=0 and Ran 5 tests in 0.1s')\n"
                "    def test_only_skipped(self):\n"
                "        self.fail('should be skipped')\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                thome6 = str(Path(tmp) / "home")
                rep = vcr.receipt(test="test_spoof_noise.py", bead="unit4-6", force_unittest=True, home_dir=thome6)
                cli_proc = subprocess.run(
                    [sys.executable, str(SCRIPT_DIR / "verify_completion_receipt.py"), "test_spoof_noise.py", "unit4-6", "--unittest", "--trusted-home", thome6],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(rep["pytest"]["tests_run"], 1, rep)
            self.assertEqual(rep["pytest"]["tests_skipped"], 1, rep)
            self.assertEqual(rep["pytest"]["tests_executed"], 0, rep)
            self.assertEqual(rep["allowed_delivery_state"], "not_verified", rep)
            self.assertNotEqual(cli_proc.returncode, 0, cli_proc.stdout)

    def test_07_fake_pytest_runner_xfail_and_xpass_policy_in_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            tfile = repo / "test_xfail.py"
            tfile.write_text("def test_stub(): pass\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            # Exercise receipt() against simulated pytest outputs via unittest.mock.patch on _has_pytest & sh
            from unittest import mock

            def _make_sh(pytest_stdout: str, junit_xml_body: str):
                def _fake_sh(cmd, env=None):
                    if cmd[:2] == ["git", "status"]:
                        return 0, "", ""
                    if cmd[:2] == ["git", "rev-parse"]:
                        return 0, "abc1234\n", ""
                    if cmd[0] == "bd":
                        return 0, "✓ unit4-7 ok\n", ""
                    for arg in cmd:
                        if isinstance(arg, str) and arg.startswith("--junitxml="):
                            Path(arg.split("=", 1)[1]).write_text(junit_xml_body, encoding="utf-8")
                    return 0, pytest_stdout, ""
                return _fake_sh

            xml_xf_only = '<testsuites><testsuite tests="1" failures="0" errors="0"><testcase><skipped type="pytest.xfail"/></testcase></testsuite></testsuites>'
            xml_xp_only = '<testsuites><testsuite tests="1" failures="0" errors="0"><testcase/></testsuite></testsuites>'
            xml_mix = '<testsuites><testsuite tests="2" failures="0" errors="0"><testcase/><testcase><skipped type="pytest.xfail"/></testcase></testsuite></testsuites>'

            thome7 = str(Path(tmp) / "home")
            with mock.patch.object(vcr, "_has_pytest", return_value=True):
                with mock.patch.object(vcr, "sh", side_effect=_make_sh("======= 1 xfailed in 0.04s =======\n", xml_xf_only)):
                    r_xf_only = vcr.receipt(test="test_xfail.py", bead="unit4-7", force_unittest=False, home_dir=thome7)
                with mock.patch.object(vcr, "sh", side_effect=_make_sh("======= 1 xpassed in 0.04s =======\n", xml_xp_only)):
                    r_xp_only = vcr.receipt(test="test_xfail.py", bead="unit4-7", force_unittest=False, home_dir=thome7)
                with mock.patch.object(vcr, "sh", side_effect=_make_sh("======= 1 passed, 1 xfailed in 0.04s =======\n", xml_mix)):
                    r_mix_def = vcr.receipt(test="test_xfail.py", bead="unit4-7", force_unittest=False, home_dir=thome7)
                    r_mix_strict = vcr.receipt(test="test_xfail.py", bead="unit4-7", force_unittest=False, require_zero_skips=True, home_dir=thome7)

            # xfail-only may be xfail(run=False) -> executed=0 -> not_verified
            self.assertEqual(r_xf_only["allowed_delivery_state"], "not_verified", r_xf_only)
            self.assertEqual(r_xf_only["pytest"]["tests_run"], 1)
            self.assertEqual(r_xf_only["pytest"]["tests_xfailed"], 1)
            # xpass-only executed and exited 0 -> verified in default mode
            self.assertEqual(r_xp_only["allowed_delivery_state"], "verified", r_xp_only)
            self.assertEqual(r_xp_only["pytest"]["tests_executed"], 1)
            self.assertEqual(r_xp_only["pytest"]["tests_xpassed"], 1)
            # pass + xfail -> verified in default mode (total=2), rejected under --require-zero-skips
            self.assertEqual(r_mix_def["allowed_delivery_state"], "verified", r_mix_def)
            self.assertEqual(r_mix_def["pytest"]["tests_run"], 2)
            self.assertEqual(r_mix_strict["allowed_delivery_state"], "not_verified", r_mix_strict)

    def test_08_fails_closed_when_structured_results_missing_or_malformed(self):
        """Premature load_tests sys.exit(0) or missing/malformed structured files MUST fail closed (Codex R3 F1)."""
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)

            early_file = repo / "test_early_exit.py"
            early_file.write_text(
                "import sys\n"
                "def load_tests(loader, tests, pattern):\n"
                "    print('Ran 99 tests in 0.001s\\n\\nOK')\n"
                "    sys.stderr.write('Ran 99 tests in 0.001s\\n\\nOK\\n')\n"
                "    sys.exit(0)\n",
                encoding="utf-8",
            )
            good_file = repo / "test_good_control.py"
            good_file.write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_real(self): self.assertEqual(2 * 3, 6)\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                thome8 = str(Path(tmp) / "home")
                rep_early = vcr.receipt(test="test_early_exit.py", bead="unit4-8", force_unittest=True, require_zero_skips=True, home_dir=thome8)
                cli_early = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT_DIR / "verify_completion_receipt.py"),
                        "test_early_exit.py",
                        "unit4-8",
                        "--unittest",
                        "--require-zero-skips",
                        "--trusted-home",
                        thome8,
                    ],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                rep_ctrl = vcr.receipt(test="test_good_control.py", bead="unit4-8", force_unittest=True, require_zero_skips=True, home_dir=thome8)

                # Missing / malformed pytest JUnit XML even with passing terminal stdout MUST fail closed
                def _sh_no_xml(cmd, env=None):
                    if cmd[:2] == ["git", "status"]:
                        return 0, "", ""
                    if cmd[:2] == ["git", "rev-parse"]:
                        return 0, "abc1234\n", ""
                    if cmd[0] == "bd":
                        return 0, "✓ ok\n", ""
                    return 0, "======= 5 passed in 0.01s =======\n", ""

                def _sh_corrupt_xml(cmd, env=None):
                    if cmd[:2] == ["git", "status"]:
                        return 0, "", ""
                    if cmd[:2] == ["git", "rev-parse"]:
                        return 0, "abc1234\n", ""
                    if cmd[0] == "bd":
                        return 0, "✓ ok\n", ""
                    for arg in cmd:
                        if isinstance(arg, str) and arg.startswith("--junitxml="):
                            Path(arg.split("=", 1)[1]).write_text("<broken-xml", encoding="utf-8")
                    return 0, "======= 5 passed in 0.01s =======\n", ""

                with mock.patch.object(vcr, "_has_pytest", return_value=True):
                    with mock.patch.object(vcr, "sh", side_effect=_sh_no_xml):
                        rep_no_xml = vcr.receipt(test="test_good_control.py", bead="unit4-8", force_unittest=False, home_dir=thome8)
                    with mock.patch.object(vcr, "sh", side_effect=_sh_corrupt_xml):
                        rep_bad_xml = vcr.receipt(test="test_good_control.py", bead="unit4-8", force_unittest=False, home_dir=thome8)
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertFalse(rep_early["pytest"]["structured_ok"], rep_early)
            self.assertEqual(rep_early["pytest"]["tests_executed"], 0, rep_early)
            self.assertEqual(rep_early["allowed_delivery_state"], "not_verified", rep_early)
            self.assertIn("structured", str(rep_early["not_verified_because"]), rep_early)
            self.assertNotEqual(cli_early.returncode, 0, cli_early.stdout)

            self.assertFalse(rep_no_xml["pytest"]["structured_ok"], rep_no_xml)
            self.assertEqual(rep_no_xml["allowed_delivery_state"], "not_verified", rep_no_xml)
            self.assertFalse(rep_bad_xml["pytest"]["structured_ok"], rep_bad_xml)
            self.assertEqual(rep_bad_xml["allowed_delivery_state"], "not_verified", rep_bad_xml)

            self.assertTrue(rep_ctrl["pytest"]["structured_ok"], rep_ctrl)
            self.assertEqual(rep_ctrl["pytest"]["tests_executed"], 1, rep_ctrl)
            self.assertEqual(rep_ctrl["allowed_delivery_state"], "verified", rep_ctrl)

    def test_09_rejects_inconsistent_counters_and_exit_zero_masked_failures_across_all_consumers(self):
        """Codex R4 F1 & F2: inconsistent JUnit/unittest counts AND real failures masked by exit 0 MUST fail closed."""
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)

            # Real 1-pass + 1-fail unittest suite with atexit os._exit(0) override (Codex R4 Blocking 2 exact reproducer)
            (repo / "test_exit_override_fail.py").write_text(
                "import atexit, os, unittest\n"
                "atexit.register(lambda: os._exit(0))\n"
                "class T(unittest.TestCase):\n"
                "    def test_pass(self): self.assertEqual(1, 1)\n"
                "    def test_fail(self): self.assertEqual(1, 2)\n",
                encoding="utf-8",
            )
            # Real 1-pass + 1-unexpectedSuccess unittest suite with atexit os._exit(0) override
            (repo / "test_exit_override_xpass.py").write_text(
                "import atexit, os, unittest\n"
                "atexit.register(lambda: os._exit(0))\n"
                "class T(unittest.TestCase):\n"
                "    def test_pass(self): self.assertEqual(1, 1)\n"
                "    @unittest.expectedFailure\n"
                "    def test_unexpected_pass(self): self.assertEqual(2, 2)\n",
                encoding="utf-8",
            )
            (repo / "test_ok_ctrl.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertTrue(True)\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)

                thome9 = str(Path(tmp) / "home")
                # 1. Real unittest failure + atexit os._exit(0) -> runner_exit=0, structured_ok=True, tests_failed=1 -> not_verified & CLI exit 2!
                rep_override = vcr.receipt(test="test_exit_override_fail.py", bead="unit4-9", force_unittest=True, require_zero_skips=True, home_dir=thome9)
                cli_override = subprocess.run(
                    [sys.executable, "-B", str(SCRIPT_DIR / "verify_completion_receipt.py"), "test_exit_override_fail.py", "unit4-9", "--unittest", "--require-zero-skips", "--trusted-home", thome9],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}", "PYTHONDONTWRITEBYTECODE": "1"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                rep_xpass_ut = vcr.receipt(test="test_exit_override_xpass.py", bead="unit4-9", force_unittest=True, home_dir=thome9)

                # 2. Malformed / inconsistent unittest JSON payloads through _parse_unittest_stats_file AND receipt()
                base_valid = {"tests_run": 1, "tests_skipped": 0, "tests_xfailed": 0, "tests_xpassed": 0, "tests_failed": 0, "tests_errors": 0}
                bad_json_payloads = {
                    "wrong_shape": "[]",
                    "missing_fields": '{"tests_run": 1}',
                    "extra_fields": json.dumps({**base_valid, "extra": 1}),
                    "boolean_count": json.dumps({**base_valid, "tests_run": True}),
                    "negative_count": json.dumps({**base_valid, "tests_skipped": -1}),
                    "impossible_xpass": json.dumps({**base_valid, "tests_xpassed": 99}),
                    "impossible_failure": json.dumps({**base_valid, "tests_failed": 99}),
                    "impossible_error": json.dumps({**base_valid, "tests_errors": 99}),
                }
                for label, raw_json in bad_json_payloads.items():
                    with self.subTest(unittest_json=label):
                        def _sh_inject_stats(cmd, env=None, _payload=raw_json):
                            if cmd[:2] == ["git", "status"]:
                                return 0, "", ""
                            if cmd[:2] == ["git", "rev-parse"]:
                                return 0, "abc1234\n", ""
                            if cmd[0] == "bd":
                                return 0, "✓ ok\n", ""
                            Path(cmd[-1]).write_text(_payload, encoding="utf-8")
                            return 0, "", "Ran 99 tests in 0.001s\n\nOK\n"
                        with mock.patch.object(vcr, "sh", side_effect=_sh_inject_stats):
                            r_bad = vcr.receipt(test="test_ok_ctrl.py", bead="unit4-9", force_unittest=True, require_zero_skips=True, home_dir=thome9)
                        self.assertFalse(r_bad["pytest"]["structured_ok"], (label, r_bad))
                        self.assertEqual(r_bad["allowed_delivery_state"], "not_verified", (label, r_bad))

                # 3. Malformed / inconsistent JUnit XML payloads + exit-0 masked JUnit failure/error
                bad_xml_payloads = {
                    "wrong_root": ("<garbage/>", False),
                    "bad_integer": ('<testsuites><testsuite tests="oops"/></testsuites>', False),
                    "missing_testcases": ('<testsuites><testsuite tests="99" failures="0" errors="0"/></testsuites>', False),
                    "mismatched_case_count": ('<testsuites><testsuite tests="99" failures="0" errors="0"><testcase/></testsuite></testsuites>', False),
                    "unreported_failure": ('<testsuites><testsuite tests="1" failures="0" errors="0"><testcase><failure>boom</failure></testcase></testsuite></testsuites>', False),
                    "unreported_error": ('<testsuites><testsuite tests="1" failures="0" errors="0"><testcase><error>boom</error></testcase></testsuite></testsuites>', False),
                    "mismatched_skipped_attr": ('<testsuites><testsuite tests="1" failures="0" errors="0" skipped="0"><testcase><skipped/></testcase></testsuite></testsuites>', False),
                    "reported_failure_exit0": ('<testsuites><testsuite tests="2" failures="1" errors="0"><testcase/><testcase><failure>boom</failure></testcase></testsuite></testsuites>', True),
                    "reported_error_exit0": ('<testsuites><testsuite tests="2" failures="0" errors="1"><testcase/><testcase><error>boom</error></testcase></testsuite></testsuites>', True),
                }
                for label, (xml_str, expect_structured_ok) in bad_xml_payloads.items():
                    with self.subTest(junit_xml=label):
                        def _sh_inject_xml(cmd, env=None, _xml=xml_str):
                            if cmd[:2] == ["git", "status"]:
                                return 0, "", ""
                            if cmd[:2] == ["git", "rev-parse"]:
                                return 0, "abc1234\n", ""
                            if cmd[0] == "bd":
                                return 0, "✓ ok\n", ""
                            for arg in cmd:
                                if isinstance(arg, str) and arg.startswith("--junitxml="):
                                    Path(arg.split("=", 1)[1]).write_text(_xml, encoding="utf-8")
                            return 0, "======= 99 passed in 0.01s =======\n", ""
                        with mock.patch.object(vcr, "_has_pytest", return_value=True):
                            with mock.patch.object(vcr, "sh", side_effect=_sh_inject_xml):
                                r_xml = vcr.receipt(test="test_ok_ctrl.py", bead="unit4-9", force_unittest=False, require_zero_skips=True, home_dir=thome9)
                        self.assertEqual(r_xml["pytest"]["structured_ok"], expect_structured_ok, (label, r_xml))
                        self.assertEqual(r_xml["allowed_delivery_state"], "not_verified", (label, r_xml))

                # 4. Shared text-summary helper _extract_test_counts_detailed also preserves tests_failed/tests_errors and rejects contradictory footers
                d_ut_contradict = vcr._extract_test_counts_detailed("", "unittest", stderr="Ran 1 test in 0.001s\n\nFAILED (failures=99)\n")
                self.assertEqual(d_ut_contradict["tests_executed"], 0)
                d_ut_ok_with_fail = vcr._extract_test_counts_detailed("", "unittest", stderr="Ran 2 tests in 0.001s\n\nOK (failures=1)\n")
                self.assertEqual(d_ut_ok_with_fail["tests_executed"], 0)
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(rep_override["pytest"]["exit_code"], 0, rep_override)
            self.assertTrue(rep_override["pytest"]["structured_ok"], rep_override)
            self.assertEqual(rep_override["pytest"]["tests_failed"], 1, rep_override)
            self.assertEqual(rep_override["allowed_delivery_state"], "not_verified", rep_override)
            self.assertIn("failures=1", str(rep_override["not_verified_because"]), rep_override)
            self.assertEqual(cli_override.returncode, 2, cli_override.stdout)

            self.assertEqual(rep_xpass_ut["pytest"]["exit_code"], 0, rep_xpass_ut)
            self.assertEqual(rep_xpass_ut["pytest"]["tests_xpassed"], 1, rep_xpass_ut)
            self.assertEqual(rep_xpass_ut["allowed_delivery_state"], "not_verified", rep_xpass_ut)

    def test_10_combined_compact_receipt_0600_confirmed_by_user_and_cli_trusted_home(self):
        """Combined unit4-bjp + unit4-f03 contract: structured zero-skip runner + 0600 compact receipt + confirmed_by_user + CLI exit codes."""
        with tempfile.TemporaryDirectory() as tmp:
            thome = Path(tmp) / "home"
            thome.mkdir()
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            (repo / "test_ok.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertEqual(3 + 4, 7)\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            fake_bd = bin_dir / "bd"
            fake_bd.write_text("#!/bin/sh\necho '✓ ok'\nexit 0\n", encoding="utf-8")
            fake_bd.chmod(0o755)

            existing_0644 = thome / "preexisting_0644.jsonl"
            existing_0644.write_text("", encoding="utf-8")
            os.chmod(existing_0644, 0o644)
            sym_target = thome / "real_target.jsonl"
            sym_target.write_text("", encoding="utf-8")
            sym_out = thome / "symlink_out.jsonl"
            sym_out.symlink_to(sym_target)

            old_path = os.environ.get("PATH", "")
            old_cwd = os.getcwd()
            try:
                os.environ["PATH"] = f"{bin_dir}:{old_path}"
                os.chdir(repo)
                cli_ok = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(SCRIPT_DIR / "verify_completion_receipt.py"),
                        "test_ok.py",
                        "unit4-10",
                        "--unittest",
                        "--require-zero-skips",
                        "--confirmed-by-user",
                        "Tisa",
                        "--trusted-home",
                        str(thome),
                        "--compact-receipt-out",
                        str(existing_0644),
                    ],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}", "PYTHONDONTWRITEBYTECODE": "1"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                cli_sym_fail = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(SCRIPT_DIR / "verify_completion_receipt.py"),
                        "test_ok.py",
                        "unit4-10",
                        "--unittest",
                        "--require-zero-skips",
                        "--trusted-home",
                        str(thome),
                        "--compact-receipt-out",
                        str(sym_out),
                    ],
                    cwd=repo,
                    env={**os.environ, "PATH": f"{bin_dir}:{old_path}", "PYTHONDONTWRITEBYTECODE": "1"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
            finally:
                os.chdir(old_cwd)
                os.environ["PATH"] = old_path

            self.assertEqual(cli_ok.returncode, 0, cli_ok.stderr)
            out_ok = json.loads(cli_ok.stdout)
            self.assertEqual(out_ok["allowed_delivery_state"], "verified", out_ok)
            self.assertEqual(out_ok["authorized_state"], "used", out_ok)
            self.assertTrue(out_ok["pytest"]["structured_ok"], out_ok)
            self.assertEqual(out_ok["pytest"]["tests_executed"], 1, out_ok)
            self.assertEqual(len(out_ok["artifact_sha256"]), 64, out_ok)
            self.assertEqual(existing_0644.stat().st_mode & 0o777, 0o600)
            lines = [json.loads(ln) for ln in existing_0644.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0]["confirmed_by_user"], "Tisa")
            self.assertEqual(lines[0]["authorized_state"], "used")

            self.assertEqual(cli_sym_fail.returncode, 2, cli_sym_fail.stdout)
            out_sym = json.loads(cli_sym_fail.stdout)
            self.assertEqual(out_sym["allowed_delivery_state"], "not_verified", out_sym)
            self.assertIn("0600", str(out_sym["not_verified_because"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
