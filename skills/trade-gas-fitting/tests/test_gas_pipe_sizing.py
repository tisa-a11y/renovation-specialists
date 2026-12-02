import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from gas_pipe_btu_sizing_calc import size_gas_pipe

class TestGasPipeSizing(unittest.TestCase):
    def test_range_60ft_run(self):
        r = size_gas_pipe(55.0, 65000.0)
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["table_column_ft"], 60)
        self.assertEqual(r["selected_nominal_pipe_in"], "1/2")

    def test_trunk_120k_btu_80ft(self):
        r = size_gas_pipe(75.0, 120000.0)
        self.assertEqual(r["selected_nominal_pipe_in"], "3/4")

if __name__ == "__main__":
    unittest.main()
