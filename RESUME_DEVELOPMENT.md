# Resume TracePilot development

**Objective and current phase.** The local portfolio product is delivered. Begin any subsequent work from the existing Git tree. The outstanding model execution check requires a configured local model or explicit authorization for a metered call. Hosted tracing needs an endpoint and hosted CI needs publication approval.

**Verified implementation.** FastAPI and a static Next.js console; SQLite or PostgreSQL, pgvector, Redis and Celery; bounded LangGraph; scoped stdio MCP; four provider modes; durable events, review and export; 60 labelled fixtures; five executable toy components; evaluation and operator/learning guides.

**Verification.** The verified product revision includes `6b3cde1` (fixture excerpts and request IDs). Later commits record the dashboard and engineering handoff. Last run: 26 backend tests and two browser tests passed, 88.24% backend coverage. Full-stack approved replay completed; see docs/delivery-report.md for its ID. The final local Git hash and working-tree state are generated into .runtime/delivery.txt after committing.

**Resume commands** from the repository root:

```powershell
git status -sb
git log -8 --oneline --decorate
.\scripts\start.ps1
.\scripts\test.ps1
.\scripts\benchmark.ps1 -Smoke
```

The Python virtual environment is .venv. Frontend packages live under frontend/node_modules. The lightweight dashboard uses port 8000. The existing full stack uses port 8010, with private Compose settings in .runtime/compose.env. To resume it use `docker compose --env-file .runtime/compose.env up -d --wait`. Credentials, local databases, build caches and dependencies are ignored.

**Exact next external verification.** Once an appropriate model is configured and authorized, set TRACEPILOT_PROVIDER and TRACEPILOT_MODEL, restart the local profile, run one synthetic incident and verify the selected tools and actual usage. Use a separate output directory for a live benchmark. Do not treat deterministic measurements as live results. Expected runtime depends on provider availability and rate limits. The remaining external checks have no reliable completion estimate.

[Acceptance ledger](TASKS.md) · [Known issues](docs/known-issues.md) · [Local release report](docs/delivery-report.md)

12:24 IST, base 3c82a66. Reviewed implementation and recorded external verification boundaries. Next: configure an authorized live model for the remaining adapter check.
