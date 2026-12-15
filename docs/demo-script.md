# TracePilot AI — Demonstration Scripts

## 1. 90-Second Recruiter Demo

1. **Launch & Overview (`0:00–0:20`):** Run `.\scripts\start.ps1` (with `demo` or live `gemini` in `.env`) and open `http://127.0.0.1:8000`. Point out the active provider/model pill (`LIVE MODEL · gemini/gemini-3.5-flash-lite` or `DEMO MODE`), live incident counts, and the 108-scenario library. Click **Investigate sample (`TF-001`)**.
2. **Investigation Workspace (`0:20–0:50`):** Show the SSE **Execution timeline**, **Latest planner rationale**, **Tool call statistics**, and **Tokens (`in / out`)**. Expand `request trace` (`3000 ms` connection wait vs `4 ms` SQL) and `release manifest` (`pool_max 24 -> 2`).
3. **Report, Human Approval & Export (`0:50–1:15`):** Click **Open report**, click citation IDs to jump back to evidence, click **Approve recommendation** to run the isolated toy pool check (`Before 1 -> After 3 -> Expected 3`), and download the **Export JSON** audit artifact.
4. **Abstention & Evaluation (`1:15–1:30`):** Highlight `TF-081` / `TF-003` abstention on contradicted/sparse evidence, then open **Evaluation** to compare the **archived `gemini-3.5-flash-lite` 43-case live benchmark (`RAG 93.0%` vs `Single pass 86.0%` vs `Agent 74.4%`)** against the deterministic baseline (`65.1%` overall, `34.8%` on challenging `v2`).

## 2. Five-Minute Technical Walkthrough

1. **Orchestration & Persistence (`1:00`):** Walk through `backend/main.py` -> `backend/runtime.py` -> `backend/graph.py`. Explain transactional optimistic locking (`version` + `events` insert in `change()`), 90s lease recovery, and SSE cursor resume (`Last-Event-ID`).
2. **Live Adapters & Citation Gate (`1:00`):** Show `backend/providers.py` (`responseJsonSchema`, replanning prompt context, `Retry-After` backoff, `input_tokens`/`output_tokens`, zero silent fallback) and `backend/graph.py:report()` (ID verification, contradiction rejection, abstention).
3. **Hybrid Neural Retrieval & Migration (`1:00`):** Show `backend/retrieval.py`, `backend/vector.py`, and `migrations/versions/v002_semantic_vectors.py`. Discuss the 24-query ablation: `hybrid_neural` (`all-MiniLM-L6-v2` 384-dim + BM25 RRF) improved Semantic Recall@3 from `0.571 -> 0.929` (+35.8 pp) while preventing 192-dim/384-dim model mixing.
4. **MCP Security Boundary (`1:00`):** Show `backend/mcp_client.py` and `mcp_server/server.py` isolating read-only snapshot tools from credentials/labels and gating `run_approved_verification` on parent review approval.
5. **Honest Benchmark Insights (`1:00`):** Walk through `simulator/challenging.json` and `benchmarks/results/evaluation-report.md`—explaining why `RAG (93.0%)` outperformed `Agent (74.4%)` on small 5–8 row snapshots (`Agent` early stopping after ~1.7 tool calls vs RAG seeing runbooks + full observations in 1 call).
