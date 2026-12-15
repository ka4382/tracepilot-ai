import asyncio

import httpx
import pytest

from backend.catalog import get_fixture
from backend.graph import build, initial, report
from backend.providers import ProviderError, decide


def setup(case="TF-001", budget=6):
    row = get_fixture(case)
    incident = {**row, "payload": {"budget": budget}}
    return initial(incident, "r"), row["evidence"]


@pytest.mark.parametrize(
    ("case", "budget", "expected"),
    [("TF-001", 6, "pool_capacity"), ("TF-001", 1, "abstain"), ("TF-003", 6, "abstain")],
)
def test_graph(case, budget, expected):
    state, rows = setup(case, budget)
    result = asyncio.run(build(rows).ainvoke(state))
    assert result["report"]["diagnosis"] == expected
    assert len(result["completed"]) == len(set(result["completed"])) <= budget
    assert set(result["report"]["citations"]) <= {r["id"] for r in rows}


def test_reject_unresolved_citation():
    state, _ = setup()
    state["hypotheses"] = [
        {"cause": "pool_capacity", "supporting": ["invented"], "contradicting": []}
    ]
    assert report(state)["diagnosis"] == "abstain"


@pytest.mark.parametrize("provider", ["gemini", "openai", "ollama"])
def test_provider_schema_retry(monkeypatch, provider):
    import json

    monkeypatch.setenv("GEMINI_API_KEY", "fixture")
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    state, _ = setup()
    state.update(provider=provider, model="fixture")
    raw = json.dumps({"tool": "search_logs", "query": "checkout", "hypotheses": []})
    calls = []

    def handle(req):
        calls.append(req)
        if len(calls) == 1:
            return httpx.Response(429)
        if provider == "gemini":
            data = {
                "candidates": [{"content": {"parts": [{"text": raw}]}}],
                "usageMetadata": {"totalTokenCount": 83},
            }
        else:
            data = {"choices": [{"message": {"content": raw}}], "usage": {"total_tokens": 83}}
        return httpx.Response(200, json=data)

    result, usage = asyncio.run(decide(state, transport=httpx.MockTransport(handle)))
    assert result.tool == "search_logs" and usage == {"tokens": 83, "retries": 1, "calls": 1}


def test_provider_failure():
    state, _ = setup()
    state.update(provider="ollama", model="fixture")
    with pytest.raises(ProviderError):
        asyncio.run(
            decide(state, transport=httpx.MockTransport(lambda req: httpx.Response(200, json={})))
        )


def test_reject_irrelevant_but_real_citations():
    state, rows = setup()
    state["evidence"] = rows
    state["hypotheses"] = [
        {
            "cause": "queue_capacity",
            "supporting": [e["id"] for e in rows if e["kind"] in ("log", "change")],
            "contradicting": [],
        }
    ]
    assert report(state)["diagnosis"] == "abstain"
