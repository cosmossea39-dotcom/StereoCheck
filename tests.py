"""Basic regression tests for StereoCheck's RDKit-backed analysis."""
import unittest
from stereocheck import StereoCheck


class StereoCheckTests(unittest.TestCase):
    def configurations(self, smiles):
        result = StereoCheck(smiles)
        return [center["Configuration"] for center in result["Chiral centers"]]

    def test_single_center_s(self):
        self.assertEqual(self.configurations("N[C@@](C)(O)Cl"), ["S"])

    def test_mirror_center_r(self):
        self.assertEqual(self.configurations("N[C@](C)(O)Cl"), ["R"])

    def test_multiple_centers(self):
        self.assertEqual(
            self.configurations("N[C@@H](C)[C@H](O)C(=O)O"),
            ["S", "S"]
        )

    def test_unspecified_centers(self):
        self.assertEqual(
            self.configurations("NC(C)C(O)C(=O)O"),
            ["?", "?"]
        )

    def test_no_chiral_centers(self):
        self.assertEqual(self.configurations("CCO"), [])

    def test_invalid_smiles(self):
        with self.assertRaises(ValueError):
            StereoCheck("N[C@@](C)(O")


if __name__ == "__main__":
    unittest.main(verbosity=2)
