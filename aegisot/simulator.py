"""One-second, synthetic, single-tank process; no physical control."""

from pathlib import Path

import numpy as np
import pandas as pd


def generate(
    samples=3600, seed=42, fault=False, *, offset=25.0, noise=0.5, scenario=None, period=600
):
    """Integrate inflow/outflow; label synthetic measurement faults, not attacks."""
    if samples < 4 or period < 1 or noise < 0 or (not np.isfinite([noise, offset]).all()):
        raise ValueError("Invalid simulation parameters")
    scenario = scenario or ("offset" if fault else "normal")
    if scenario not in {"normal", "offset", "drift", "flow_fault"}:
        raise ValueError("Unknown scenario")
    rng = np.random.default_rng(seed)
    volume, rows = (500.0, [])
    for t in range(samples):
        mode = "low" if t // period % 2 == 0 else "high"
        inflow = 20.0 if mode == "low" else 35.0
        outflow = float(np.clip(25 + (volume - 500) * 0.1, 0, 60))
        volume += (inflow - outflow) / 60
        active = scenario != "normal" and samples // 2 <= t < 3 * samples // 4
        v = volume + rng.normal(0, noise)
        qin = inflow + rng.normal(0, 0.1)
        qout = outflow + rng.normal(0, 0.1)
        if active:
            if scenario == "offset":
                v += offset
            elif scenario == "drift":
                v += offset * (t - samples // 2 + 1) / (samples // 4)
            elif scenario == "flow_fault":
                qin += offset / 5
        rows.append(
            {
                "timestamp": t,
                "mode": mode,
                "volume_l": v,
                "inflow_lpm": qin,
                "outflow_lpm": qout,
                "label": int(active),
            }
        )
    return pd.DataFrame(rows)


def main():
    Path("datasets").mkdir(exist_ok=True)
    generate(seed=42).to_csv("datasets/normal.csv", index=False)
    generate(seed=100, fault=True).to_csv("datasets/evaluation.csv", index=False)
    print("Generated 3,600 normal and 3,600 evaluation observations.")


if __name__ == "__main__":
    main()
