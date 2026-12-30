# Research methodology

Question: Under multiple synthetic operating conditions, how does equal-weight fusion compare with mass-balance, z-score and Dynamic PCA baselines?

- Independent normal runs: seed 42 for fitting and 43 for scale/threshold calibration.
- Test: seeds 100–102 per scenario; 3,600 one-second observations; 60-s warm-up excluded for all methods.
- Use 99th-percentile validation scales and thresholds; never use test labels in fitting/calibration.
- Six scenario families: larger and smaller measurement offsets, drift, flow sensor error, increased noise, different mode period.
- Report sample precision, recall, F1, AP (not trapezoidal PR-AUC), false-positive sample count, contiguous false-positive runs per normal hour, first detection delay within the known event.
- Averages across seeds are descriptive, not independent facility-level replicates.
- The rolling residual is blind to steady offsets after the window fills, and may flag recovery. The simulator is a simplified tank, not a certified physical process. Fixed normal regimes and a 25% synthetic fault interval are not real incident prevalence.
- External adapter fits Dynamic PCA only on a documented normal CSV, then evaluates an independent labeled CSV. The supplied smoke test is synthetic, not external validation. External adapter requires ordered, contiguous runs and does not automatically detect session boundaries.
- Record exact software versions, dataset release, file hashes, feature list, timestamps/ordering and actual outputs.
- Keep all results including weak baselines; don't tune on the held-out set.

- DPCA: three past observations and current sample, 12 lagged features (3 sensors), normal-fit scaler, three retained components, squared standardized reconstruction error (SPE), no future data. Contributions sum over lags per sensor; they do not identify causal faults.
- Lag-1 experiment holds window and components fixed; exploratory comparison on same seeds. Confirm on new independent seeds.
