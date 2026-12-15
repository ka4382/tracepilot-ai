# Evidence-Backed Resume Bullets & Interview Prep

Use these bullets only after reviewing the implementation and reproducing the commands locally. Attribute AI-assisted engineering honestly when asked.

## Resume Bullet Points

- **Built TracePilot AI**, an autonomous incident investigation and root-cause analysis platform using **FastAPI, LangGraph, Pydantic v2, MCP, Hybrid RAG (BM25 + Sentence Transformers / pgvector), and Next.js/TypeScript** across SQLite and PostgreSQL/Redis/Celery profiles.
- **Engineered a checkpointed LangGraph agent** (`triage -> plan -> collect -> report`) with optimistic-concurrency SQL state/event transactions, 90s lease recovery, SSE streaming, scoped **MCP stdio** tool isolation, and a citation-grounding gate enforcing abstention on contradicted or uncorroborated evidence.
- **Integrated and benchmarked live Gemini (`gemini-3.5-flash-lite`), OpenAI, and Ollama adapters** with structured JSON schema enforcement (`responseJsonSchema`), replanning context, input/output token tracking, and resumable JSONL evaluation across **108 family-disjoint incidents (30 families)**—finding RAG achieved **93.0% Top-1 (95.7% on challenging `v2`)** vs Single pass (**86.0%**) and Agent (**74.4% Top-1 / 88.4% Top-3 / 100% abstention**).
- **Upgraded hybrid retrieval with optional `all-MiniLM-L6-v2` semantic embeddings**, model-scoped disk caching, and Alembic `v002` pgvector migration—boosting **Semantic Recall@3 from 57.1% to 92.9%** and **MRR from 0.712 to 0.868** across a 24-query ablation benchmark.
- **Verified production-grade engineering quality** via **32 backend tests (86% coverage)**, Ruff/mypy strict checks, desktop/mobile Playwright E2E suites, Docker Compose smoke tests, and green **GitHub Actions CI (`application` + `compose`)**.

## Key Interview Questions & Topics to Practice

1. *Why did RAG (93.0%) outperform the Agent (74.4%) on your 43-case live benchmark?* (Explain snapshot size 5–8 rows vs large log stores, early stopping after `1.7` tool calls hitting the `>= 2` citation gate even when Top-3 was `88.4%`, and 2.1x token/2.5x latency trade-offs.)
2. *How much did Sentence Transformers improve retrieval and what was the latency trade-off?* (`all-MiniLM-L6-v2` + BM25 RRF raised Semantic Recall@3 `0.571 -> 0.929` and MRR `0.712 -> 0.868` at ~15 ms vs 0.18 ms offline hashing, with `v002` pgvector isolation preventing dimension mixing.)
3. *How do you prevent benchmark contamination and keyword shortcuts?* (Family-disjoint `dev`/`test` splits, neutral pager titles, `v2` non-keyword contradictions and unseen causes dropping deterministic rules from `1.000` -> `0.348`.)
4. *How do you verify agent safety and prevent prompt injection?* (Read-only `TRACEPILOT_SCOPE` MCP isolation, untrusted-data prompt framing, strict citation-ID existence checks, and parent-enforced human approval before isolated toy checks.)
5. *What remains before multi-user production deployment?* (User authentication, tenant isolation, per-user API quotas, hosted Langfuse ingestion verification, and TLS termination.)
