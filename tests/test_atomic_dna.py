"""Regression tests for units, chain polarity and strand breaks in generated DNA."""

from collections import Counter
from math import atan2, degrees, dist
from pathlib import Path
import sys
import unittest

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills/molecular-blender/scripts")
)
from atomic_dna import coordinates


class DNA(unittest.TestCase):
    def test_b_dna_scale_and_chirality(self):
        model = coordinates("ACGTAC")
        xyz = {(a["strand"], a["bp"], a["name"]): a["xyz_nm"] for a in model["atoms"]}
        self.assertAlmostEqual(model["rise_nm"], 0.338, places=3)
        first, second = [xyz["A", i, "C1'"] for i in (0, 1)]
        angle = degrees(atan2(second[2], second[1]) - atan2(first[2], first[1]))
        self.assertAlmostEqual(angle % 360, 360 / 10.5, places=2)
        self.assertAlmostEqual(
            dist(xyz["A", 0, "O3'"], xyz["A", 1, "P"]), 0.16, delta=0.02
        )
        self.assertAlmostEqual(
            dist(xyz["A", 0, "N1"], xyz["B", 0, "N3"]), 0.30, delta=0.02
        )
        width = max(a["xyz_nm"][1] + a["radius_nm"] for a in model["atoms"]) - min(
            a["xyz_nm"][1] - a["radius_nm"] for a in model["atoms"]
        )
        self.assertTrue(1.8 < width < 2.6, width)

    def test_two_separate_receptors(self):
        seq = "T" * 16 + "TTG" * 5
        intact = coordinates(seq)
        nicked = coordinates(seq, 16)
        atoms = nicked["atoms"]
        residue = {(a["segment"], a["bp"]): a["base"] for a in atoms}
        self.assertEqual(
            Counter(segment for segment, idx in residue), {"A1": 16, "A2": 15, "B": 31}
        )
        self.assertEqual(
            "".join(residue["B", i] for i in reversed(range(31))), "CAA" * 5 + "A" * 16
        )
        xyz = {(a["segment"], a["bp"], a["name"]): a["xyz_nm"] for a in atoms}
        self.assertNotIn(("A2", 16, "P"), xyz)
        self.assertIn(("A1", 15, "O3'"), xyz)
        self.assertIn(("B", 16, "P"), xyz)
        self.assertLess(len(atoms), len(intact["atoms"]))
        anchor_distance = dist(xyz["A1", 0, "O5'"], xyz["A2", 16, "O5'"])
        self.assertAlmostEqual(anchor_distance, 5.62, delta=0.03)
        self.assertAlmostEqual(30 * nicked["rise_nm"], 10.14, delta=0.02)

    def test_reject_invalid_chemistry(self):
        for sequence, nick in [("NCT", None), ("T", None), ("AT", 2), ("AT", 0)]:
            with self.assertRaises(ValueError):
                coordinates(sequence, nick)
