# -*- coding: utf-8 -*-
"""Ragged-input regression tests for the 2026-12-25 strict-zip tech-debt batch.

The statistical helpers below historically paired series with plain zip(),
which silently truncates on unequal lengths — a misalignment would produce
plausible-but-wrong numbers instead of an error. The batch converted every
length-invariant zip() to strict=True; these tests pin that a ragged input
now raises ValueError instead of returning a number.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sanhw1"))

import diachronic_rxx  # noqa: E402
from jaccard_residuals import partial_spearman, pearson  # noqa: E402


class TestStrictZipInvariants(unittest.TestCase):
    def test_pearson_ragged_raises(self):
        with self.assertRaises(ValueError):
            pearson([1.0, 2.0, 3.0], [1.0, 2.0])

    def test_partial_spearman_ragged_raises(self):
        with self.assertRaises(ValueError):
            partial_spearman([1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 2.0])

    def test_diachronic_pearson_r_ragged_raises(self):
        with self.assertRaises(ValueError):
            diachronic_rxx.pearson_r([1.0, 2.0, 3.0], [1.0, 2.0])

    def test_equal_length_still_works(self):
        # equal-length inputs are unaffected by the strict= conversion
        self.assertAlmostEqual(diachronic_rxx.pearson_r([1.0, 2.0, 3.0],
                                                       [2.0, 4.0, 6.0]), 1.0)


if __name__ == "__main__":
    unittest.main()
