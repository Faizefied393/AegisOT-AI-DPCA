"""Normal-only physical, statistical and dynamic PCA scoring."""

import numpy as np

from aegisot.dpca import LaggedPCA
from aegisot.physics import FEATURES, physics_scores, validate


class Detector:
    def __init__(self, lags=3, components=3):
        self.model = LaggedPCA(lags=lags, components=components)

    def fit(self, normal):
        validate(normal)
        if "label" in normal and normal.label.ne(0).any():
            raise ValueError("Training must be normal-only")
        features = normal[FEATURES]
        self.mean = features.mean()
        self.std = features.std().clip(lower=1e-08)
        self.model.fit(features)
        return self

    def scores(self, frame, window=60):
        validate(frame)
        if type(window) is not int or window < self.model.lags or len(frame) <= window:
            raise ValueError("Window must cover PCA history and leave evaluation samples")
        x = frame[FEATURES]
        return {
            "physics": physics_scores(frame, window).iloc[window:].to_numpy(),
            "statistics": ((x - self.mean) / self.std).abs().max(axis=1).iloc[window:].to_numpy(),
            "dynamic_pca": self.model.scores(x)[window - self.model.lags :],
        }

    def explain(self, frame):
        """Return sensor SPE contributions aligned with the original index."""
        import pandas as pd

        validate(frame)
        values = self.model.contributions(frame[FEATURES])
        return pd.DataFrame(values, index=frame.index[self.model.lags :], columns=FEATURES)


def calibrate(scores):
    return {name: max(float(np.quantile(value, 0.99)), 1e-08) for name, value in scores.items()}


def normalize(scores, scales):
    normalized = {name: values / scales[name] for name, values in scores.items()}
    normalized["hybrid"] = np.mean(list(normalized.values()), axis=0)
    return normalized
