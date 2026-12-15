from benchmarks.evaluate import metrics, quantile, retrieval_eval


def test_wrong_positive_and_abstention():
    base = {
        "calls": 0,
        "successful_calls": 0,
        "tokens": 0,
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
    assert quantile([3, 2, 1], 0.5) == 2


def test_labelled_retrieval_queries():
    result = retrieval_eval()
    assert result["queries"] == 10
    assert 0 < result["mrr"] <= result["recall_at_3"] <= 1
