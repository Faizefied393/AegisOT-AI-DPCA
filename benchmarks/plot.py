from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from aegisot.detection import Detector
from aegisot.physics import physics_scores
from aegisot.simulator import generate


def main():
    plt.switch_backend("Agg")
    df = pd.read_csv("datasets/evaluation.csv")
    model = Detector().fit(generate(seed=42))
    validation = model.scores(generate(seed=43))["dynamic_pca"]
    threshold = np.quantile(validation, 0.99)
    scores = model.scores(df)["dynamic_pca"]
    fig, axs = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
    axs[0].plot(df.timestamp, df.volume_l, color="#16697a")
    axs[0].set_ylabel("Volume (L)")
    axs[1].plot(df.timestamp, physics_scores(df), color="#b36b24")
    axs[1].set_ylabel("Residual (L)")
    axs[2].plot(df.timestamp.iloc[60:], scores, color="#405f9f", label="DPCA SPE")
    axs[2].axhline(threshold, color="#b83244", linestyle="--", label="Normal 99th percentile")
    axs[2].set_ylabel("Reconstruction error")
    axs[2].set_xlabel("Time (s)")
    axs[2].legend(loc="upper right")
    for ax in axs:
        ax.axvspan(
            df.loc[df.label.eq(1), "timestamp"].min(),
            df.loc[df.label.eq(1), "timestamp"].max(),
            alpha=0.15,
            color="orange",
        )
        ax.grid(alpha=0.2)
    fig.suptitle("Synthetic tank telemetry | shaded = known simulated fault")
    fig.tight_layout()
    Path("reports").mkdir(exist_ok=True)
    fig.savefig("reports/telemetry.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
