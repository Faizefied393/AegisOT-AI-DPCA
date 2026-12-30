"""Dynamic PCA (lagged PCA) for causal, normal-only process monitoring."""
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler


def lag_matrix(data, lags):
    """Rows contain the present observation and lags 1..lags; no future data."""
    # TODO: validate input, then concatenate the present row and past rows.
    # See the one-day walkthrough for the expected alignment and test.
    raise NotImplementedError("Implement lag_matrix in the detection phase")



class LaggedPCA:
    """Squared prediction error (SPE); sensor contributions are diagnostic, not attribution."""

    def __init__(self, lags=3, components=3):
        if type(lags) is not int or lags < 1 or type(components) is not int or components < 1:
            raise ValueError("lags and components must be positive integers")
        self.lags = lags
        self.components = components
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=components, svd_solver="full")
        self.n_sensors = None

    def fit(self, normal):
        x = lag_matrix(normal, self.lags)
        if self.components >= min(x.shape):
            raise ValueError("PCA must retain fewer components than rows and features")
        self.pca.fit(self.scaler.fit_transform(x))
        self.n_sensors = x.shape[1] // (self.lags + 1)
        return self

    def contributions(self, data):
        if self.n_sensors is None:
            raise ValueError("Fit on normal training data first")
        x = lag_matrix(data, self.lags)
        if x.shape[1] != self.n_sensors * (self.lags + 1):
            raise ValueError("Sensor count differs from training")
        z = self.scaler.transform(x)
        reconstructed = self.pca.inverse_transform(self.pca.transform(z))
        squared = (z - reconstructed) ** 2
        return squared.reshape(len(z), self.lags + 1, self.n_sensors).sum(axis=1)

    def scores(self, data):
        return self.contributions(data).sum(axis=1)
