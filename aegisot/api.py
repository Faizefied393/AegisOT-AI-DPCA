"""Local read-only dashboard/API, no controller routes."""

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse

from aegisot.advisor import Evidence, advise
from aegisot.policy import evaluate, inventory
from aegisot.risk import business, prioritize

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="AegisOT AI", version="0.3.0")


@app.get("/health")
def health():
    return {"status": "ok", "environment": "synthetic", "control_authority": False}


@app.get("/assets")
def assets():
    return inventory()


@app.get("/benchmark")
def benchmark():
    path = ROOT / "reports/benchmark.json"
    if not path.exists():
        raise HTTPException(404, "Run the benchmark first")
    return json.loads(path.read_text())


@app.get("/telemetry.png")
def chart():
    path = ROOT / "reports/telemetry.png"
    if not path.exists():
        raise HTTPException(404, "Generate telemetry and plot first")
    return FileResponse(path, media_type="image/png")


@app.get("/policy")
def policy(source: str = Query(max_length=40)):
    return evaluate(
        {"source": source, "destination": "plc-01", "protocol": "modbus", "operation": "read"}
    )


@app.get("/risk")
def risk(
    criticality: int = Query(5, ge=1, le=5),
    exposure: int = Query(3, ge=1, le=5),
    safety: int = Query(5, ge=1, le=5),
    applicable: bool = False,
    kev: bool | None = None,
):
    return prioritize(criticality, exposure, safety, applicable, kev)


@app.get("/business")
def roi(
    events: int = Query(300, ge=0, le=100000),
    minutes: float = Query(25, ge=0, le=600),
    hourly: float = Query(75, ge=0, le=1000),
    reduction: float = Query(40, ge=0, le=100),
    implementation: float = Query(10000, ge=0),
    operating: float = Query(6000, ge=0),
):
    return business(events, minutes, hourly, reduction, implementation, operating)


@app.post("/investigate")
def investigate(evidence: Evidence):
    return advise(evidence.model_dump())


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (ROOT / "dashboard/index.html").read_text()
