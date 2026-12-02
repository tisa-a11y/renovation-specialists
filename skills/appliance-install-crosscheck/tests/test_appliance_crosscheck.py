import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "appliance_clearance_crosscheck.py"


class TestApplianceCrosscheck(unittest.TestCase):
    def test_stacked_laundry_preset_pass(self) -> None:
        proc = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "--model", "STACKED-LAUNDRY-27",
                "--width", "36.3125", "--height", "96", "--depth", "82.625",
                "--door-swing-clear", "60", "--json",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "PASS")

    def test_range_preset_width_pinch_detected(self) -> None:
        proc = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "--model", "RANGE-30",
                "--width", "29.5", "--height", "36.0", "--depth", "25.0", "--json",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
