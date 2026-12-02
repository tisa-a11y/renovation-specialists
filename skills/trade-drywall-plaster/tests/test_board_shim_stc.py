import unittest, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from board_shim_and_stc_assembly_calc import calc_plaster_tie_in_and_stc

class TestBoardShimStc(unittest.TestCase):
    def test_7_8_edwardian_plaster_with_half_inch_board(self):
        r = calc_plaster_tie_in_and_stc(0.875, 0.5, glancing_light_or_semigloss=True, resilient_channel_or_clips=True, cavity_mineral_wool=True, double_layer_5_8_type_x=True)
        self.assertAlmostEqual(r["required_stud_furring_shim_in"], 0.3125)
        self.assertEqual(r["recommended_ga214_finish_level"], 5)
        self.assertTrue(r["meets_cbc_1206_stc_50"])

if __name__ == "__main__":
    unittest.main()
