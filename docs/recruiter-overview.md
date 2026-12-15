# TracePilot AI — Recruiter & Hiring Manager Overview

**One-line summary:** An evidence-grounded autonomous AI incident investigation and root-cause analysis platform built with FastAPI, LangGraph, MCP, Hybrid RAG (BM25 + Sentence Transformers / pgvector), PostgreSQL/SQLite, Redis/Celery, and Next.js.

## 30-Second Explanation

When a production checkout fails, on-call engineers lose critical minutes hunting across logs, metrics, recent deploys, and runbooks—while naive LLM assistants hallucinate guesses. **TracePilot AI** runs a bounded, checkpointed **LangGraph** investigation agent over scoped read-only **MCP** tools and a hybrid **BM25 + neural/hashed vector** runbook index. Every diagnosis must pass an **anti-hallucination citation gate** (or automatically **abstain** when evidence is incomplete or contradicted), then pauses for **human approval** before executing an isolated recovery check.

## Verified Real-Model & Engineering Evidence

| Area | Verified Metric / Evidence |
|---|---|
| **Live LLM Evaluation (`gemini-3.5-flash-lite`)** | **43 held-out incidents (129/129 completed trials, 0 failures):** **RAG `93.0%` Top-1 (`95.7%` on `v2`, `0%` `v2` false diag)**, Single pass `86.0%`, Agent `74.4%` (`88.4%` Top-3, `100%` abstention) |
| **Neural Retrieval Ablation (24 queries)** | **`hybrid_neural` (`BM25 + all-MiniLM-L6-v2`):** **`0.958` Recall@3 / `0.868` MRR** (`0.929` Semantic Recall@3 vs `0.571` for offline `blake2b` hashing) |
| **Live Agentic Audit** | Verified distinct live tool sequences on `TF-001` (`pool_capacity` + approved check `1 -> 3`), `TF-063` (`partner_outage` cascade), `TF-071` (`connection_leak` multi-step diff correlation), and `TF-081` (replanning to `abstain` on contradictory audit) |
| **Dataset Integrity** | **108 scenarios across 30 family-disjoint families** (`65 dev`, `43 test`); deterministic rule double collapses `1.000` (`v1`) -> `0.348` (`v2`) |
| **Quality & CI** | **32 backend tests (`86%` coverage)**, Ruff + mypy clean, ESLint + Next.js static export, **2 Playwright E2E workflows**, and **green GitHub Actions CI (`application` + Docker `compose`)** |
| **Pending External Checks** | Hosted Langfuse OTLP ingestion (HTTP exporter verified with mock transport); multi-user authentication (single-operator loopback scope) |
