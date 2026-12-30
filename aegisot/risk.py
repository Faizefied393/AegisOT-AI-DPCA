"""Illustrative prioritization and cost model, not certified risk or safety scoring."""

import json
import math
from pathlib import Path
from urllib.request import urlopen

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def load_kev(path):
    data = json.loads(Path(path).read_text())
    return {row["cveID"]: row for row in data["vulnerabilities"]}


def refresh_kev(path):
    with urlopen(KEV_URL, timeout=30) as response:
        raw = response.read(15000000)
    data = json.loads(raw)
    if not isinstance(data.get("vulnerabilities"), list):
        raise TypeError("Invalid catalog")
    Path(path).write_bytes(raw)


def prioritize(criticality, exposure, safety, applicable, kev):
    if any(type(n) is not int or not 1 <= n <= 5 for n in (criticality, exposure, safety)):
        raise ValueError("Ratings must be integers 1–5")
    if type(applicable) is not bool or kev not in (True, False, None):
        raise ValueError("Applicability / catalog status invalid")
    if not applicable or kev is None:
        return {"score": None, "priority": "Needs verification"}
    score = criticality * 6 + exposure * 4 + safety * 5 + 25 * int(kev)
    return {
        "score": score,
        "priority": "Critical"
        if score >= 85
        else "High"
        if score >= 65
        else "Medium"
        if score >= 40
        else "Low",
    }


def business(events, minutes, hourly, reduction, implementation=0, operating=0):
    values = [events, minutes, hourly, reduction, implementation, operating]
    if any(not math.isfinite(v) or v < 0 for v in values) or reduction > 100:
        raise ValueError("Invalid assumptions")
    hours = events * minutes / 60 * reduction / 100
    gross = hours * hourly * 12
    return {
        "monthly_hours": hours,
        "annual_gross": gross,
        "first_year_net": gross - implementation - operating,
    }
