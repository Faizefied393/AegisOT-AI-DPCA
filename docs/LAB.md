# AegisOT AI — Dynamic PCA edition
## One-day industrial cyber defense engineering lab (3 h 50 min)

**Build:** Windows + WSL Ubuntu + VS Code, GitHub, Python 3.12/uv, Modbus TCP on loopback, physical consistency, z-score, Dynamic PCA (DPCA), risk, AI advisor, FastAPI, Docker and automated validation.

**Scope:** An original synthetic research prototype, not a production control system. The loopback protocol exercise and recorded CSV analytics are separate. Policy classifies records, not enforcing packets. All testing is confined to your own lab. No industrial writes, real devices or external network targets. The optional AI has no tool/control authority. This is a reference-assisted session, not 4 hours of independent development; timebox downloads and record anything not verified.

**Workflow per phase:** read the relevant code, predict the output, implement or compare the reference, run a success and failure case, record actual results, capture evidence, commit. The starter has four passing tests; the DPCA function is intentionally unfinished. The reference has 46 passing automated tests.

## 1. Setup (25 min)
Install VS Code, WSL, Python/Pylance/Ruff/YAML extensions, GitHub account, Wireshark for Windows, Docker Desktop if available. In PowerShell: `wsl -l -v`, or `wsl --install -d Ubuntu` only if missing. Launch Ubuntu; use the Windows username from `ls /mnt/c/Users`.

```bash
sudo apt update
sudo apt install -y git gh unzip curl jq tcpdump git-lfs
mkdir -p ~/projects/aegisot-dpca
unzip "/mnt/c/Users/YOUR_USERNAME/Downloads/AegisOT-AI-DPCA-Lab.zip" -d ~/projects/aegisot-dpca
cd ~/projects/aegisot-dpca/AegisOT-AI-starter
code .
```

In the VS Code WSL integrated terminal:

```bash
export REF="$(realpath ../AegisOT-AI-reference)"
uv --version
# Install only if missing: https://docs.astral.sh/uv/getting-started/installation/
uv python install 3.12
uv python pin 3.12
uv sync
uv run python -m unittest discover -s tests -v
```

Expected 4 tests; select .venv/bin/python (Ctrl+Shift+P > Python: Select Interpreter). The DPCA starter stub is intentionally not complete. Do not commit .venv, .env, raw datasets/captures; inspect .gitignore. Set Git identity if needed, then:

```bash
git init -b main
git check-ignore .env
git add .
git diff --cached --stat
git commit -m "Initialize OT security lab"
gh auth login
gh auth setup-git
gh repo create AegisOT-AI-DPCA --private --source=. --remote=origin --push
```

If you already own that repo, review origin rather than create an unintended duplicate. If using an existing local repo, keep a backup and selectively integrate; do not overwrite your changes. Re-export REF in every terminal where needed. Capture with Win+Shift+S and open destination via `explorer.exe docs/screenshots`. Never screenshot credentials.
**Screenshot:** 01-environment.png. **Learn:** dependency declaration vs lock and environment; version control. Sources: VS Code https://code.visualstudio.com/docs/remote/wsl ; uv https://docs.astral.sh/uv/concepts/projects/sync/ ; GitHub CLI https://cli.github.com/manual/gh_repo_create .

## 2. Architecture and threat model (15 min)
Open docs/architecture.md, docs/threat_model.md, docs/safety_boundaries.md. PLC: controls a process; HMI: operator interface; SCADA: supervision; historian: records process data. Draw process -> local read-only protocol lab -> packet analysis, and process -> recorded data -> detectors -> dashboard. Separately show asset policies, risk and human-reviewed advisor. Document three risks (wrong measurement, unexpected communication, loss of visibility) and control / evidence / residual risk. Never automatically isolate or stop physical equipment. **Screenshot:** 02-architecture.png. **Learn:** NIST 800-82 Rev. 3 final, Rev. 4 draft as of Dec 29 2026, https://csrc.nist.gov/pubs/sp/800/82/r3/final ; MITRE ICS https://attack.mitre.org/matrices/ics/ ; DOE C2M2 https://www.energy.gov/ceser/cybersecurity-capability-maturity-model-c2m2 .

## 3. Process and Modbus (30 min)
Read simulator.py; volume changes by (inflow-outflow)/60 at 1-s cadence. Measurement noise, fault offset and drift alter observed data, not the actual process state.
```bash
diff -u aegisot/simulator.py "$REF/aegisot/simulator.py" || true
cp "$REF/aegisot/simulator.py" aegisot/
uv run python -m aegisot.simulator
head datasets/evaluation.csv
wc -l datasets/*.csv
cp "$REF/aegisot/modbus_lab.py" aegisot/
uv run python -m aegisot.modbus_lab server
```
Leave server running; second VS Code terminal (same project root): `uv run python -m aegisot.modbus_lab collect`. Third: `sudo tcpdump -i lo -nn -w /tmp/aegisot-lab.pcap 'tcp port 1502'`. Collect again and stop tcpdump Ctrl+C. Copy capture to Windows Downloads: `cp /tmp/aegisot-lab.pcap "/mnt/c/Users/YOUR_USERNAME/Downloads/"`. Open Wireshark; filter tcp.port == 1502, Analyze > Decode As > Modbus/TCP if needed. Identify FC04 read input registers and matching response. Stop server; collect again, verify an explicit failure.
**Screenshot:** 03-modbus-wireshark.png. **Learn:** active polling vs passive observation; synthetic read-only endpoint. Sources: https://www.modbus.org/introduction-to-modbus ; https://www.wireshark.org/docs/ ; PyModbus https://github.com/pymodbus-dev/pymodbus ; Zeek https://github.com/zeek/zeek (extension, not used today).

## 4. Inventory and policy (15 min)
```bash
cp "$REF/configs/assets.yaml" "$REF/configs/zones.yaml" configs/
cp "$REF/aegisot/policy.py" aegisot/
uv run python -m aegisot.policy
uv run python - <<'PY'
from aegisot.policy import downstream, evaluate
event = dict(source="collector-01", destination="plc-01", protocol="modbus", operation="read")
print(downstream("plc-01"))
print(evaluate(event))
event["source"] = "unknown"
print(evaluate(event))
PY
```
Expected approved then denied. Add a new independent test in tests/test_custom.py after integration, using unittest; assert an event with approved endpoints and unknown protocol is denied. The configured inventory is not discovery. **Screenshot:** 04-asset-policy.png. **Learn:** dependency graph and default denial. Source: https://www.cisa.gov/sites/default/files/2025-08/joint-guide-foundations-for-OT-cybersecurity-asset-inventory-guidance_508c.pdf

## 5. Physics + Dynamic PCA (45 min)
Physics residual = abs(observed volume change - integrated net flow). Standard scores = max absolute normal-training z-score. DPCA stacks each sensor's present and prior samples; three lags across three sensors gives twelve features. StandardScaler learns normal training means/scales; PCA retains three components, reconstructs the standard-scaled feature vector, and computes sum of squared residuals (SPE). Contributions sum square residuals for each sensor across lag positions. Neither a large SPE nor the largest contributor proves fault cause.

**Hands-on coding:** Open aegisot/dpca.py; replace *only* the TODO and NotImplementedError in lag_matrix with this implementation:
```python
x = np.asarray(data, dtype=float)
if type(lags) is not int or lags < 1:
    raise ValueError("lags must be a positive integer")
if x.ndim != 2 or x.shape[1] == 0 or len(x) <= lags or not np.isfinite(x).all():
    raise ValueError("Expected finite two-dimensional data with sufficient history")
return np.concatenate([x[lags - j : len(x) - j] for j in range(lags + 1)], axis=1)
```
Indent those lines inside lag_matrix; keep its docstring. Predict a simple input: rows [[1,10],[2,20],[3,30]] with 2 lags yield [[3,30,2,20,1,10]]. Test:
```bash
uv run python -c 'from aegisot.dpca import lag_matrix; print(lag_matrix([[1,10],[2,20],[3,30]],2))'
diff -u aegisot/dpca.py "$REF/aegisot/dpca.py" || true
```
If stuck, adopt reference dpca.py. Then:
```bash
cp "$REF/aegisot/physics.py" "$REF/aegisot/detection.py" aegisot/
cp "$REF/benchmarks/evaluate.py" "$REF/benchmarks/plot.py" "$REF/benchmarks/explain.py" benchmarks/
cp "$REF/tests/test_core.py" "$REF/tests/test_dpca.py" tests/
rm tests/test_simulator.py
uv run python -m unittest discover -s tests -v
uv run python -m aegisot.simulator
uv run python -m benchmarks.evaluate
uv run python -m benchmarks.plot
uv run python -m benchmarks.explain
code reports/telemetry.png
jq '.scenarios | map_values(.mean_f1)' reports/benchmark.json
```
Training seed42; independent normal validation seed43; threshold 99th percentile; evaluation seeds100-102, six scenarios, common 60s warm-up. Report sample F1, precision, recall, AP, detection delay, false-positive runs/hour. High fault prevalence, simple simulator, normal regime generalization limits; do not claim real attack detection.

**Independent experiment:** Change one setting: lag count from 3 to 1, keep components=3 and 60-s window.
```bash
uv run python - <<'PY'
import json
from pathlib import Path
from benchmarks.evaluate import evaluate
result = evaluate(lags=1)
Path("reports/lag1_experiment.json").write_text(json.dumps(result, indent=2))
print({k: round(v["mean_f1"]["dynamic_pca"], 3) for k, v in result["scenarios"].items()})
PY
```
Compare F1 and false alerts, discuss tradeoffs and when simpler physical rules win. For confirmatory work predeclare the setting and test separate unseen seeds. Highest SPE in reference explanation occurs outside labeled fault: shows transitions/false alerts; investigate instead of claiming perfect root-cause detection.
**Screenshot:** 05-detection-benchmarks.png plus 05b-dpca-explanation.png. **Sources:** Ku/Storer/Georgakis (1995), https://doi.org/10.1016/0169-7439(95)00076-3 ; industrial DPCA lag selection (2017), https://doi.org/10.1016/j.chemolab.2017.05.016 ; PCA API https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html ; StandardScaler https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html .

## 6. Risk and AI (20 min)
```bash
cp "$REF/aegisot/risk.py" "$REF/aegisot/advisor.py" aegisot/
uv run python - <<'PY'
from aegisot.risk import prioritize
from aegisot.advisor import advise
print(prioritize(5,3,5,True,True))
print(prioritize(5,3,5,True,None))
print(advise({"incident_id":"SIM-001","residual_l":25.0,"policy_allowed":True}))
PY
```
Expected score 92 and unknown scored None, deterministic human-reviewed summary. Test extra evidence field and negative residual (must reject). Optional existing local Ollama qwen3:4b with use_ai=True; model output unverified. Optional catalog: mkdir -p reports/private, use refresh_kev("reports/private/kev.json") and load_kev; verify applicability from vendor docs; don't infer CVE on simulated asset. **Screenshot:** 06-risk-ai.png. Sources https://www.cisa.gov/known-exploited-vulnerabilities-catalog ; https://doi.org/10.6028/NIST.AI.600-1 ; https://github.com/ollama/ollama .

## 7. Dashboard, incident and business (25 min)
```bash
mkdir -p dashboard
cp "$REF/aegisot/api.py" aegisot/
cp "$REF/dashboard/index.html" dashboard/
cp "$REF/tests/test_api.py" "$REF/tests/test_security.py" tests/
uv run python -m unittest discover -s tests -v
uv run uvicorn aegisot.api:app --host 127.0.0.1 --port 8000
```
Browse localhost:8000 and localhost:8000/docs. Test from terminal B:
```bash
curl -s http://localhost:8000/health | jq
curl -s 'http://localhost:8000/policy?source=unknown' | jq
curl -i 'http://localhost:8000/risk?criticality=9'
```
Expected health, denied, 422. Review benchmark report and SPE contributions. Write docs/incident_report.md: observations vs inference, assets, operational impact, competing explanations, safe next verification and human escalation. Time manual vs assisted comparable synthetic cases, record actual times qualitatively (small sample). Hypothetical labor capacity: 300 cases/month*25 min*0.40/60=50 h/month; $75/hr*12=$45k gross/year; minus $16k costs=$29k first-year illustrative net, not measured enterprise savings. **Screenshot:** 07-dashboard-business.png. Source https://fastapi.tiangolo.com/ .

## 8. DevSecOps (30 min)
Stop local Uvicorn. Optional Docker/scan downloads timeboxed. Copy external adapter and smoke-test (synthetic only):
```bash
cp "$REF/benchmarks/external.py" benchmarks/
uv run python -m benchmarks.external --train datasets/normal.csv --test datasets/evaluation.csv --label label --features volume_l,inflow_lpm,outflow_lpm
cp "$REF/Dockerfile" "$REF/compose.yaml" "$REF/.dockerignore" .
mkdir -p .github/workflows
cp "$REF/.github/workflows/security-ci.yml" .github/workflows/
uv sync --locked
uv run ruff format .
uv run ruff check .
uv run python -m unittest discover -s tests -v
docker compose config
docker compose up --build -d
docker compose ps
curl -s http://localhost:8000/health
```
Only if available: Trivy scan and SBOM.
```bash
docker run --rm -v "$PWD:/project:ro" aquasec/trivy:latest fs --scanners vuln,secret,misconfig --skip-dirs /project/.venv --skip-dirs /project/datasets/raw --skip-dirs /project/reports/private /project
docker run --rm -v "$PWD:/project:ro" aquasec/trivy:latest fs --scanners vuln --format cyclonedx --skip-dirs /project/.venv --skip-dirs /project/datasets/raw /project > reports/sbom.json
jq '.bomFormat' reports/sbom.json
docker compose down
```
Inspect real scan output; empty/errored is not clear. Container is local offline analytics, not a plant network; verify and pin images and GitHub action SHAs for hardened release. **Screenshot:** 08-security-validation.png. Sources https://docs.docker.com/ ; https://github.com/aquasecurity/trivy ; https://docs.github.com/en/actions . HAI dataset extension: https://github.com/icsdataset/hai (Git LFS). Train/validate on contiguous documented normal session, evaluate separate labeled session, verify cadence, features and license; no timestamps, attack/label-derived features, mixed session boundaries. Adapter uses lagged PCA only; skips initial 3 rows of each partition. Its synthetic smoke test is not HAI validation. Use time-aware metrics such as eTaPR for a stronger external study.

## 9. Portfolio (25 min)
```bash
cp "$REF/README.md" README.md
cp "$REF/docs/references.md" "$REF/docs/research_methodology.md" docs/
code README.md
```
Update your README with measured results, own implementation and methodology, incident analysis, limitations, screenshot links and source citations. In docs/engineering_journal.md record purpose, hypothesis, implementation, results, failure, business relevance and evidence each phase. Actual images only; skip unperformed tasks and say why.
```bash
git status
git add .
git diff --cached --stat
git ls-files
git commit -m "Complete DPCA OT detection and security validation"
git push origin main
```
Review GitHub Actions, fix failed steps, capture 09-github-ci.png only if genuinely successful. Make public only after reviewing secrets, artifacts, disclosures and licensing.
**Screenshot:** 09-github-ci.png; use 5 strongest screenshots in README. Reference 46 tests passed; user-created custom test can bring count to 47. Do not conflate reference and own test evidence.

**Interview:** explain why dynamic rather than static PCA, why scaler uses only normal data, how lag alignment avoids lookahead, what high SPE means (and does not mean), why physics wins flow-fault cases, how you would measure false-alarm workload, and why OT incident response requires operations coordination.
