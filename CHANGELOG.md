# Changelog

## 0.3.0 · Real Gemini validation, neural retrieval & final portfolio release

- Validated live Gemini API execution (`gemini-3.5-flash-lite`) across real HTTP FastAPI investigations (`TF-001`, `TF-063`, `TF-071`, `TF-081`, `TF-003`), verifying dynamic tool selection, replanning on contradictions, citation grounding, isolated verification (`1 -> 3`), and abstention.
- Executed full 43-incident held-out live benchmark (`129/129` trials across `v1` and `v2`) via resumable JSONL checkpointing (`benchmarks/results/live/`): `RAG 93.0%` Top-1 (`95.7%` on `v2`), `Single pass 86.0%`, `Agent 74.4%` (`88.4%` Top-3, `100%` abstention).
- Added optional `sentence-transformers` (`all-MiniLM-L6-v2`, 384-dim) embeddings with disk caching, model/dimension guards, and `v002` pgvector migration; 24-query ablation showed Semantic Recall@3 rising from `57.1%` to `92.9%`.
- Removed subtle abstention wording hints from `v2` scenario titles and exposed the complete 30-class taxonomy equally to Single pass, RAG, and Agent.
- Updated `evaluation.png`, `README.md`, `docs/recruiter-overview.md`, `docs/demo-script.md`, `docs/technical-deep-dive.md`, `docs/interview/resume-bullets.md`, and `docs/known-limitations.md` with verified live metrics.

## 0.2.0 · Hydrogen takeover, live-adapter hardening, v2 benchmark & CI verification

- Upgraded live LLM adapters, introduced 48 challenging `v2` scenarios, fixed Actions CI (`v7` + `fetch-depth: 0`), polished UI, and verified fresh GitHub clone.

## 0.1.0 · local portfolio release (Codex)

- Initial FastAPI, LangGraph, MCP, hybrid BM25/pgvector RAG, SQLite/PostgreSQL, Next.js UI, 60 TicketFlow scenarios, and learning materials.
