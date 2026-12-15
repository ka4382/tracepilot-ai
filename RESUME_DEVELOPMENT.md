# Resume TracePilot development

**Current state.** Published to `https://github.com/ka4382/tracepilot-ai` (`main`). GitHub Actions CI (`application` and `compose` jobs) is passing. All local backend tests (29 passed, 87% coverage), Ruff, mypy, ESLint, Next.js static export, Playwright desktop/mobile E2E workflows (2 passed), and deterministic `v1`/`v2`/`all` benchmarks are verified.

**Completed by Hydrogen (Phases 17–25):**
- Audited codebase, fixed live LLM adapters (`backend/providers.py`), replanning context, `input_tokens`/`output_tokens` tracking, and live `report()` grounding (`backend/graph.py`).
- Expanded dataset to 108 family-disjoint scenarios (`TF-001..TF-108` across 30 families), separating `benchmarks/results/deterministic/` from `benchmarks/results/live/`.
- Fixed GitHub Actions workflow (`actions/checkout@v7`, `fetch-depth: 0`) and verified both `application` and `compose` jobs pass remotely.
- Polished Next.js UI (active `provider/model`, token breakdown, planner rationale, tool status, live vs deterministic evaluation panel) and captured 4 screenshots.
- Updated `README.md`, `docs/recruiter-overview.md`, `docs/demo-script.md`, `docs/technical-deep-dive.md`, `docs/interview/resume-bullets.md`, and `docs/deployment.md`.

**Outstanding external dependencies (blocked on credentials):**
1. **Live LLM execution & benchmark (`benchmarks/results/live/`):** Set `TRACEPILOT_PROVIDER=gemini`, `TRACEPILOT_MODEL=gemini-2.5-flash`, and `GEMINI_API_KEY` (or start local Ollama on `127.0.0.1:11434`), then run:
   ```powershell
   .\.venv\Scripts\python.exe -m benchmarks.evaluate --live --smoke --suite v2
   .\.venv\Scripts\python.exe -m benchmarks.evaluate --live --suite all
   ```
2. **Hosted Langfuse OTLP trace verification:** Set `LANGFUSE_BASE_URL`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_PROJECT_ID`, then run one investigation and verify trace ingestion in Langfuse.

**Environment & verification commands:**
```powershell
git status -sb
.\scripts\test.ps1
.\scripts\benchmark.ps1 -Smoke
.\scripts\start.ps1
```
- Python venv: `.venv` (Python 3.11.6); Frontend: `frontend/` (Node 22.16.0).
- Note on Windows sandbox: `pytest` tests using `asyncio.run` / `TestClient` require loopback socket access outside restricted sandboxes.
- Running full Docker Compose profile (if active): `http://127.0.0.1:8010`; local demo port: `http://127.0.0.1:8000`.
