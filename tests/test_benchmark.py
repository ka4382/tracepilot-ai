from benchmarks.evaluate import _select_smoke_labels, metrics, quantile, retrieval_eval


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
    assert result["queries"] == 10
    assert 0 < result["mrr"] <= result["recall_at_3"] <= 1
