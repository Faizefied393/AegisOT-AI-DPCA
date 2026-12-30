"""Structured evidence, deterministic fallback, optional local text explanation."""

import json
from typing import Literal
from urllib.request import Request, urlopen

from pydantic import BaseModel, ConfigDict, Field


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    incident_id: str = Field(pattern="^SIM-[0-9]{3,8}$")
    residual_l: float = Field(ge=0, allow_inf_nan=False)
    policy_allowed: bool
    source: Literal["synthetic"] = "synthetic"


class Interpretation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(max_length=1000)
    evidence_fields: list[Literal["residual_l", "policy_allowed"]]
    next_step: Literal["review_telemetry", "review_inventory", "verify_sensor_quality"]


def advise(data, use_ai=False):
    e = Evidence.model_validate(data)
    base = {
        "incident_id": e.incident_id,
        "source": "deterministic",
        "summary": f"Observed residual {e.residual_l:.2f} L; recorded policy allowed: {e.policy_allowed}. Cause unconfirmed.",
        "next_step": "review_telemetry" if e.policy_allowed else "review_inventory",
        "human_review_required": True,
    }
    if not use_ai:
        return base
    body = {
        "model": "qwen3:4b",
        "stream": False,
        "format": Interpretation.model_json_schema(),
        "messages": [
            {
                "role": "system",
                "content": "Summarize synthetic evidence, do not infer cyberattack or suggest physical actions. Use only permitted read-only next steps.",
            },
            {"role": "user", "content": e.model_dump_json()},
        ],
    }
    try:
        req = Request(
            "http://127.0.0.1:11434/api/chat",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(req, timeout=20) as response:
            payload = json.loads(response.read(100000))
        result = Interpretation.model_validate_json(payload["message"]["content"])
        if not result.evidence_fields:
            raise ValueError("Missing evidence references")
        return {
            **base,
            "source": "unverified_local_model",
            "ai_interpretation": result.model_dump(),
        }
    except (OSError, ValueError, KeyError, TypeError):
        return {**base, "ai_status": "Unavailable or invalid response"}
