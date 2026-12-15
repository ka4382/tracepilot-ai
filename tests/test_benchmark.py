import asyncio
import json

from benchmarks import evaluate
from benchmarks.evaluate import (
    _select_smoke_labels,
    estimate_budget,
    metrics,
    quantile,
    retrieval_eval,
)


def test_wrong_positive_and_abstention():
    base = {
        "calls": 0,
        "successful_calls": 0,
        "input_tokens": 10,
        "output_tokens": 5,
        "tokens": 15,
        "retries": 0,
        "verification": None,
        "error": None,
        "elapsed_ms": 1,
    }
    result = metrics(
        [
            {
                **base,
                "truth": "abstain",
                "diagnosis": "x",
                "top3": ["x"],
                "citations": ["bad"],
                "expected": [],
            },
            {
                **base,
                "truth": "y",
                "diagnosis": "y",
                "top3": ["y"],
                "citations": ["good"],
                "expected": ["good"],
            },
        ]
    )
    assert result["top1"] == result["false_diagnosis"] == result["citation_precision"] == 0.5
    assert result["citation_recall"] == 1
    assert result["tool_success"] is None
    assert result["correct_abstention"] == 0
    assert result["input_tokens"] == 20 and result["output_tokens"] == 10 and result["tokens"] == 30
    assert quantile([3, 2, 1], 0.5) == 2


def test_smoke_label_selection_covers_both_tiers():
    labels = [
        {"id": "TF-001", "tier": "v1", "cause": "pool_capacity"},
        {"id": "TF-003", "tier": "v1", "cause": "abstain"},
        {"id": "TF-061", "tier": "v2", "cause": "pool_capacity"},
        {"id": "TF-076", "tier": "v2", "cause": "abstain"},
    ]
    picked = _select_smoke_labels(labels)
    assert [x["id"] for x in picked] == ["TF-001", "TF-003", "TF-061", "TF-076"]


def test_labelled_retrieval_queries():
    result = retrieval_eval()
    assert result["queries"] == 24
    assert 0 < result["mrr"] <= result["recall_at_3"] <= result["recall_at_5"] <= 1


def test_checkpoint_resume_prevents_duplicate_calls(tmp_path, monkeypatch):
    ckpt = tmp_path / "checkpoint.jsonl"
    ckpt.write_text(
        json.dumps(
            {
                "id": "TF-001",
                "tier": "v1",
                "challenge_type": "baseline",
                "system": "Single pass",
                "truth": "pool_capacity",
                "expected": [],
                "diagnosis": "pool_capacity",
                "top3": ["pool_capacity"],
                "citations": [],
                "calls": 0,
                "successful_calls": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "tokens": 0,
                "retries": 0,
                "elapsed_ms": 1.0,
                "verification": True,
                "error": None,
                "error_detail": None,
                "model": "ticketflow-rules-v1",
                "provider": "demo",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    called = []
    orig = evaluate.evaluate

    async def spy(system, case, truth, live):
        called.append((case["id"], system))
        return await orig(system, case, truth, live)

    monkeypatch.setattr(evaluate, "evaluate", spy)
    summary, records = asyncio.run(
        evaluate.run(split="test", smoke=True, live=False, suite="v1", checkpoint_path=ckpt)
    )
    assert ("TF-001", "Single pass") not in called
    assert summary["status"] == "complete"
    assert len(records) == 6
    assert estimate_budget(10)["expected_llm_calls"] == 65
