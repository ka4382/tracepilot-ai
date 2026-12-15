# TracePilot AI — Demonstration Scripts

## 1. 90-Second Recruiter Demo

1. **Start locally (`.\scripts\setup.ps1` then `.\scripts\start.ps1`)** and open `http://127.0.0.1:8000`.
2. **Overview (`0:00–0:20`):** Point out the active mode badge (`DEMO MODE` vs `LIVE MODEL` with provider/model), live DB incident counts, and the 108-scenario library. Click **Investigate sample (`TF-001`)**.
3. **Investigation Workspace (`0:20–0:50`):** Show the real-time SSE **Execution timeline** (`queued -> started -> triage -> plan -> collect -> report`), **Tool call statistics** (`search_logs`, `inspect_supplied_diff`, `get_service_metrics`, `retrieve_runbooks`), and expand the cited `request trace` and `release manifest` to show exact request IDs and config diffs.
4. **Report, Human Review & Export (`0:50–1:15`):** Click **Open report**, trace citation chips back to the evidence inspector, click **Approve recommendation** to run the isolated toy recovery check (`Before 1 -> After 3 -> Expected 3`), and click **Export JSON**.
5. **Abstention & Evaluation (`1:15–1:30`):** Mention `TF-003` abstention on contradicted/sparse telemetry and show **Evaluation** separating deterministic test-double runs (`65.1%` across all 43 `v1+v2` held-out cases) from live LLM evaluation.

## 2. Five-Minute Technical Walkthrough

1. **Architecture & Persistence (`1:00`):** Walk through `backend/main.py` -> `backend/runtime.py` -> `backend/graph.py`. Explain why `change()` updates `investigations.version` (optimistic concurrency) and inserts into `events` in the same DB transaction (`db.py`), enabling crash/lease recovery and SSE cursor resume (`Last-Event-ID`).
2. **MCP Security Boundary (`1:00`):** Show `backend/mcp_client.py` and `mcp_server/server.py`. Explain that the MCP child process runs with a sanitized environment containing only a per-run `scope.json` and cannot access the DB, secrets, or benchmark `labels.json`. `run_approved_verification` requires an explicit parent-granted `TRACEPILOT_APPROVED_CHECK`.
3. **Hybrid RAG (`1:00`):** Show `backend/retrieval.py` and `backend/vector.py`. Explain section-aware SHA-256 content-versioned chunking, BM25 + 192-dim signed feature-hashing cosine search (in-memory or `pgvector` `<=>`), and Reciprocal Rank Fusion (`1/(60+rank)`).
4. **Live LLM Integration & Grounding (`1:00`):** Show `backend/providers.py` and `backend/graph.py:report()`. Explain structured JSON schema enforcement (`responseJsonSchema` on Gemini, `json_object` on OpenAI/Ollama), replanning state (`completed_tools`, `prior_hypotheses`, `remaining_budget`), bounded retries on 429/schema errors, and why `report()` validates citations and contradictions without silently falling back to demo rules.
5. **Benchmark Integrity (`1:00`):** Show `simulator/generate.py`, `simulator/challenging.json`, and `benchmarks/evaluate.py`. Explain how `v1` (`20/20` deterministic) exposed keyword coupling, whereas `v2` (`34.8%` deterministic Top-1) introduces paraphrased logs, irrelevant deploys, multi-service cascades, unseen causes, and semantic contradictions across strictly family-disjoint `dev`/`test` splits.
