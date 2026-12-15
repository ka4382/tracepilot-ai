# Evidence-Backed Resume Bullets & Interview Prep

Use these bullets only after reviewing the implementation and running the tests locally. Attribute AI-assisted engineering honestly if asked.

## Resume Bullet Points

- **Built TracePilot AI**, an autonomous incident investigation and root-cause analysis platform using **FastAPI, LangGraph, Pydantic v2, MCP, Hybrid RAG (BM25 + pgvector), and Next.js/TypeScript** across both lightweight SQLite and distributed PostgreSQL/Redis/Celery profiles.
- **Engineered a checkpointed LangGraph agent** (`triage -> plan -> collect -> report`) with optimistic-concurrency state/event transactions, 90s lease recovery, SSE streaming, bounded tool budgets, and an anti-hallucination citation gate that enforces abstention on contradicted or uncorroborated evidence.
- **Implemented live LLM adapters (Gemini, OpenAI, Ollama)** with structured JSON schema enforcement (`responseJsonSchema`), replanning context (`completed_tools`, `prior_hypotheses`, `remaining_budget`), `input_tokens`/`output_tokens` accounting, bounded retries, and strict zero-fallback failure reporting.
- **Hardened an MCP stdio tool boundary** isolating read-only fixture tools from database credentials and evaluator ground truth while gating isolated recovery checks (`simulator/checks.py`) behind explicit human approval.
- **Designed a family-disjoint 108-scenario, 30-family incident benchmark** (`v1` baseline + `v2` challenging red herrings, multi-service cascades, semantic contradictions, and unseen failure modes), exposing deterministic rule collapse (`1.000` on `v1` -> `0.348` Top-1 on `v2`) alongside 29 passing backend tests (87% coverage), Playwright E2E checks, and green GitHub Actions CI (`application` + Docker `compose`).

## Key Interview Questions & Topics to Practice

1. *Why separate `v1` and `v2` benchmarks and why did deterministic rules drop from 100% to 34.8%?* (Vocabulary coupling vs semantic reasoning, unseen causes, irrelevant deploys, and non-keyword contradictions.)
2. *How do you prevent the LLM from hallucinating citations or ignoring contradictions?* (Strict Pydantic schemas, `report()` ID existence checks, primary observation requirement, contradiction rejection, and abstention gate.)
3. *Why commit graph state + event rows in one SQL transaction?* (Eliminates split-brain SSE streams, enforces optimistic locking via `version`, and enables clean lease/cancel/resume.)
4. *What prevents prompt injection inside ingested logs from triggering remediation?* (Read-only MCP scope isolation, untrusted-data system prompt boundaries, and parent-enforced `TRACEPILOT_APPROVED_CHECK` human review gate.)
5. *What is verified vs remaining before multi-user production?* (Local & CI workflows verified; live LLM benchmark, hosted Langfuse ingestion, auth/tenant isolation, and learned neural embeddings remain.)

Avoid claiming production incident impact, live-model accuracy numbers before running `--live`, or reduced real-world MTTR.
