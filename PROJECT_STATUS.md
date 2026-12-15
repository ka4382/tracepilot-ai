# Local delivery status

TracePilot AI is verified across both execution profiles (local SQLite on port 8000 and Docker Compose PostgreSQL/pgvector/Redis/Celery/MCP on port 8010), GitHub Actions CI (`application` and `compose` jobs), and a 108-scenario family-disjoint evaluation suite (`v1` + challenging `v2`).

**Verified local & CI evidence:** 29 backend tests passed (87% statement coverage), 2 Playwright browser workflows passed (desktop + mobile), Ruff + mypy + ESLint + Next.js static export passed, and GitHub Actions CI passed on `ubuntu-latest`.
**Benchmark status:** Archived deterministic baselines (`v1`: 1.000 Top-1 on 20 cases; `v2` challenging: 0.348 Top-1 on 23 cases; combined `all`: 0.651 Top-1 on 43 cases) are separated under `benchmarks/results/deterministic/`.
**Pending external verifications:** Real-model execution (`GEMINI_API_KEY`, `OPENAI_API_KEY`, or local Ollama) and hosted Langfuse OTLP ingestion await configured credentials.

[Technical deep dive](docs/technical-deep-dive.md) · [Recruiter overview](docs/recruiter-overview.md) · [Resume instructions](RESUME_DEVELOPMENT.md) · [Open checks](docs/known-issues.md)
