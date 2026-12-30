"""Explain the highest Dynamic PCA SPE in a recorded synthetic run."""

import json
from pathlib import Path

from aegisot.detection import Detector
from aegisot.simulator import generate


def main():
    detector = Detector().fit(generate(seed=42))
    df = generate(seed=100, fault=True)
    contributions = detector.explain(df).iloc[60 - detector.model.lags :]
    peak = contributions.sum(axis=1).idxmax()
    row = contributions.loc[peak]
    result = {
        "source": "synthetic",
        "model": "dynamic_pca",
        "timestamp_s": int(df.loc[peak, "timestamp"]),
        "spe": float(row.sum()),
        "contributions": {
            name: float(value) for name, value in row.sort_values(ascending=False).items()
        },
        "interpretation": "Large reconstruction errors identify measurement disagreement, not an attack or verified root cause.",
    }
    Path("reports").mkdir(exist_ok=True)
    Path("reports/dpca_explanation.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
