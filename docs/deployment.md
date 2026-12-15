# Deployment profiles

**Local demo.** Python 3.11, Node 22 and npm build a same-origin dashboard. SQLite stores snapshots in .runtime. All application and evaluation operations default to a deterministic provider. See the root README for Windows and POSIX commands.

**Full local stack.** The README creates a reusable private .runtime/compose.env. Pass --env-file .runtime/compose.env to each Compose command when using that setup. Alternatively set TRACEPILOT_PG_PASSWORD to a unique alphanumeric value in a private .env. Run `docker compose up --build -d --wait` and open http://127.0.0.1:8010. The worker uses Redis, Celery, PostgreSQL/pgvector and a scoped MCP child. API startup checks the schema and migrations. Verify with `python scripts/stack_smoke.py` in the project environment. Stop using `docker compose down`; the named volume keeps incidents. The demo password must match the initialized volume on subsequent starts.

**Live model.** Explicitly select TRACEPILOT_PROVIDER=gemini, openai or ollama and set TRACEPILOT_MODEL to a valid model ID. Set GEMINI_API_KEY or OPENAI_API_KEY for metered services. The Ollama adapter uses the fixed loopback endpoint on port 11434 and a preinstalled model; use the host demo profile for Ollama. Model changes take effect on new investigations. The demo can run fully offline after dependencies are installed.

**Tracing.** LANGFUSE_BASE_URL, LANGFUSE_SECRET_KEY and LANGFUSE_PROJECT_ID enable opt-in metadata export through OTLP over HTTP. The backend retains local timeline events if export fails. To enable it in Compose, pass those variables to the worker. [Langfuse OTLP reference](https://langfuse.com/integrations/native/opentelemetry)

**Exposure boundary.** Both profiles bind the host UI to loopback. External deployment requires authentication, per-tenant authorization and scoped queries, a secret manager, TLS, request quotas, backups and multi-worker operational testing. GitHub Actions defines Linux verification and a Compose smoke job, both verified passing on `ubuntu-latest`.

## Deployment Suitability Matrix

| Target Profile | Suitability | Notes |
|---|---|---|
| Local developer use | **Suitable** | Zero-key SQLite profile or Compose stack; full tests and smoke scripts verified. |
| Single-user portfolio demonstration | **Suitable (loopback)** | Safe for local/screen-shared demo; redacts secrets on ingest and guards CSRF origin on POST. |
| Public internet demonstration | **Not recommended without hardening** | Lacks login auth, per-IP/user rate limits, and API spending caps. |
| Multi-user production use | **Not ready** | Requires user/tenant authentication, row-level authorization, secret manager, TLS, and live LLM evaluation. |
