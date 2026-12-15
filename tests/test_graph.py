import asyncio
import json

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
    monkeypatch.setenv("GEMINI_API_KEY", "fixture")
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    state, _ = setup()
    state.update(provider=provider, model="fixture", completed=["get_service_metrics"])
    raw = json.dumps(
        {
            "tool": "search_logs",
            "query": "checkout",
            "hypotheses": [],
            "rationale": "Checking booking logs next.",
        }
    )
    calls = []

    def handle(req):
        calls.append(req)
        payload = json.loads(req.content)
        if provider == "gemini":
            assert "responseJsonSchema" in payload["generationConfig"]
            user_prompt = json.loads(payload["contents"][0]["parts"][0]["text"])
        else:
            user_prompt = json.loads(payload["messages"][1]["content"])
        assert user_prompt["completed_tools"] == ["get_service_metrics"]
        assert user_prompt["remaining_budget"] == 6
        if len(calls) == 1:
            return httpx.Response(429)
        if provider == "gemini":
            data = {
                "candidates": [{"content": {"parts": [{"text": f"```json\n{raw}\n```"}]}}],
                "usageMetadata": {
                    "promptTokenCount": 60,
                    "candidatesTokenCount": 23,
                    "totalTokenCount": 83,
                },
            }
        else:
            data = {
                "choices": [{"message": {"content": raw}}],
                "usage": {"prompt_tokens": 60, "completion_tokens": 23, "total_tokens": 83},
            }
        return httpx.Response(200, json=data)

    result, usage = asyncio.run(decide(state, transport=httpx.MockTransport(handle)))
    assert result.tool == "search_logs"
    assert usage == {
        "tokens": 83,
        "input_tokens": 60,
        "output_tokens": 23,
        "retries": 1,
        "calls": 1,
    }


def test_provider_schema_self_correction_retry(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fixture")
    state, _ = setup()
    state.update(provider="gemini", model="gemini-2.5-flash")
    calls = []

    def handle(req):
        calls.append(json.loads(req.content))
        if len(calls) == 1:
            raw = json.dumps({"tool": "invalid_tool", "query": "x", "hypotheses": []})
        else:
            raw = json.dumps({"tool": "search_logs", "query": "checkout", "hypotheses": []})
        return httpx.Response(
            200,
            json={
                "candidates": [{"content": {"parts": [{"text": raw}]}}],
                "usageMetadata": {
                    "promptTokenCount": 40,
                    "candidatesTokenCount": 10,
                    "totalTokenCount": 50,
                },
            },
        )

    result, usage = asyncio.run(decide(state, transport=httpx.MockTransport(handle)))
    assert result.tool == "search_logs"
    assert usage["retries"] == 1
    assert usage["tokens"] == 100


def test_provider_failure(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fixture")
    state, _ = setup()
    state.update(provider="ollama", model="fixture")
    with pytest.raises(ProviderError):
        asyncio.run(
            decide(state, transport=httpx.MockTransport(lambda req: httpx.Response(200, json={})))
        )

    state.update(provider="gemini", model="models/gemini-3.5-flash-lite")
    with pytest.raises(ProviderError, match="RESOURCE_EXHAUSTED"):
        asyncio.run(
            decide(
                state,
                transport=httpx.MockTransport(
                    lambda req: httpx.Response(
                        400, json={"error": {"status": "RESOURCE_EXHAUSTED", "message": "Quota"}}
                    )
                ),
            )
        )

    state.update(provider="gemini", model="../bad")
    with pytest.raises(ProviderError, match="valid model"):
        asyncio.run(decide(state))

    state.update(provider="unknown", model="m")
    with pytest.raises(ProviderError, match="Unknown provider"):
        asyncio.run(decide(state))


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


def test_live_report_grounding_accepts_paraphrased_and_novel_causes():
    state, rows = setup()
    state.update(provider="gemini", model="gemini-2.5-flash", mode="LIVE MODEL")
    state["evidence"] = rows
    primary_ids = [e["id"] for e in rows if e["kind"] in ("log", "change")][:2]
    state["hypotheses"] = [
        {
            "cause": "novel_connection_starvation",
            "supporting": primary_ids,
            "contradicting": [],
            "summary": "Corroborated runtime wait and release reduction.",
            "confidence": "high",
        }
    ]
    out = report(state)
    assert out["diagnosis"] == "novel_connection_starvation"
    assert out["citations"] == primary_ids
    assert out["recommendation"] == "Corroborated runtime wait and release reduction."

    # Insufficient evidence flag from live planner forces abstention
    state["plan"] = {"insufficient_evidence": True}
    assert report(state)["diagnosis"] == "abstain"

    # Contradictions force abstention
    state["plan"] = {"insufficient_evidence": False}
    state["hypotheses"][0]["contradicting"] = [rows[0]["id"]]
    assert report(state)["diagnosis"] == "abstain"
