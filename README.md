# AegisOT AI — Industrial Cyber Defense & Dynamic PCA

**Operational technology (OT) security | Explainable anomaly detection | Risk intelligence | Secure AI-assisted investigation**

AegisOT AI is a hands-on industrial cybersecurity research lab designed to demonstrate how security teams can monitor a simulated physical process, identify abnormal telemetry, assess communication and asset risks, and support evidence-based investigations without exercising control over industrial equipment. The project uses a read-only Modbus/TCP simulation, physics-informed detection, statistical baselines and Dynamic Principal Component Analysis (DPCA), with an interactive FastAPI dashboard.

> **Scope:** An isolated, synthetic research prototype—not a production PLC, live industrial intrusion detection system, firewall, or certified safety system. An anomaly is not proof of a cyberattack.

## Project highlights

| Capability | Implementation / evidence |
|---|---|
| Industrial protocol analysis | Read-only Modbus/TCP FC04 input registers on `127.0.0.1:1502`; captured loopback traffic and collected changing synthetic measurements |
| OT asset visibility | Four configured assets, dependency graph, explicit communication allowlist and policy-deviation detection |
| Cyber-physical detection | Mass-balance residual, statistical z-scores, DPCA reconstruction error and equal-weight hybrid |
| Explainable ML | Causal lagged features, normal-only fitting, independent calibration and per-sensor squared reconstruction-error contributions |
| Experimental validation | Six scenarios × three evaluation seeds; 60-second common warm-up; exploratory one-lag comparison |
| Secure investigation | Pydantic evidence validation, deterministic fallback, optional local Ollama text interpretation, mandatory human review |
| Engineering validation | **46 passing automated tests** observed in local execution and reproduced from the exported repository |
| DevSecOps | Python lockfile, Dockerfile, hardened Compose configuration and GitHub Actions workflow; deployment/CI results require separate verification |

## Architecture

```mermaid
flowchart TD
    S["Synthetic single-tank process"] --> M["Local read-only Modbus/TCP (FC04)"]
    M --> W["Collector and packet analysis"]
    S --> D["Recorded synthetic telemetry"]
    D --> P["Physics residual"]
    D --> Z["Statistical baseline"]
    D --> C["Dynamic PCA"]
    P --> H["Normal-only calibration and hybrid"]
    Z --> H
    C --> H
    H --> R["Benchmark reports and explanations"]
    R --> F["FastAPI dashboard"]
    A["Asset inventory and policy evaluation"] --> F
    K["Verified applicability, KEV status and risk inputs"] --> F
    F --> U["Human analyst"]
    E["Validated synthetic incident evidence"] --> I["Optional local AI / deterministic fallback"]
    I --> U
```

The Modbus exercise and recorded-data detection are distinct lab components. The API does not poll the simulated PLC or invoke Ollama. The communication policy evaluates records, not actual network traffic enforcement.

## Technology stack

- **Environment:** Windows, WSL Ubuntu, VS Code, Python 3.12, uv, Git and GitHub
- **Industrial networking:** TCP sockets, Modbus/TCP FC04, tcpdump, Wireshark
- **Analytics:** NumPy, pandas, scikit-learn, Matplotlib
- **Application:** FastAPI, Uvicorn, Pydantic, HTML/CSS/JavaScript, YAML
- **Risk and AI:** CISA Known Exploited Vulnerabilities (KEV) inputs, optional Ollama Qwen3 4B
- **Validation and deployment:** unittest, Ruff, Docker Compose, GitHub Actions

## Detection methodology

A simulated tank follows a simplified mass-balance equation: volume changes according to the difference between inflow and outflow. Three measurements are sampled every second. The benchmark compares four detection methods on independent synthetic runs.

| Detector | Approach |
|---|---|
| Physics | Absolute difference between observed volume change and integrated net flow |
| Statistics | Maximum absolute standardized sensor deviation |
| Dynamic PCA | Present and three previous readings for each sensor (12 features); scale using normal training data, retain three principal components, then measure squared prediction error (SPE) |
| Hybrid | Equal-weight mean of the three detector scores after normal-validation calibration |

**Experimental design:** Seed 42 is used for normal training and seed 43 for independent normal calibration. Evaluation uses seeds 100–102 for each of six scenarios. Thresholds derive from the 99th percentile of normal validation scores. Labels are excluded from model features; DPCA uses present and past data only. All detectors are evaluated after a common 60-second warm-up.

## Results — synthetic benchmark

Mean sample-level F1 across the three runs per scenario, taken from the repository's [benchmark report](reports/benchmark.json). Bold indicates the highest score in each row.

| Scenario | Physics | Statistics | DPCA | Hybrid |
|---|---:|---:|---:|---:|
| 25 L sensor offset | 0.126 | 0.595 | **0.981** | 0.953 |
| 5 L sensor offset | 0.126 | 0.092 | **0.981** | 0.953 |
| Sensor drift | 0.544 | 0.396 | **0.936** | 0.908 |
| Flow-sensor fault | 0.951 | 0.000 | 0.040 | **0.957** |
| Higher measurement noise | 0.328 | 0.589 | **0.676** | 0.583 |
| Different operating regime | 0.126 | 0.426 | **0.980** | 0.957 |

![Generated synthetic telemetry, physical residual, and DPCA reconstruction-error chart](reports/telemetry.png)

*Orange shading marks the injected fault interval; the DPCA threshold is calibrated from normal validation data.*

### Key findings

- DPCA achieved **0.981 mean F1** on both simulated offset scenarios and **0.936** on drift, but only **0.040** on flow-sensor faults. Physics and hybrid detection performed far better on the latter.
- The 25 L offset scenario yielded mean DPCA precision of **96.26%**, recall of **100%**, and a first in-fault detection delay of **0 seconds**, while still producing approximately **21.4 contiguous false-alert runs per normal hour**. These are sample-level synthetic results, not production accuracy or incident volume.
- High-noise data generated approximately **350 DPCA false-alert runs per normal hour**, demonstrating the need to validate thresholds against changing operating conditions and to reduce review burden through alert grouping.
- A [one-lag experiment](reports/lag1_experiment.json) increased DPCA F1 on higher-noise data from 0.676 to 0.773 but reduced drift detection from 0.936 to 0.926. This exploratory comparison keeps the same evaluation seeds; a new held-out study is necessary before selecting the model.

### Explainability and incident triage

The [DPCA explanation](reports/dpca_explanation.json) identifies the peak SPE of **3.2509** at simulation second **2,402**, within the injected 25 L volume-offset period (seconds 1,800–2,699).

| Sensor | SPE contribution |
|---|---:|
| Inflow | 1.2795 |
| Outflow | 0.9899 |
| Volume | 0.9815 |

The largest contribution identifies reconstruction disagreement, not causal fault attribution: the simulator injected a volume bias, despite inflow contributing most to the peak SPE. Reasonable competing explanations in an actual industrial setting include instrumentation miscalibration, equipment or data acquisition failure, operating-mode changes and malicious manipulation. An analyst should correlate independent measurements and logs, validate process condition with operations personnel and follow approved escalation procedures before any intervention.

## Security validation and hands-on evidence

| Check | Verified outcome / status |
|---|---|
| Modbus collection | Local terminal captured three changing measurements; example: 489.0 L, 20.0 L/min inflow, 24.0 L/min outflow |
| Packet capture | tcpdump output confirmed a local TCP request/response exchange on port 1502; raw capture intentionally not committed |
| API health | `status: ok`, `environment: synthetic`, `control_authority: false` |
| Policy negative test | Unknown source returned `allowed: false` and `Policy deviation` |
| API validation | Invalid criticality of 9 returned HTTP 422 |
| Automated tests | 46 passed in the local terminal; independently reproduced from the repository export |
| Docker and Compose | Configuration committed; successful runtime deployment not established by the supplied evidence |
| Ruff and GitHub Actions | Workflow committed; earlier lint findings observed; current lint/hosted CI status not established by the supplied evidence |
| Trivy / SBOM / live local AI | Optional validation remains unconfirmed |

## Business value and operational risk

The risk calculator combines asset criticality, exposure, safety impact and known exploitation status. It returns **Needs verification** when applicability or KEV status is unknown. The illustrative weights are not an industry-certified risk score; confirm actual affected versions and maintenance requirements before recommending remediation.

The business calculator demonstrates a hypothetical SOC efficiency scenario:

| Input or output | Example |
|---|---:|
| Investigations per month | 300 |
| Minutes per investigation | 25 |
| Assumed time reduction | 40% |
| Analyst cost | $75/hour |
| Monthly time recovered | 50 hours |
| Annual gross labor value | $45,000 |
| Illustrative first-year net (after $16,000 costs) | $29,000 |

These are **modeled assumptions**, not realized savings, demonstrated AI improvement or avoided industrial downtime.

## Run locally

From the repository root in WSL Ubuntu:

```bash
uv python install 3.12
uv sync --locked
uv run python -m unittest discover -s tests -v
uv run python -m aegisot.simulator
uv run python -m benchmarks.evaluate
uv run python -m benchmarks.plot
uv run python -m benchmarks.explain
uv run uvicorn aegisot.api:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://localhost:8000) and [interactive API documentation](http://localhost:8000/docs).

Test in a second terminal:

```bash
curl -s http://localhost:8000/health
curl -s 'http://localhost:8000/policy?source=unknown'
curl -i 'http://localhost:8000/risk?criticality=9'
```

For the separate local protocol exercise, start `uv run python -m aegisot.modbus_lab server` and in a second terminal run `uv run python -m aegisot.modbus_lab collect`. Only use the included synthetic loopback endpoint.

### Container and CI configuration

After generating reports and stopping local Uvicorn:

```bash
docker compose config
docker compose up --build -d
docker compose ps
curl -s http://localhost:8000/health
docker compose down
```

Compose specifies loopback-only host exposure, a read-only filesystem, dropped Linux capabilities, no-new-privileges and a non-root application user. GitHub Actions is configured to synchronize locked dependencies, lint, test and regenerate analytical reports on push and pull request. Review the actual Actions run and scan output before claiming successful deployment or CI.

## Repository structure

```text
aegisot/           Simulator, Modbus, DPCA, detection, policy, risk, advisor, API
benchmarks/        Evaluation, telemetry visualization and explanation
configs/           Asset inventory and allowed communication records
dashboard/         Local security dashboard
datasets/          Generated synthetic CSVs (ignored by Git)
docs/              Architecture, safety, threat model, methodology and references
docs/screenshots/  Location for sanitized hands-on screenshots
reports/           Committed benchmark, explanation and telemetry artifacts
tests/             Core, DPCA, API and security validation
.github/workflows/ Continuous integration configuration
Dockerfile         Container build
compose.yaml       Local container deployment configuration
uv.lock            Reproducible dependency resolution
```

## Screenshots and portfolio evidence

The following screenshots document the hands-on lab. The complete generated telemetry chart and numerical benchmark remain available in the Results section.

### Industrial architecture and Modbus analysis

![OT architecture](docs/screenshots/02-architecture.png)

![Modbus TCP packet inspection in Wireshark](docs/screenshots/03-Wireshark.png)

### Detection engineering and explainability

![Comparative detection benchmarks](docs/screenshots/05-detection-benchmarks.png)

[DPCA sensor contribution evidence](docs/screenshots/05b-dpca-explanation.png)

### Security dashboard

![AegisOT security dashboard](docs/screenshots/07-Dashboard.png)

![Business risk and efficiency dashboard](docs/screenshots/07-Business-Dashboard.png)

### Supporting evidence

| Phase | Evidence |
|---|---|
| Environment setup | [VS Code and initial validation](docs/screenshots/01-environment.png) |
| Asset and communication policy | [Policy output](docs/screenshots/04-asset-policy.png) |
| Risk and investigation advisor | [Risk/AI exercise](docs/screenshots/06-risk-ai.png) |
| Dashboard additional view | [Dashboard view 2](docs/screenshots/07-Dashboard-2.png) |
| Security validation | [Validation evidence](docs/screenshots/08-security-validation.png) · [Additional validation evidence](docs/screenshots/08-security-validation1.png) |

[Read the incident investigation report](docs/incident_report.md). Screenshot labels identify the lab phase, not an independent claim that a deployment, scanner or CI run passed.

## Limitations and next steps

- Validate DPCA with independent, recorded industrial data such as [HAI](https://github.com/icsdataset/hai), using time-aware metrics and documented features rather than claiming generalization from a simplified synthetic tank.
- Investigate mode-aware baselines, false-alert grouping and detection delay, especially under noisy or changing conditions.
- Validate actual Docker deployment, address remaining lint findings if present, review GitHub Actions and produce a vulnerability scan/SBOM; pin trusted image digests and action SHAs for a hardened release.
- Extend passive protocol monitoring with Zeek and build separate, authorized network-segmentation exercises. The current policy module does not enforce network filtering.
- Keep all monitoring and AI assistance read-only and human-reviewed. Do not expose the unauthenticated research API or connect it to real equipment.

## Documentation and primary sources

- [Architecture](docs/architecture.md) · [Threat model](docs/threat_model.md) · [Safety boundaries](docs/safety_boundaries.md) · [Incident report](docs/incident_report.md)
- [Research methodology](docs/research_methodology.md) · [Lab implementation guide](docs/LAB.md) · [Full references](docs/references.md)
- [NIST SP 800-82 Rev. 3 — Guide to OT Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final)
- [MITRE ATT&CK for ICS](https://attack.mitre.org/matrices/ics/) · [DOE C2M2](https://www.energy.gov/ceser/cybersecurity-capability-maturity-model-c2m2)
- [Modbus protocol specification](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf) · [Wireshark documentation](https://www.wireshark.org/docs/)
- [Ku, Storer & Georgakis (1995), DPCA process disturbance detection](https://doi.org/10.1016/0169-7439(95)00076-3) · [Scikit-learn PCA documentation](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)
- [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) · [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [FastAPI](https://fastapi.tiangolo.com/) · [Docker](https://docs.docker.com/) · [GitHub Actions](https://docs.github.com/en/actions)

**Engineering focus:** OT cybersecurity, industrial networking, detection engineering, explainable ML, SOC incident triage, vulnerability prioritization, software security and business risk communication.

