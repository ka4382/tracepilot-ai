# Acceptance checks

## Setup & Foundations (Codex Phases 0–3, 5–16)
- [x] Inspect repository, lock dependencies, define architecture & vertical slice
- [x] Build FastAPI CRUD, uploads, pagination, exports, SSE & metrics
- [x] Build bounded LangGraph, hybrid BM25 + pgvector RAG & scoped stdio MCP
- [x] Build durable optimistic-concurrency checkpoints, leases, cancel/resume & human review
- [x] Build 7-view Next.js console with desktop/mobile Playwright E2E coverage

## Phase 17 — Audit & Recovery
- [x] Independently verify 26 baseline backend tests, Ruff, mypy, Playwright & Docker stack
- [x] Audit LangChain absence, `report()` keyword coupling & benchmark leakage vectors

## Phase 18 — Real AI Integration
- [x] Upgrade Gemini `responseJsonSchema`, OpenAI/Ollama adapters, replanning prompt, input/output token tracking & bounded retries
- [x] Decouple live `report()` grounding from `procedures.json` substrings while preserving citation & contradiction checks
- [ ] Run live investigation & live benchmark against an authorized `GEMINI_API_KEY`, `OPENAI_API_KEY`, or local Ollama model (blocked: no credentials/Ollama on host)

## Phases 19–20 — Benchmark Integrity & Evaluation Separation
- [x] Expand dataset to 108 scenarios across 30 family-disjoint `dev`/`test` families (`v1` + 48 challenging `v2` cases)
- [x] Separate `benchmarks/results/deterministic/` from `benchmarks/results/live/` and generate comparison reports & SVGs

## Phases 21–25 — Publication, CI, UI, Docs & Deployment Readiness
- [x] Publish full commit history to `https://github.com/ka4382/tracepilot-ai` (`main`)
- [x] Fix and verify GitHub Actions CI (`application` and `compose` jobs both passing)
- [x] Surface active provider/model, token breakdown & live/deterministic benchmark split in UI; capture 4 screenshots
- [x] Publish recruiter-ready `README.md`, `docs/recruiter-overview.md`, `docs/demo-script.md`, `docs/technical-deep-dive.md` & deployment suitability matrix
- [ ] Verify hosted Langfuse OTLP ingestion (requires configured Langfuse project credentials)
