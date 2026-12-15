"""Section-aware BM25 and cosine search with reciprocal rank fusion."""

import os
import re
from collections import Counter
from functools import lru_cache
from hashlib import blake2b, sha256
from math import log, sqrt

from backend.catalog import ROOT


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def embedding(tokens):
    vector = [0.0] * 192
    for term in tokens:
        key = int.from_bytes(blake2b(term.encode(), digest_size=4).digest(), "big")
        vector[key % 192] += 1 if key % 2 == 0 else -1
    norm = sqrt(sum(n * n for n in vector)) or 1
    return [n / norm for n in vector]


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


def retrieve(query, k=4, kind="document"):
    corpus = [r for r in chunks() if r["kind"] == kind]
    terms = set(words(query))
    if not terms or not corpus:
        return []
    avg = sum(len(r["tokens"]) for r in corpus) / len(corpus)
    qvec = embedding(terms)
    scores = {}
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
        cosine = sum(a * b for a, b in zip(qvec, r["vector"]))
        scores[r["id"]] = (bm, cosine)
    vector_order = sorted(
        (key for key, (bm, cos) in scores.items() if cos > 0.12), key=lambda key: -scores[key][1]
    )
    if os.getenv("TRACEPILOT_VECTOR") == "postgres":
        from backend.vector import nearest

        vector_order = nearest(qvec, kind)
    fused: dict[str, float] = {}
    for ranking in (
        sorted((key for key in scores if scores[key][0] > 0), key=lambda key: -scores[key][0]),
        vector_order,
    ):
        for rank, key in enumerate(ranking, 1):
            fused[key] = fused.get(key, 0) + 1 / (60 + rank)
    lookup = {r["id"]: r for r in corpus}
    return [
        {key: v for key, v in lookup[idx].items() if key not in ("tokens", "vector")}
        for idx in sorted(fused, key=lambda key: -fused[key])[:k]
        if idx in lookup
    ]
