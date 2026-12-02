#!/usr/bin/env python3
"""Unit tests for the project real-site tile layout, caliber creep, and obstacle L-cut verifier."""
import pathlib
import sys
import unittest

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
from tile_layout_and_sliver_check import evaluate_vertical_layout, find_best_starter_offset  # noqa: E402


class TestTileLayoutAndSliverCheck(unittest.TestCase):
    def test_01_naive_full_tile_start_catches_top_sliver_from_caliber_creep(self) -> None:
        # 71.25" tub-to-top span with actual 2.94" tile + 0.0625" joint (3.0025" pitch):
        # Wait: if tile_h=2.95" + 0.125" joint = 3.075" pitch -> 23 * 3.075 = 70.725 -> 0.525" top sliver!
        res = evaluate_vertical_layout(span_in=71.25, tile_h_in=2.95, joint_in=0.125, starter_h_in=2.95)
        self.assertFalse(res["passes_all_sliver_gates"])
        self.assertLess(res["top_cut_in"], 1.0)
        self.assertTrue(any("Top cap cut" in w for w in res["warnings"]))

    def test_02_auto_optimizer_balances_project_context_helper(self) -> None:
        # the project Bathroom: 71.25" above 22" tub rim, window sill @ +21" (43" AFF), niche top @ +36" (58" AFF)
        best = find_best_starter_offset(
            span_in=71.25,
            tile_h_in=2.9375,
            joint_in=0.0625,
            obstacles_from_datum_in=[21.0, 36.0],
        )
        self.assertTrue(best["passes_all_sliver_gates"], f"Unexpected warnings: {best['warnings']}")
        self.assertGreaterEqual(best["starter_cut_in"], 1.46)
        self.assertGreaterEqual(best["top_cut_in"], 1.46)

    def test_03_detects_fragile_niche_l_cut_sliver(self) -> None:
        # Pitch = 3.00", starter = 3.00" -> joint at 15.03". Obstacle at 15.50" is 0.47" away (< 1.0" fragile L-cut!)
        res = evaluate_vertical_layout(
            span_in=72.0,
            tile_h_in=2.9375,
            joint_in=0.0625,
            starter_h_in=2.9375,
            obstacles_from_datum_in=[15.50],
        )
        self.assertFalse(res["passes_all_sliver_gates"])
        self.assertEqual(res["obstacle_checks"][0]["status"], "FRAGILE_L_SLIVER")

    def test_04_skill_files_contain_zero_dollar_zero_d04_and_zero_private_ids(self) -> None:
        skill_root = pathlib.Path(__file__).resolve().parent.parent
        for rel in ("SKILL.md", "references/field-limitations-and-crew-playbook.md"):
            txt = (skill_root / rel).read_text(encoding="utf-8")
            self.assertNotIn("$", txt, f"Dollar sign in {rel}")
            self.assertNotIn("SUBPANEL_MAIN", txt, f"Retired SUBPANEL_MAIN in {rel}")
            self.assertNotIn("DRIVE_FILE_ID", txt, f"Private ID in {rel}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
