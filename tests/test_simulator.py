import unittest
import pandas as pd
from aegisot.simulator import generate

class Foundation(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(generate(100).label.sum(), 0)
    def test_fault(self):
        self.assertEqual(generate(100, fault=True).label.sum(), 25)
    def test_reproducible(self):
        pd.testing.assert_frame_equal(generate(100), generate(100))
    def test_invalid_samples(self):
        with self.assertRaises(ValueError):
            generate(0)
