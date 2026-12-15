"""Optional Langfuse OTLP export of metadata only; local events remain authoritative."""

import logging
import os
from datetime import datetime

import httpx


def export_trace(row, transport=None):
    url = os.getenv("LANGFUSE_BASE_URL")
    key = os.getenv("LANGFUSE_SECRET_KEY")
    project = os.getenv("LANGFUSE_PROJECT_ID")
    if not all((url, key, project)):
        return False
    state = row["state"]
    start = int(datetime.fromisoformat(row["created"]).timestamp() * 1e9)
    end = int(datetime.fromisoformat(state["updated"]).timestamp() * 1e9)
    trace = row["id"].replace("-", "")
    attrs = {
        "tracepilot.status": row["status"],
        "gen_ai.request.model": state["model"],
        "tracepilot.tokens": str(state["usage"]["tokens"]),
        "tracepilot.tool_calls": str(len(state["history"])),
    }
    span = {
        "traceId": trace,
        "spanId": trace[:16],
        "name": "ticketflow.investigation",
        "kind": 1,
        "startTimeUnixNano": str(start),
        "endTimeUnixNano": str(end),
        "attributes": [{"key": k, "value": {"stringValue": v}} for k, v in attrs.items()],
    }
    body = {
        "resourceSpans": [
            {
                "resource": {
                    "attributes": [{"key": "service.name", "value": {"stringValue": "tracepilot"}}]
                },
                "scopeSpans": [{"scope": {"name": "tracepilot"}, "spans": [span]}],
            }
        ]
    }
    try:
        with httpx.Client(timeout=2, transport=transport) as client:
            response = client.post(
                str(url).rstrip("/") + "/api/public/otel/v1/traces",
                headers={
                    "Authorization": "Bearer " + str(key),
                    "langfuse-project-id": str(project),
                    "x-langfuse-ingestion-version": "4",
                },
                json=body,
            )
            response.raise_for_status()
        return True
    except httpx.HTTPError:
        logging.getLogger(__name__).warning("Langfuse export failed; local trace retained")
        return False
