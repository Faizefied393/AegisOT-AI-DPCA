import unittest

import numpy as np
import pandas as pd

from aegisot.detection import Detector, calibrate, normalize
from aegisot.physics import physics_scores, validate
from aegisot.simulator import generate
from benchmarks.evaluate import episodes, metrics


class Core(unittest.TestCase):
    def test_size(self):
        self.assertEqual(len(generate(100)), 100)

    def test_normal(self):
        self.assertEqual(generate(100).label.sum(), 0)

    def test_fault(self):
        self.assertEqual(generate(100, fault=True).label.sum(), 25)

    def test_reproduce(self):
        pd.testing.assert_frame_equal(generate(100), generate(100))

    def test_bad_size(self):
        with self.assertRaises(ValueError):
            generate(0)

    def test_balanced(self):
        df = pd.DataFrame(
            {"volume_l": [500.0] * 100, "inflow_lpm": [20.0] * 100, "outflow_lpm": [20.0] * 100}
        )
        self.assertEqual(physics_scores(df).dropna().max(), 0)

    def test_warmup(self):
        self.assertTrue(physics_scores(generate(100)).iloc[:60].isna().all())

    def test_offset(self):
        self.assertGreater(physics_scores(generate(360, fault=True)).max(), 20)

    def test_missing(self):
        df = generate(100)
        df.loc[10, "volume_l"] = np.nan
        with self.assertRaises(ValueError):
            validate(df)

    def test_gap(self):
        with self.assertRaises(ValueError):
            validate(generate(100).drop(index=10))

    def test_bad_window(self):
        with self.assertRaises(ValueError):
            physics_scores(generate(100), 0)

    def test_label_leak(self):
        with self.assertRaises(ValueError):
            Detector(lags=3).fit(generate(100, fault=True))

    def test_scores(self):
        model = Detector(lags=3).fit(generate(200))
        scores = model.scores(generate(200, seed=1))
        self.assertTrue(all(len(s) == 140 and np.isfinite(s).all() for s in scores.values()))
        self.assertEqual(len(normalize(scores, calibrate(scores))["hybrid"]), 140)

    def test_episodes(self):
        self.assertEqual(episodes([0, 1, 1, 0, 1]), 2)

    def test_metrics(self):
        self.assertEqual(metrics(np.array([0, 1, 1, 0]), np.array([0, 2, 2, 0]), 1)["f1"], 1)


if __name__ == "__main__":
    unittest.main()
