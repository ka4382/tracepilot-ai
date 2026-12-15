"""Section-aware BM25, hashed-vector, and optional SentenceTransformer retrieval with RRF."""

import json
import os
import re
from collections import Counter
from functools import lru_cache
from hashlib import blake2b, sha256
from math import log, sqrt

from backend.catalog import ROOT

DEFAULT_ST_MODEL = "all-MiniLM-L6-v2"


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def embedding(tokens):
    vector = [0.0] * 192
    for term in tokens:
        key = int.from_bytes(blake2b(term.encode(), digest_size=4).digest(), "big")
        vector[key % 192] += 1 if key % 2 == 0 else -1
    norm = sqrt(sum(n * n for n in vector)) or 1
    return [n / norm for n in vector]


def embedding_config(embedder=None, st_model=None):
    provider = (embedder or os.getenv("TRACEPILOT_EMBEDDINGS", "hashing")).strip().lower()
    if provider == "hashing":
        return "hashing", "blake2b-192", 192
    if provider in ("sentence-transformers", "semantic", "st"):
        model_name = (st_model or os.getenv("TRACEPILOT_EMBEDDING_MODEL", DEFAULT_ST_MODEL)).strip()
        return "sentence-transformers", model_name, 384
    raise ValueError(f"Unsupported embedding provider: {provider}")


@lru_cache(maxsize=4)
def _load_st_model(model_name: str):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "Sentence Transformers not installed. Run: pip install -r requirements-semantic.txt"
        ) from exc
    return SentenceTransformer(model_name)


@lru_cache(maxsize=256)
def _encode_query_st(model_name: str, query: str) -> tuple[float, ...]:
    model = _load_st_model(model_name)
    vec = model.encode([query], normalize_embeddings=True)[0]
    return tuple(float(x) for x in vec.tolist())


@lru_cache
def chunks():
    rows = []
    for file in sorted((ROOT / "data/knowledge").glob("*.md")):
        raw = file.read_text(encoding="utf-8")
        version = sha256(raw.encode()).hexdigest()[:12]
        for i, section in enumerate(raw.split("\n## ")[1:], 1):
            text = section.strip()
            tokens = words(text)
            rows.append(
                {
                    "id": f"doc-{file.stem}-{i}-{version}",
                    "source": f"{file.name} §{i}",
                    "kind": "history" if file.stem == "history" else "document",
                    "service": "TicketFlow",
                    "at": "knowledge v1",
                    "text": text,
                    "tokens": tokens,
                    "vector": embedding(tokens),
                }
            )
    return rows


def _corpus_fingerprint(corpus) -> str:
    joined = "|".join(row["id"] for row in corpus)
    return sha256(joined.encode("utf-8")).hexdigest()[:12]


@lru_cache(maxsize=8)
def semantic_vectors(model_name: str, expected_dim: int = 384) -> dict[str, list[float]]:
    all_rows = chunks()
    corpus_hash = _corpus_fingerprint(all_rows)
    safe_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", model_name)
    cache_dir = ROOT / ".runtime/embedding_cache"
    cache_path = cache_dir / f"{safe_name}_{corpus_hash}.json"
    cached: dict[str, list[float]] = {}
    if cache_path.exists():
        payload = json.loads(cache_path.read_text(encoding="utf-8"))
        if payload.get("model") == model_name and payload.get("dim") == expected_dim:
            cached = {
                k: v
                for k, v in payload.get("vectors", {}).items()
                if isinstance(v, list) and len(v) == expected_dim
            }
    missing = [row for row in all_rows if row["id"] not in cached]
    if missing:
        model = _load_st_model(model_name)
        encoded = model.encode([row["text"] for row in missing], normalize_embeddings=True)
        for row, vec in zip(missing, encoded):
            values = [float(x) for x in vec.tolist()]
            if len(values) != expected_dim:
                raise ValueError(
                    f"Model {model_name} produced dim {len(values)}; expected {expected_dim}"
                )
            cached[row["id"]] = values
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(
            json.dumps(
                {
                    "provider": "sentence-transformers",
                    "model": model_name,
                    "dim": expected_dim,
                    "corpus_hash": corpus_hash,
                    "vectors": cached,
                }
            ),
            encoding="utf-8",
        )
    return cached


def _dot(a, b) -> float:
    return sum(x * y for x, y in zip(a, b))


def retrieve(query, k=4, kind="document", mode="hybrid", embedder=None, st_model=None):
    corpus = [r for r in chunks() if r["kind"] == kind]
    terms = set(words(query))
    if not query.strip() or not corpus:
        return []
    provider, model_name, dim = embedding_config(embedder, st_model)

    bm_scores: dict[str, float] = {}
    if mode in ("hybrid", "lexical") and terms:
        avg = sum(len(r["tokens"]) for r in corpus) / len(corpus)
        for r in corpus:
            freq = Counter(r["tokens"])
            bm = 0.0
            for term in terms & freq.keys():
                df = sum(term in doc["tokens"] for doc in corpus)
                bm += (
                    log(1 + (len(corpus) - df + 0.5) / (df + 0.5))
                    * freq[term]
                    * 2.2
                    / (freq[term] + 1.2 * (0.25 + 0.75 * len(r["tokens"]) / avg))
                )
            bm_scores[r["id"]] = bm

    vector_order: list[str] = []
    if mode in ("hybrid", "vector"):
        if provider == "hashing":
            qvec = embedding(terms) if terms else [0.0] * 192
            if os.getenv("TRACEPILOT_VECTOR") == "postgres":
                from backend.vector import nearest

                vector_order = nearest(qvec, kind)
            else:
                cos_scores = {r["id"]: _dot(qvec, r["vector"]) for r in corpus}
                vector_order = sorted(
                    (key for key, cos in cos_scores.items() if cos > 0.12),
                    key=lambda key: -cos_scores[key],
                )
        else:
            qvec = list(_encode_query_st(model_name, query))
            if os.getenv("TRACEPILOT_VECTOR") == "postgres":
                from backend.vector import nearest_semantic

                vector_order = nearest_semantic(qvec, kind, model_name)
            else:
                doc_vecs = semantic_vectors(model_name, dim)
                cos_scores = {r["id"]: _dot(qvec, doc_vecs[r["id"]]) for r in corpus}
                vector_order = sorted(
                    (key for key, cos in cos_scores.items() if cos > 0.12),
                    key=lambda key: -cos_scores[key],
                )

    lexical_order = sorted(
        (key for key, score in bm_scores.items() if score > 0),
        key=lambda key: -bm_scores[key],
    )
    if mode == "lexical":
        ordered_ids = lexical_order[:k]
    elif mode == "vector":
        ordered_ids = vector_order[:k]
    else:
        fused: dict[str, float] = {}
        for ranking in (lexical_order, vector_order):
            for rank, key in enumerate(ranking, 1):
                fused[key] = fused.get(key, 0.0) + 1.0 / (60 + rank)
        ordered_ids = sorted(fused, key=lambda key: -fused[key])[:k]

    lookup = {r["id"]: r for r in corpus}
    return [
        {key: v for key, v in lookup[idx].items() if key not in ("tokens", "vector")}
        for idx in ordered_ids
        if idx in lookup
    ]
