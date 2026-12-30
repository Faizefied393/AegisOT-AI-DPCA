"""Mass-balance residual. Missing/irregular samples are not healthy readings."""

import numpy as np
import pandas as pd

FEATURES = ["volume_l", "inflow_lpm", "outflow_lpm"]


def validate(frame):
    if not set(FEATURES).issubset(frame.columns):
        raise ValueError("Missing required measurements")
    if not np.isfinite(frame[FEATURES].to_numpy(dtype=float)).all():
        raise ValueError("Missing or non-finite telemetry")
    if "timestamp" in frame and (not np.all(np.diff(frame.timestamp) == 1)):
        raise ValueError("Expected contiguous one-second sampling")


def physics_scores(frame: pd.DataFrame, window=60):
    if not isinstance(window, int) or window < 1:
        raise ValueError("Window must be a positive integer")
    validate(frame)
    net = (frame.inflow_lpm - frame.outflow_lpm) / 60
    return (frame.volume_l.diff(window) - net.rolling(window).sum()).abs()
