"""Agent-facing fixture reader. The label directory is never opened here."""

import json
from pathlib import Path

from backend.domain import Evidence

ROOT = Path(__file__).resolve().parents[1]


def scenarios():
    return json.loads((ROOT / "data/incidents.json").read_text(encoding="utf-8"))


def get_fixture(case_id: str):
    for case in scenarios():
        if case["id"] == case_id:
            return case
    raise KeyError(case_id)


def observations(case_id: str | None, service: str, logs: list[str]):
    rows = [] if case_id is None else get_fixture(case_id)["evidence"]
    return [Evidence.model_validate(r).model_dump() for r in rows] + [
        Evidence(
            id=f"upload-{i}",
            kind="log",
            service=service,
            text=line,
            at="unknown",
            source="operator upload",
        ).model_dump()
        for i, line in enumerate(logs, 1)
    ]
