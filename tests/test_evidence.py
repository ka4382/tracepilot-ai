from backend.catalog import observations, scenarios


def test_snapshot_context_and_frozen_eval():
    rows = observations("TF-001", "booking", ["trace_id=rq-012 elapsed_ms=42"])
    change = next(r for r in rows if r["kind"] == "change")
    assert "- pool_max = 24\n+ pool_max = 2" in change["text"]
    assert "PostgreSQL reservation ledger" in next(
        r["text"] for r in rows if r["kind"] == "dependency"
    )
    assert rows[-1]["request_id"] == "rq-012"
    assert all(r["request_id"] for r in rows if r["kind"] == "log")
    assert all("@@" not in r["text"] for r in scenarios()[0]["evidence"])
