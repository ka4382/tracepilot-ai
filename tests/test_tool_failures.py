import asyncio

from backend.catalog import get_fixture
from backend.tools import execute
from benchmarks import evaluate


def test_failed_read_is_one_attempt(monkeypatch):
    def fail(*args):
        raise TimeoutError("fixture timeout")

    monkeypatch.setattr(evaluate, "execute", fail)
    case = get_fixture("TF-001")
    trial = asyncio.run(
        evaluate.evaluate("Agent", case, {"cause": "pool_capacity", "evidence": []}, False)
    )
    assert trial["error"] == "TimeoutError"
    assert trial["calls"] == 1 and trial["successful_calls"] == 0
    assert evaluate.metrics([trial])["tool_success"] == 0


def test_log_search_orders_matching_rows():
    rows = get_fixture("TF-001")["evidence"]
    assert "checkout" in execute("search_logs", rows, "checkout")[0]["text"].lower()
    assert execute("retrieve_evidence", rows, "unknown") == []
