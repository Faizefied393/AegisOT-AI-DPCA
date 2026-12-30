# AegisOT AI — Dynamic PCA Industrial Cyber Defense Lab

A one-tank synthetic OT process, read-only local Modbus/TCP protocol exercise, asset dependency inventory,
policy auditing, physics-informed/statistical/Dynamic PCA anomaly detection, comparative benchmarks,
risk and business calculators, FastAPI dashboard and optional local AI interpretation.

## Run locally
```bash
uv python install 3.12
uv python pin 3.12
uv sync
uv run python -m unittest discover -s tests -v
uv run python -m aegisot.simulator
uv run python -m benchmarks.evaluate
uv run python -m benchmarks.plot
uv run python -m benchmarks.explain
uv run uvicorn aegisot.api:app --host 127.0.0.1 --port 8000
```
Open http://localhost:8000 and http://localhost:8000/docs.
See docs/LAB.md for the walkthrough and reports/PROVENANCE.md for reference validation.

## Scope
The dataset and Modbus service are simulated; analytics operates on recorded files.
Policy evaluates event records rather than blocking packets. The optional AI advisor is a CLI module,
not a controller; output is unverified and for human review. No production OT connection is permitted.
Frameworks inform design, not certification. External validation is a user exercise.

## DPCA edition
Lagged, standard-scaled PCA with three prior samples and three retained components. The reference benchmark uses independent normal fitting/calibration and six synthetic held-out test scenarios. SPE contributions support sensor-level diagnostic review, not causal attribution. See reports/PROVENANCE.md.
