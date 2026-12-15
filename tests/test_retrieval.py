from backend.retrieval import retrieve


def test_citations_and_threshold():
    assert retrieve("") == []
    result = retrieve("processor authorization payment settlement", 2)
    assert result and result[0]["source"].startswith("payments")
    assert len({r["id"] for r in result}) == len(result)
    assert retrieve("consumer receipt rehearsal", 1, "history")[0]["kind"] == "history"
