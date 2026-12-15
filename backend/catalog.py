"""Agent-facing fixture reader. The label directory is never opened here."""

import json
import re
from functools import lru_cache
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from backend.domain import Evidence

ROOT = Path(__file__).resolve().parents[1]


def scenarios():
    return json.loads((ROOT / "data/incidents.json").read_text(encoding="utf-8"))


def get_fixture(case_id: str):
    for case in scenarios():
        if case["id"] == case_id:
            return case
    raise KeyError(case_id)


@lru_cache
def context():
    return json.loads((ROOT / "data/runtime-context.json").read_text(encoding="utf-8"))


def enrich(row, case_id):
    result = dict(row)
    if row["kind"] == "change":
        patch = context()["releases"].get(row["id"])
        if patch:
            result["text"] += "\n" + patch
    elif row["kind"] == "dependency":
        result["text"] += (
            " Downstream: " + ", ".join(context()["dependencies"][row["service"]]) + "."
        )
    elif row["kind"] == "log":
        result["request_id"] = uuid5(NAMESPACE_URL, f"ticketflow/{case_id}/{row['id']}").hex[:16]
    return result


def observations(case_id: str | None, service: str, logs: list[str]):
    rows = [] if case_id is None else get_fixture(case_id)["evidence"]
    return [Evidence.model_validate(enrich(r, case_id)).model_dump() for r in rows] + [
        Evidence(
            id=f"upload-{i}",
            kind="log",
            service=service,
            text=line,
            at="unknown",
            source="operator upload",
            request_id=match.group(1)
            if (match := re.search(r"\b(?:request_id|trace_id)=([\w-]{1,80})", line))
            else None,
        ).model_dump()
        for i, line in enumerate(logs, 1)
    ]
