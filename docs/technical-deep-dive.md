# TracePilot AI — Technical Deep Dive

## 1. System Architecture & Execution Profiles

TracePilot runs under two verified deployment profiles sharing one backend contract (`backend/db.py`, `backend/runtime.py`):

- **Local Demo Profile (`8000`):** FastAPI serves the static Next.js export (`frontend/out`) from the same origin, executes investigations via `asyncio` background tasks against SQLite (WAL mode + `PRAGMA foreign_keys=ON`), and invokes read-only tools in-process.
- **Full Distributed Profile (`8010`):** Docker Compose runs PostgreSQL 16 + `pgvector`, Redis 7, FastAPI API (`api`), Celery worker (`worker`), and per-investigation **MCP stdio** child processes (`mcp_server/server.py`).

## 2. LangGraph Orchestration & Durable Checkpointing

`backend/graph.py` defines a bounded 4-node `StateGraph`:

```
START --(phase)--> triage -> plan --(collect|report)--> collect -> plan
                                                    \--> report -> END
```

- **Optimistic Concurrency & Event Sourcing (`backend/runtime.py`):** Every node update calls `change()`, which performs an atomic `UPDATE investigations SET ... WHERE id = :id AND version = :version` alongside an `INSERT INTO events` in one SQL transaction. Concurrent writers receive `Conflict` (`409`).
- **Lease Recovery & Cancel/Resume:** Running investigations acquire a 90-second `lease_until`. A background sweeper (`backend/main.py:recover`) re-dispatches expired leases from their last committed `phase`.

## 3. Live LLM Adapters & Evidence Grounding

`backend/providers.py` supports four explicit modes: `demo`, `gemini`, `openai`, and `ollama`.

- **Zero Silent Fallback:** When `TRACEPILOT_PROVIDER != "demo"`, failures (missing credentials, HTTP errors after bounded retries, invalid JSON schema) raise `ProviderError` and mark the investigation `failed` with the error recorded on the timeline.
- **Replanning Context:** Each `plan` call supplies `allowed` tools, `remaining_budget`, `completed_tools`, `tool_history`, `prior_hypotheses`, and collected `evidence`, instructing the model to refine or drop hypotheses when disconfirming evidence appears.
- **Gemini Structured Output & Token Tracking:** Uses `generationConfig.responseMimeType = "application/json"` with `responseJsonSchema = Decision.model_json_schema()`, strips accidental markdown fences, performs 1 bounded schema-repair retry on validation errors, honors `Retry-After` / exponential backoff on `429/502/503/504`, and records `input_tokens`, `output_tokens`, `tokens`, and `retries`.
- **Grounding Gate (`backend/graph.py:report`):** Rejects any hypothesis citing non-existent evidence IDs or lacking primary runtime observations (`log`/`metric`/`change`/`dependency`). In `demo` mode, requires `procedures.json` signal corroboration; in `live` mode, supports paraphrased and novel causes requiring `>= 2` distinct supporting observations, `insufficient_evidence == false`, and zero `contradicting` citations.

## 4. Hybrid Retrieval & Scoped MCP Boundary

- **Hybrid RAG (`backend/retrieval.py`, `backend/vector.py`):** Splits `data/knowledge/*.md` by `##` headings, assigns SHA-256 content-versioned IDs (`doc-{stem}-{i}-{hash}`), computes BM25 lexical scores and 192-dim signed `blake2b` cosine similarity (in-memory or `pgvector` `<=>` distance), discards weak matches (`<= 0.12`), and merges rankings with Reciprocal Rank Fusion (`1 / (60 + rank)`).
- **MCP Isolation (`backend/mcp_client.py`, `mcp_server/server.py`):** Launches `mcp_server.server` over stdio with a temporary `TRACEPILOT_SCOPE` JSON file and minimal env vars—never passing API keys, database URLs (unless `TRACEPILOT_VECTOR=postgres`), or `benchmarks/labels.json`.

## 5. Benchmark Integrity (`v1` vs `v2`)

`simulator/generate.py` deterministically builds **108 scenarios across 30 cause families** (`seed=31`), strictly asserting zero family overlap between `dev` and `test` splits:

- **`v1` (60 cases: 40 dev, 20 test):** Clean templates where deterministic keyword rules score `1.000` Top-1 (`0.17 ms` Single-pass, `0.41 ms` RAG, `16.40 ms` Agent).
- **`v2` (48 challenging cases: 25 dev, 23 test):** Paraphrased symptoms, irrelevant deploys, 6 unseen cause families, multi-service cascades, noisy distractor logs, incomplete telemetry, false alerts, and semantic contradictions without keyword triggers. Deterministic rules drop to **`0.348` Top-1** (`0.043` Macro F1, `0.00` citation recall) on `v2` test, eliminating vocabulary-coupling inflation.

## 6. Observability & Production Readiness Assessment

- **Observability:** Structured JSON access logs (`X-Correlation-ID`), Prometheus `/metrics` (`tracepilot_incidents`, `tracepilot_tokens`, `tracepilot_input_tokens`, `tracepilot_output_tokens`, `tracepilot_tool_calls`), SSE timeline, and metadata-only Langfuse OTLP export (`backend/telemetry.py`, tested with HTTP test doubles; hosted Langfuse unverified).
- **Suitability Matrix:**
  - *Local developer use & Single-user portfolio demo:* **Ready** (loopback-bound, CSRF origin check, bounded uploads, secret redaction).
  - *Public internet demo / Multi-user production:* **Not ready without hardening**—requires user authentication, tenant/row-level authorization, per-user rate/token budgets, external secret manager, TLS termination, and live LLM evaluation.
