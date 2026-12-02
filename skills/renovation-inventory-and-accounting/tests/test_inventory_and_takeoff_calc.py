import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
SCRIPT = SCRIPTS_DIR / "inventory_and_takeoff_calc.py"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from renovation_accounting import format_and_validate_payment_memo  # noqa: E402


class TestInventoryAndTakeoffCalc(unittest.TestCase):
    def test_cli_help_runs_cleanly(self) -> None:
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), "--help"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("usage", proc.stdout.lower())

    def test_validate_memo_full_payee_in_memory(self) -> None:
        data = format_and_validate_payment_memo(
            payee="Alex Rivera",
            service_period="Nov 14-16, 2026",
            work_description="Rough framing and blocking",
            property_splits=[{"property_address": "100 Example Ave Unit 1", "hours": 12, "amount": "480.00"}],
        )
        self.assertTrue(data["ready_to_send"])
        self.assertEqual(data["official_sheet_title"], "Alex Rivera Timesheet")


if __name__ == "__main__":
    unittest.main()
