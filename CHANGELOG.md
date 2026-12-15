# Changelog

## 0.2.0 · Hydrogen takeover, live-adapter hardening, v2 benchmark & CI verification

- Published full verified repository history (`d48ce16` onward) to `https://github.com/ka4382/tracepilot-ai`.
- Upgraded live LLM adapters (`backend/providers.py`) with Gemini `responseJsonSchema`, replanning state context (`completed_tools`, `tool_history`, `prior_hypotheses`, `remaining_budget`), fence stripping, bounded schema-repair retries, `Retry-After` handling, and `input_tokens`/`output_tokens` tracking.
- Decoupled live `report()` grounding (`backend/graph.py`) from hardcoded `procedures.json` substrings so paraphrased and novel causes are evaluated fairly while enforcing citation existence and contradiction abstention.
- Expanded simulator dataset (`simulator/challenging.json`, `simulator/generate.py`) from 60 to 108 family-disjoint scenarios (`v1` + 48 challenging `v2` red-herring, cascade, semantic-contradiction, and unseen-cause scenarios), exposing deterministic rule collapse (`0.348` Top-1 on `v2`).
- Separated `benchmarks/results/deterministic/` from `benchmarks/results/live/` and added `evaluation-report.md` and `accuracy.svg`.
- Upgraded `.github/workflows/verify.yml` to v7 actions with clean shallow/full checkout and verified both `application` and `compose` jobs green on GitHub Actions.
- Enhanced Next.js console (`frontend/app/page.tsx`) to display active `provider/model`, input/output token breakdown, planner rationale, tool status, and separated live vs deterministic evaluations; captured 4 verified screenshots.
- Added `docs/recruiter-overview.md`, `docs/demo-script.md`, `docs/technical-deep-dive.md`, updated `README.md`, `docs/interview/resume-bullets.md`, and `docs/deployment.md` suitability matrix.

## 0.1.0 · local portfolio release (Codex)

- Initial implementation of FastAPI, LangGraph, MCP, hybrid BM25/pgvector RAG, SQLite/PostgreSQL checkpoints, Next.js UI, 60 TicketFlow scenarios, and learning/interview guides.
