"""Independent normal training and validation runs; untouched evaluation scenarios."""

import json
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_fscore_support

from aegisot.detection import Detector, calibrate, normalize
from aegisot.simulator import generate


def episodes(mask):
    mask = np.asarray(mask, dtype=bool)
    return int(np.count_nonzero(mask & ~np.r_[False, mask[:-1]]))


def metrics(labels, scores, threshold):
    flags = scores > threshold
    p, r, f, _ = precision_recall_fscore_support(labels, flags, average="binary", zero_division=0)
    fp = flags & (labels == 0)
    positives = np.flatnonzero(labels)
    detected = np.flatnonzero(flags & (labels == 1))
    return {
        "precision": float(p),
        "recall": float(r),
        "f1": float(f),
        "average_precision": float(average_precision_score(labels, scores)),
        "false_positive_samples": int(fp.sum()),
        "false_alert_runs_per_normal_hour": episodes(fp) / ((labels == 0).sum() / 3600),
        "detection_delay_s": int(detected[0] - positives[0]) if len(detected) else None,
    }


def evaluate(window=60, lags=3, components=3, seeds=(100, 101, 102)):
    model = Detector(lags=lags, components=components).fit(generate(seed=42))
    val = model.scores(generate(seed=43), window)
    scales = calibrate(val)
    normalized_val = normalize(val, scales)
    thresholds = {k: float(np.quantile(v, 0.99)) for k, v in normalized_val.items()}
    cases = {
        "offset_25L": {"scenario": "offset", "offset": 25},
        "offset_5L": {"scenario": "offset", "offset": 5},
        "drift": {"scenario": "drift", "offset": 25},
        "flow_sensor_fault": {"scenario": "flow_fault", "offset": 25},
        "higher_noise": {"scenario": "offset", "offset": 25, "noise": 1.5},
        "different_regime": {"scenario": "offset", "period": 450},
    }
    if not seeds or any(seed in (42, 43) for seed in seeds):
        raise ValueError("Use independent test seeds")
    report = {
        "window_s": window,
        "dpca_lags": lags,
        "dpca_components": components,
        "thresholds": thresholds,
        "train_seed": 42,
        "validation_seed": 43,
        "scenarios": {},
    }
    for case, args in cases.items():
        runs = []
        for seed in seeds:
            test = generate(seed=seed, **args)
            labels = test.label.iloc[window:].to_numpy()
            scores = normalize(model.scores(test, window), scales)
            runs.append(
                {
                    "seed": seed,
                    "methods": {k: metrics(labels, s, thresholds[k]) for k, s in scores.items()},
                }
            )
        means = {k: float(np.mean([run["methods"][k]["f1"] for run in runs])) for k in thresholds}
        report["scenarios"][case] = {"mean_f1": means, "runs": runs}
    return report


def main():
    report = evaluate()
    Path("reports").mkdir(exist_ok=True)
    Path("reports/benchmark.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    for name, case in report["scenarios"].items():
        print(name, {k: round(v, 3) for k, v in case["mean_f1"].items()})
    print("Saved reports/benchmark.json")


if __name__ == "__main__":
    main()
