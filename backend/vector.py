"""Full profile vector index with versioned section IDs."""

from functools import lru_cache

from sqlalchemy import text

from backend.db import connect
from backend.retrieval import chunks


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
