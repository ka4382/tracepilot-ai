# TracePilot AI

TracePilot investigates incidents in TicketFlow, a fictional booking and payment service, and produces a report whose claims can be traced to the observations that support them.

![TracePilot operations overview](docs/screenshots/overview.png)

## Try an investigation

Use Python 3.11 and Node 22. In PowerShell at the repository root:

```powershell
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open **http://127.0.0.1:8000** and select **Investigate sample**. Inspect the checkout trace and release manifest, open the report, approve the isolated verification and export JSON. TF-003 demonstrates abstention. The default provider needs no API key. Interactive API documentation runs at **/docs**. Stop with `.\scripts\stop.ps1`.

On macOS or Linux:

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
(cd frontend && npm ci && npm run build)
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

## How it works

A checkout timeout might originate in the gateway, a database lock, or a pool too small for incoming traffic. TracePilot gathers evidence from the affected service, correlates it with supplied changes, ranks hypotheses and asks for human review. Each graph step persists before the next begins. Operators can cancel, resume, review history and download their report.

```mermaid
flowchart LR
UI[Next.js console] --> API[FastAPI / SSE]
API --> DB[(SQLite or PostgreSQL)]
API --> Job[Local task or Redis / Celery]
Job --> Graph[LangGraph]
Graph --> Model[Demo / Gemini / OpenAI / Ollama]
Graph --> Tools[Local registry or MCP stdio]
Tools --> Data[Scoped fixture and hybrid index]
Job --> DB
```

```mermaid
flowchart LR
T[Triage] --> P[Plan]
P --> C[Collect]
C --> P
P --> R[Cited report]
R --> H[Human review]
R --> A[Abstain]
H --> V[Isolated verification]
```

The local stack uses FastAPI, Pydantic, SQLAlchemy, Alembic, LangGraph, MCP, SQLite and a static Next.js/React/TypeScript console. The full local profile adds PostgreSQL/pgvector, Redis and Celery. The MCP registry exposes scoped logs, metrics, release changes, topology, document/history retrieval, timelines, evidence lookup and a separately granted toy verification. Section-aware Markdown ingestion combines BM25 and cosine ranks over hashed embeddings using reciprocal rank fusion. Saved citations carry content-versioned IDs.

## Example

In TF-001 the booking trace records a three-second wait to obtain a connection and a four-millisecond query. The release manifest independently shows a pool reduction from 24 to two slots. The report cites both records. Approval replays an isolated three-checkout fixture and records one success before the correction and three afterward.

![Evidence and execution timeline](docs/screenshots/investigation.png)

## Evaluation

Seed 31 produces 60 labelled scenarios across 24 families, including 12 healthy, ambiguous or insufficient-evidence cases. Families are disjoint between 40 development and 20 held-out cases. Five separate executable toy components exercise recovery. The archived run uses a deterministic test double and a six-tool budget.

| Held-out system | Top-1 | Citation precision / recall | Mean tool calls | P95 |
|---|---:|---:|---:|---:|
| Single pass | 20/20 | 1.00 / 1.00 | 0 | 0.17 ms |
| Conventional RAG | 20/20 | 1.00 / 1.00 | 1 | 0.41 ms |
| Agent workflow | 20/20 | 1.00 / 1.00 | 4.2 | 15.72 ms |

All three systems matched the labels. Additional agent calls increased latency on these templates. The deterministic rules share fixture vocabulary, so live-model accuracy and real-world incident performance remain open questions. Ten labelled retrieval queries yielded MRR 1.0. [Scoring protocol](docs/evaluation-methodology.md) · [Raw results](benchmarks/results/summary.json) · [Per-case outputs](benchmarks/results/trials.json)

## Run the full stack

Generate a local-only password and keep it in your private environment for subsequent starts of the same volume.

```powershell
New-Item -ItemType Directory -Force .runtime | Out-Null
if (!(Test-Path .runtime/compose.env)) {
    Set-Content .runtime/compose.env ("TRACEPILOT_PG_PASSWORD=" + [guid]::NewGuid().ToString('N')) -Encoding ascii
}
docker compose --env-file .runtime/compose.env up --build -d --wait
.\.venv\Scripts\python.exe scripts/stack_smoke.py
```

Open **http://127.0.0.1:8010**. Stop with `docker compose --env-file .runtime/compose.env down`. See the deployment guide for credential persistence and provider options. The default host profile is single-user and loopback-only. [Deployment](docs/deployment.md) · [Limitations](docs/known-limitations.md)

## Verify and explore

```powershell
.\scripts\test.ps1
.\scripts\benchmark.ps1 -Smoke
.\.venv\Scripts\python.exe tools/progress-dashboard/serve.py
```

The separate development dashboard is at **http://127.0.0.1:8090**. On POSIX use `python -m pytest -q --cov=backend`, `python -m benchmarks.evaluate --smoke`, and `(cd frontend && npm run lint && npm run build && npx playwright install chromium && npm test)` after activating the venv. Browser tests use a separate local database. A full default benchmark refreshes the archived output; use `--output .runtime/comparison` for an independent run.

| Directory | Contents |
|---|---|
| backend, migrations | API, graph, providers, tools, persistence and telemetry |
| mcp_server, simulator | SDK stdio server, seeded scenarios and replay components |
| data, benchmarks | Agent-accessible observations and knowledge; separate evaluator labels and results |
| frontend | Responsive console and Playwright workflows |
| scripts, tools | Windows launchers, smoke tests and development dashboard |
| docs | Architecture, deployment, evaluation, screenshots and learning materials |

[Architecture](docs/architecture.md) · [Workflow](docs/agent-workflow.md) · [MCP tools](docs/mcp-tools.md) · [Retrieval](docs/rag-pipeline.md) · [Database](docs/database-design.md) · [API](docs/api-reference.md) · [Test evidence](docs/testing-report.md) · [Demo guide](docs/demo-guide.md)

## Engineering trade-offs and ownership

Exact vector search and deterministic rules keep the demo reproducible. The conservative report gate abstains on unknown causes and unsupported paraphrases. JSON snapshots simplify replay at the cost of larger writes. Future work includes a separately authorized live evaluation, independently authored incidents, learned embeddings and authenticated tenant isolation. [Design decisions](docs/design-decisions.md) · [Troubleshooting](docs/troubleshooting.md)

This project was developed with AI assistance for Karthik Aljapur. The learning package is intended for independent study and hands-on verification. [Start the walkthrough](docs/learning/00-project-overview.md) · [57 technical questions](docs/interview/technical-questions.md) · [Seven-day learning plan](docs/interview/7-day-learning-plan.md)
