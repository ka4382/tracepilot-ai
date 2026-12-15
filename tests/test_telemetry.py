import json

import httpx

from backend.telemetry import export_trace


def test_opt_in_export_contains_only_metadata(monkeypatch):
    monkeypatch.delenv("LANGFUSE_BASE_URL", raising=False)
    assert not export_trace({})
    for k, v in {
        "LANGFUSE_BASE_URL": "https://fixture.invalid",
        "LANGFUSE_SECRET_KEY": "test",
        "LANGFUSE_PROJECT_ID": "local",
    }.items():
        monkeypatch.setenv(k, v)
    row = {
        "id": "e" * 32,
        "status": "completed",
        "created": "2026-04-08T00:00:00+00:00",
        "state": {
            "model": "demo",
            "history": [],
            "usage": {"tokens": 0},
            "updated": "2026-04-08T00:00:01+00:00",
            "description": "private input",
        },
    }

    def handle(req):
        assert b"private input" not in req.content
        assert json.loads(req.content)["resourceSpans"]
        return httpx.Response(200)

    assert export_trace(row, httpx.MockTransport(handle))
    assert not export_trace(row, httpx.MockTransport(lambda req: httpx.Response(503)))
