"""Synthetic one-tank process; no physical equipment connection."""
from pathlib import Path

import numpy as np
import pandas as pd


def generate(samples=3600, seed=42, fault=False):
    if samples < 4:
        raise ValueError("At least four samples required")
    rng = np.random.default_rng(seed)
    volume = 500.0
    rows = []
    for t in range(samples):
        inflow = 20.0 if (t // 600) % 2 == 0 else 35.0
        outflow = float(np.clip(25 + (volume - 500) * 0.1, 0, 60))
        volume += (inflow - outflow) / 60
        label = int(fault and samples // 2 <= t < 3 * samples // 4)
        rows.append(dict(timestamp=t, volume_l=volume + rng.normal(0, 0.5) + 25 * label,
                         inflow_lpm=inflow + rng.normal(0, 0.1),
                         outflow_lpm=outflow + rng.normal(0, 0.1), label=label))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    Path("datasets").mkdir(exist_ok=True)
    generate().to_csv("datasets/normal.csv", index=False)
    generate(seed=100, fault=True).to_csv("datasets/evaluation.csv", index=False)
    print("Synthetic telemetry generated")
