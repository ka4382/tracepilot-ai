# Retrieval pipeline

Ingestion reads Markdown headings from data/knowledge and hashes source text into a versioned ID. A content change creates a new version after a process restart. Run snapshots preserve the previously cited text.

For term frequency f, document length L and mean length A, the BM25 contribution is IDF × 2.2f / (f + 1.2 × (0.25 + 0.75L/A)). A second ranker computes cosine similarity over 192-dimensional normalized hashed term vectors. The full profile persists these vectors in PostgreSQL and queries cosine distance through pgvector. Thresholds discard lexical misses and vector scores at or below 0.12. Each surviving ranking contributes 1/(60+rank). Merging by section ID removes duplicate hits.

The local encoder is lexical feature hashing. Synonym-heavy queries are a known weakness. A sentence-transformer or reranker would require measured gains and a versioned index migration. The two profiles share the same section IDs and retrieval evaluation. See [queries](../benchmarks/queries.json) and [retrieval code](../backend/retrieval.py).
