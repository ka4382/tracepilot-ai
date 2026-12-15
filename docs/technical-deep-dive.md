# TracePilot AI — Technical Deep Dive

## 1. Execution Profiles & Durable State

TracePilot supports two verified deployment profiles sharing one SQLAlchemy Core contract (`backend/db.py`, `backend/runtime.py`):
- **Local Demo (`8000`):** FastAPI serves the static Next.js export (`frontend/out`), executes `asyncio` investigations on SQLite WAL, and calls local read-only tools.
- **Full Distributed Stack (`8010`):** Docker Compose runs PostgreSQL 16 + `pgvector`, Redis 7, FastAPI (`api`), Celery (`worker`), and scoped **MCP stdio** child processes (`mcp_server/server.py`).

Every LangGraph node transition calls `runtime.change()`, atomically incrementing `investigations.version` (optimistic concurrency) and inserting an ordered `events` row in one SQL transaction—supporting SSE stream resume (`Last-Event-ID`), 90s lease recovery, cancel, and resume from the last committed `phase`.

## 2. Live LLM Integration, Replanning & Citation Gate

`backend/providers.py` supports `gemini`, `openai`, `ollama`, and `demo` modes with zero silent fallback:
- **Structured Outputs & Retries:** Uses `generationConfig.responseJsonSchema = Decision.model_json_schema()` for Gemini (`json_object` for OpenAI/Ollama), strips accidental Markdown fences, executes 1 bounded schema-repair retry on validation error, honors `Retry-After` / exponential backoff on `429/502/503/504`, and extracts `input_tokens`, `output_tokens`, and `tokens`.
- **Replanning State:** Every step passes `allowed`, `remaining_budget`, `completed_tools`, `tool_history`, `prior_hypotheses`, and collected `evidence`, instructing the model to inspect runtime observations rather than guessing from titles and to replan if new evidence contradicts an earlier hypothesis (verified live in `TF-081` and `TF-071`).
- **Grounding Gate (`backend/graph.py:report`):** Rejects hallucinated IDs, requires primary runtime observations (`log`/`metric`/`change`/`dependency`), and enforces `abstain` whenever `contradicting` is non-empty or `insufficient_evidence` is true (plus `>= 2` primary citations in live mode, or `procedures.json` corroboration in `demo` mode).

## 3. Hybrid Lexical + Neural Retrieval (`v002` Migration)

`backend/retrieval.py` supports both offline `hashing` (`blake2b` 192-dim) and optional `sentence-transformers` (`all-MiniLM-L6-v2`, 384-dim) with disk caching (`.runtime/embedding_cache/<model>_<corpus_sha>.json`) and strict model/dimension checks so incompatible vectors never mix. `migrations/versions/v002_semantic_vectors.py` adds a dedicated `semantic_knowledge_vectors (id, model, kind, embedding vector(384))` table in PostgreSQL.

Across 24 labelled queries (`10` lexical, `14` synonym-heavy semantic):
- `hybrid_neural` (`BM25 + all-MiniLM-L6-v2` RRF) achieved **Recall@3 `0.958`**, **MRR `0.868`**, and **Semantic Recall@3 `0.929`** at `14.91 ms` mean latency—outperforming `hybrid_hashing` (`0.750` Recall@3, `0.712` MRR, `0.571` Semantic Recall@3, `0.18 ms`).

## 4. Empirical Findings: 43-Case Held-Out Live Benchmark

Evaluated with `gemini-3.5-flash-lite` across all 43 held-out cases (`20 v1` + `23 v2` challenging cases = `129/129` trials via resumable JSONL checkpointing at 12 RPM):
- **RAG (`93.0%` Top-1, `95.3%` Top-3, `0.937` Macro F1, `100%` abstention, `69,748` tokens)** beat **Single pass (`86.0%` Top-1, `58,776` tokens)** and **Agent (`74.4%` Top-1, `88.4%` Top-3, `100%` abstention, `145,887` tokens)**.
- **Root Cause of Agent Trade-off:** On small 5–8 record incident snapshots, `RAG` receives all observations plus runbooks in 1 prompt, whereas `Agent` averaged only `1.7` tool calls and occasionally called `finish` after 1 tool call (`search_logs` or `get_incident_timeline`) with only 1 cited observation or without fetching `get_service_metrics`, triggering conservative `abstain` on cases like `TF-064`, `TF-069`, `TF-072`, and `TF-073` even when `Top-3` held the right cause. This highlights when single-turn RAG is superior to multi-turn tool loops on small pre-filtered contexts versus large unindexed log corpora.
