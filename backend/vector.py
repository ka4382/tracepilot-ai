"""Full profile vector index with versioned section IDs and isolated semantic model tables."""

from functools import lru_cache

from sqlalchemy import text

from backend.db import connect
from backend.retrieval import chunks, semantic_vectors


@lru_cache
def index():
    engine = connect()
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.execute(
            text(
                "CREATE TABLE IF NOT EXISTS knowledge_vectors (id text PRIMARY KEY, kind text NOT NULL, embedding vector(192) NOT NULL)"
            )
        )
        for row in chunks():
            conn.execute(
                text(
                    "INSERT INTO knowledge_vectors VALUES (:id,:kind,CAST(:v AS vector)) ON CONFLICT (id) DO NOTHING"
                ),
                {"id": row["id"], "kind": row["kind"], "v": str(row["vector"])},
            )
    return engine


@lru_cache(maxsize=4)
def semantic_index(model_name: str):
    engine = connect()
    vectors = semantic_vectors(model_name, 384)
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS semantic_knowledge_vectors (
                    id text NOT NULL,
                    model text NOT NULL,
                    kind text NOT NULL,
                    embedding vector(384) NOT NULL,
                    PRIMARY KEY (id, model)
                )
                """
            )
        )
        for row in chunks():
            conn.execute(
                text(
                    """
                    INSERT INTO semantic_knowledge_vectors (id, model, kind, embedding)
                    VALUES (:id, :model, :kind, CAST(:v AS vector))
                    ON CONFLICT (id, model) DO NOTHING
                    """
                ),
                {
                    "id": row["id"],
                    "model": model_name,
                    "kind": row["kind"],
                    "v": str(vectors[row["id"]]),
                },
            )
    return engine


def nearest(vector, kind):
    ids = [c["id"] for c in chunks() if c["kind"] == kind]
    with index().connect() as conn:
        return list(
            conn.execute(
                text(
                    "SELECT id FROM knowledge_vectors WHERE kind=:kind AND id=ANY(:ids) AND (embedding <=> CAST(:v AS vector))<0.88 ORDER BY embedding <=> CAST(:v AS vector), id"
                ),
                {"kind": kind, "ids": ids, "v": str(vector)},
            ).scalars()
        )


def nearest_semantic(vector, kind, model_name: str):
    if len(vector) != 384:
        raise ValueError(f"Expected 384-dim semantic vector, got {len(vector)}")
    ids = [c["id"] for c in chunks() if c["kind"] == kind]
    with semantic_index(model_name).connect() as conn:
        return list(
            conn.execute(
                text(
                    """
                    SELECT id FROM semantic_knowledge_vectors
                    WHERE kind=:kind AND model=:model AND id=ANY(:ids)
                      AND (embedding <=> CAST(:v AS vector)) < 0.88
                    ORDER BY embedding <=> CAST(:v AS vector), id
                    """
                ),
                {"kind": kind, "model": model_name, "ids": ids, "v": str(vector)},
            ).scalars()
        )
