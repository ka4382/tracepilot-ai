# TracePilot AI — Recruiter & Hiring Manager Overview

**One-line summary:** An evidence-grounded autonomous AI incident investigation and root-cause analysis platform built with FastAPI, LangGraph, MCP, Hybrid RAG (BM25 + pgvector), PostgreSQL/SQLite, Redis/Celery, and Next.js.

## 30-Second Explanation

When a production checkout fails, on-call engineers waste critical minutes hunting across logs, metrics, recent deploys, and runbooks—and naive AI assistants often hallucinate plausible-sounding guesses. **TracePilot AI** runs a bounded, checkpointed **LangGraph** investigation agent over scoped read-only **MCP** tools and a hybrid **BM25 + vector** runbook index. Every diagnosis must cite verified observation IDs or automatically **abstain** when evidence is incomplete or contradicted, then pauses for **human approval** before executing an isolated recovery check.

## 90-Second Demonstration Highlights

1. **Zero-hallucination evidence grounding:** In `TF-001`, the agent correlates a 3,000 ms connection checkout wait with a release diff reducing `pool_max` from 24 to 2, links both citation IDs directly to the evidence inspector, and runs an isolated verification check (`1 -> 3` passing checkouts) after operator approval.
2. **Conservative abstention:** In `TF-003` or custom incomplete log uploads, the grounding gate detects missing corroboration or contradictions and outputs `abstain` instead of guessing.
3. **Resilient agent execution:** Each LangGraph step (`triage -> plan -> collect -> report`) commits its checkpoint and timeline event in a single optimistic-concurrency SQL transaction, supporting SSE live streaming, lease recovery, cancellation, and resume.
4. **Honest benchmark discipline:** A 108-scenario, 30-family dataset strictly separates family-disjoint `dev` and `test` splits (`v1` baseline vs `v2` challenging red herrings, multi-service cascades, semantic contradictions, and unseen failure modes) and separates deterministic test-double baselines from live LLM runs.

## Verified Engineering Evidence

| Area | Verified Evidence |
|---|---|
| Backend & API | FastAPI, Pydantic v2 strict schemas, Alembic migrations, SQLite + PostgreSQL/pgvector, Redis + Celery |
| Automated Quality | 29 backend tests passing (87% statement coverage), Ruff + mypy strict checks, ESLint + TypeScript build |
| Browser E2E | Desktop (1440x980) and mobile (390x844) Playwright workflows against live uvicorn + SQLite |
| GitHub Actions CI | Both `application` (lint, pytest, smoke benchmark, Next.js build, Playwright) and `compose` (pgvector, Redis, Celery, MCP) jobs passing on `ubuntu-latest` |
| External Checks Pending | Live Gemini/OpenAI/Ollama evaluation (requires configured API key or local Ollama model) and hosted Langfuse ingestion |
