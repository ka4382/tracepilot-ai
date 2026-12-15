import pytest


@pytest.fixture(autouse=True)
def _isolate_unit_test_env(monkeypatch):
    """Keep unit tests deterministic even when a local .env enables a live provider."""
    monkeypatch.setenv("TRACEPILOT_PROVIDER", "demo")
    monkeypatch.setenv("TRACEPILOT_MODEL", "ticketflow-rules-v1")
    monkeypatch.setenv("TRACEPILOT_TOOLS", "local")
    monkeypatch.setenv("TRACEPILOT_QUEUE", "local")
    monkeypatch.setenv("TRACEPILOT_EMBEDDINGS", "hashing")
    monkeypatch.delenv("TRACEPILOT_VECTOR", raising=False)
