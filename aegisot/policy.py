"""Inventory and audit of recorded communication events; not packet enforcement."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("source", "destination", "protocol", "operation")


def inventory():
    data = yaml.safe_load((ROOT / "configs/assets.yaml").read_text())
    ids = {asset["id"] for asset in data["assets"]}
    if len(ids) != len(data["assets"]):
        raise ValueError("Duplicate asset")
    if any((a not in ids or b not in ids for a, b in data["relationships"])):
        raise ValueError("Unknown relationship")
    return data


def downstream(asset):
    data = inventory()
    if asset not in {a["id"] for a in data["assets"]}:
        raise ValueError("Unknown asset")
    seen, pending = ({asset}, [asset])
    while pending:
        node = pending.pop()
        for src, dst in data["relationships"]:
            if src == node and dst not in seen:
                seen.add(dst)
                pending.append(dst)
    return sorted(seen - {asset})


def evaluate(event):
    rules = yaml.safe_load((ROOT / "configs/zones.yaml").read_text())["allowed"]
    allowed = set(event) == set(FIELDS) and any(
        all(event[k] == rule[k] for k in FIELDS) for rule in rules
    )
    return {
        "allowed": allowed,
        "reason": "Approved recorded relationship" if allowed else "Policy deviation",
    }


if __name__ == "__main__":
    print(inventory())
    print("PLC dependents:", downstream("plc-01"))
    print(
        evaluate(
            {
                "source": "collector-01",
                "destination": "plc-01",
                "protocol": "modbus",
                "operation": "read",
            }
        )
    )
