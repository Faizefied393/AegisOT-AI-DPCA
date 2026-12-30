import unittest

import numpy as np

from aegisot.detection import Detector
from aegisot.dpca import LaggedPCA, lag_matrix
from aegisot.physics import FEATURES
from aegisot.simulator import generate


class DynamicPCA(unittest.TestCase):
    def test_lag_order(self):
        x = np.array([[1, 10], [2, 20], [3, 30], [4, 40]])
        np.testing.assert_array_equal(
            lag_matrix(x, 2), [[3, 30, 2, 20, 1, 10], [4, 40, 3, 30, 2, 20]]
        )

    def test_no_lookahead(self):
        x = np.arange(30).reshape(10, 3)
        changed = x.copy()
        changed[-1] = 999
        np.testing.assert_array_equal(lag_matrix(x, 3)[:-1], lag_matrix(changed, 3)[:-1])

    def test_reject_invalid_history(self):
        with self.assertRaises(ValueError):
            lag_matrix([[1], [2]], 3)
        with self.assertRaises(ValueError):
            lag_matrix([[1], [np.nan]], 1)

    def test_reject_full_rank_setting(self):
        with self.assertRaises(ValueError):
            LaggedPCA(lags=1, components=2).fit(np.arange(20).reshape(20, 1))

    def test_contribution_sum(self):
        model = LaggedPCA().fit(generate(200)[FEATURES])
        data = generate(200, seed=22)[FEATURES]
        np.testing.assert_allclose(model.scores(data), model.contributions(data).sum(axis=1))
        self.assertEqual(model.contributions(data).shape, (197, 3))

    def test_explain_alignment(self):
        model = Detector().fit(generate(200))
        df = generate(200, seed=22)
        explained = model.explain(df)
        self.assertEqual(list(explained.columns), FEATURES)
        self.assertEqual(explained.index[0], 3)
        np.testing.assert_allclose(explained.sum(axis=1).iloc[57:], model.scores(df)["dynamic_pca"])

    def test_normal_scaler_frozen(self):
        model = LaggedPCA().fit(generate(200)[FEATURES])
        before = model.scaler.mean_.copy()
        model.scores(generate(200, seed=22, fault=True)[FEATURES])
        np.testing.assert_array_equal(before, model.scaler.mean_)

    def test_fault_in_correlated_data(self):
        t = np.arange(100, dtype=float)
        x = np.column_stack((t, t * 2))
        model = LaggedPCA(lags=2, components=1).fit(x)
        faulty = x.copy()
        faulty[50, 0] += 500
        self.assertGreater(model.scores(faulty)[48], model.scores(x)[48] + 1.0)


if __name__ == "__main__":
    unittest.main()
