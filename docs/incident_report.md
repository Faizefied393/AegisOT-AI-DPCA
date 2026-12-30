# AegisOT-AI — OT Incident Report

**Incident ID:** SIM-001  
**Classification:** Synthetic process telemetry anomaly; cyberattack unconfirmed  
**Status:** Requires operations validation  
**Evidence scope:** Supplied reference lab outputs (not a verified run of my local implementation).

## 1. What triggered the detection?

The Dynamic PCA detector identified an abnormal relationship among tank volume, inflow and outflow measurements. Its reconstruction error (squared prediction error, or SPE) exceeded the threshold calibrated from normal validation data. The reference offset scenario detected the labeled fault immediately (0-second detection delay).

## 2. Which measurement and asset were affected?

The simulated tank-volume measurement (`volume_l`) was intentionally biased upward by 25 L in the offset scenario. The affected asset is the simulated process sensor (`sensor-01`), whose telemetry is associated with the simulated controller (`plc-01`). At peak SPE, inflow (`inflow_lpm`) had the largest model contribution; this identifies the greatest reconstruction disagreement, not the root cause.

## 3. What evidence supports the finding?

- Reference `reports/dpca_explanation.json`: peak SPE = 3.2509 at simulation second 2402; contributions: inflow = 1.2795, outflow = 0.9899, volume = 0.9815.
- Reference `datasets/evaluation.csv`: the corresponding sample has volume 583.57 L, inflow 19.90 L/min, outflow 30.84 L/min and synthetic fault label 1.
- Reference `reports/benchmark.json`: for the 25 L offset, seed 100, DPCA achieved 97.83% F1, 95.74% precision and 100% recall, with 40 false-positive samples. These are simulation metrics, not real-world attack detection accuracy.
- Review `reports/telemetry.png` for the process trends and detector scores, and correlate the measurement history with the physical mass-balance residual. The reference guide's statement that the peak is outside the fault interval conflicts with the supplied CSV: second 2402 is within the labeled interval of seconds 1800–2699.
- The loopback Modbus capture and asset policy test are separate demonstrations; they do not establish malicious activity in the recorded scenario.

## 4. Could this be equipment failure rather than a cyberattack?

Yes. Sensor miscalibration, drift, instrumentation failure, data acquisition errors or changes in normal operating conditions can cause similar anomalies. The simulation injects a measurement offset; it does not establish an attacker, unauthorized access or a compromised controller.

## 5. What operational consequences might occur?

In a real tank process, inaccurate measurements could mislead operators, trigger inappropriate pump or valve adjustments, cause false alarms, disrupt production or contribute to overflow or dry-running conditions. No such physical impact occurred in this synthetic lab.

## 6. What should an analyst verify with operations personnel?

- Confirm the actual tank level using an independent approved measurement.
- Review recent sensor calibration, maintenance, pump and valve changes, and expected process-mode transitions.
- Compare PLC, HMI, historian and independent instrument readings and timestamps.
- Review operator activity, approved changes, authentication logs and unexpected communication or configuration changes.
- Determine whether any real safety or production impact exists and coordinate escalation with operations before taking action. Do not automatically isolate or modify control equipment.

