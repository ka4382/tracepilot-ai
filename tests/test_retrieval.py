import json
from types import SimpleNamespace

import pytest

from backend import retrieval
from backend.retrieval import embedding_config, retrieve, semantic_vectors


def test_citations_and_threshold():
    assert retrieve("") == []
    result = retrieve("processor authorization payment settlement", 2)
    assert result and result[0]["source"].startswith("payments")
    assert len({r["id"] for r in result}) == len(result)
    assert retrieve("consumer receipt rehearsal", 1, "history")[0]["kind"] == "history"


def test_retrieval_ablation_modes_and_model_isolation():
    lex = retrieve("processor authorization payment settlement", 3, mode="lexical", embedder="hashing")
    vec = retrieve("processor authorization payment settlement", 3, mode="vector", embedder="hashing")
    assert lex and vec
    assert embedding_config("hashing") == ("hashing", "blake2b-192", 192)
    assert embedding_config("sentence-transformers", "all-MiniLM-L6-v2") == (
        "sentence-transformers",
        "all-MiniLM-L6-v2",
        384,
    )
    with pytest.raises(ValueError):
        embedding_config("unknown-provider")


def test_semantic_embedding_cache_and_dimension_guard(tmp_path, monkeypatch):
    class FakeArray:
        def __init__(self, data):
            self._data = data

        def tolist(self):
            return self._data

    class FakeST:
        def __init__(self, dim=384):
            self.dim = dim
            self.calls = 0

        def encode(self, texts, normalize_embeddings=True):
            self.calls += 1
            return [FakeArray([1.0 / (self.dim**0.5)] * self.dim) for _ in texts]

    fake = FakeST(384)
    monkeypatch.setattr(retrieval, "ROOT", tmp_path)
    (tmp_path / "data/knowledge").mkdir(parents=True)
    (tmp_path / "data/knowledge/payments.md").write_text(
        "# Payments\n\n## Idempotency\nCheck payment keys before charging.\n", encoding="utf-8"
    )
    retrieval.chunks.cache_clear()
    semantic_vectors.cache_clear()
    retrieval._encode_query_st.cache_clear()
    monkeypatch.setattr(retrieval, "_load_st_model", lambda name: fake)

    first = semantic_vectors("fake-minilm", 384)
    assert fake.calls == 1
    assert len(first) == 1
    semantic_vectors.cache_clear()
    second = semantic_vectors("fake-minilm", 384)
    assert fake.calls == 1  # served from disk cache
    assert second == first

    hits = retrieve("check payment keys", 2, mode="hybrid", embedder="sentence-transformers", st_model="fake-minilm")
    assert hits and hits[0]["source"].startswith("payments")

    # Wrong dimension must raise rather than silently mix incompatible vectors
    bad_model = FakeST(192)
    monkeypatch.setattr(retrieval, "_load_st_model", lambda name: bad_model)
    semantic_vectors.cache_clear()
    (tmp_path / ".runtime/embedding_cache").mkdir(parents=True, exist_ok=True)
    for p in (tmp_path / ".runtime/embedding_cache").glob("*.json"):
        p.write_text(json.dumps({"model": "other", "dim": 192, "vectors": {}}), encoding="utf-8")
    with pytest.raises(ValueError):
        semantic_vectors("bad-model", 384)
    retrieval.chunks.cache_clear()
    semantic_vectors.cache_clear()
    retrieval._encode_query_st.cache_clear()
    assert isinstance(SimpleNamespace(ok=True).ok, bool)
