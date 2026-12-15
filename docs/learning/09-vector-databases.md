# Persisting a vector index

The full profile stores document vectors close to the retrieval query. The index stores section ID, kind and a vector(192). The database computes cosine distance and limits candidates to current document versions. The local profile uses equivalent in-memory scores.

## Follow the implementation

Open [backend/vector.py](../../backend/vector.py) and locate `nearest`. Follow the input through the code and compare the outcome.

> A query vector → section IDs with cosine distance below 0.88

## Failure to recognize

A change to vector dimensions requires migration. Stale document IDs must be removed or filtered after a content update.

## Interview practice

**Which distance operator is used?** pgvector's cosine distance operator, <=>.

**Does this implementation use approximate nearest neighbors?** It uses exact ranking over a small corpus. No ANN index is needed at this size.

**What would change at large scale?** Benchmark an HNSW or IVFFlat index, tune recall and manage index rebuilds.

## Exercise

Compare the local and PostgreSQL top-three IDs on a labelled query.

## Revision note

pgvector's cosine distance operator, <=>.
