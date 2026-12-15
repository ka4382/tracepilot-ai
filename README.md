# TracePilot AI

**Autonomous AI Incident Investigation & Root-Cause Analysis Platform** — built with **FastAPI, LangGraph, MCP, Hybrid RAG (BM25 + pgvector), PostgreSQL/SQLite, Redis/Celery, and Next.js/TypeScript**.

TracePilot investigates incidents in *TicketFlow* (a simulated booking and payment microservice architecture), correlates runtime logs, metrics, release diffs, topology, and runbooks over scoped read-only tools, ranks evidence-grounded hypotheses (or **abstains** when evidence is insufficient or contradicted), and pauses for **human approval** before running an isolated recovery check.

[![Verify TracePilot CI](https://github.com/ka4382/tracepilot-ai/actions/workflows/verify.yml/badge.svg)](https://github.com/ka4382/tracepilot-ai/actions/workflows/verify.yml)

![TracePilot operations overview](docs/screenshots/overview.png)

---

## Business Problem & Solution

- **Problem:** During production outages, engineers spend critical time manually pivoting across logs, metrics, deploys, and runbooks. Naive single-shot LLM wrappers frequently hallucinate plausible causes, cite non-existent log IDs, or overlook disconfirming telemetry.
- **Solution:** TracePilot runs a **bounded, checkpointed LangGraph agent** (`triage -> plan -> collect -> report`) over scoped **MCP** tools and a **hybrid BM25 + vector** runbook index. Every diagnosis is strictly gated on verified observation IDs and non-contradiction—forcing `abstain` rather than guessing—and all state transitions persist atomically for live SSE streaming, lease recovery, human review, and JSON audit export.

---

## Quick Start (Zero-Key Local Demo)

Requires **Python 3.11** and **Node 22**. In PowerShell at the repository root:

```powershell
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open **http://127.0.0.1:8000** and click **Investigate sample** (`TF-001` booking pool capacity, `TF-003` abstention, or `TF-063` multi-service cascade). Interactive OpenAPI docs run at **/docs**. Stop with `.\scripts\stop.ps1`.

<details>
<summary>macOS / Linux & Live LLM Provider Setup</summary>

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
(cd frontend && npm ci && npm run build)
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

To run with a **live LLM** (`gemini`, `openai`, or local `ollama`), set `TRACEPILOT_PROVIDER`, `TRACEPILOT_MODEL`, and the corresponding credential (e.g. `GEMINI_API_KEY` or `OPENAI_API_KEY`) in your environment or untracked `.env`, then restart the API. Live mode never silently falls back to deterministic answers. See [Deployment](docs/deployment.md).

</details>

---

## Architecture & Agent Workflow

```mermaid
flowchart LR
  UI[Next.js Console] --> API[FastAPI + SSE]
  API --> DB[(SQLite or PostgreSQL + pgvector)]
  API --> Job[Local asyncio or Redis / Celery]
  Job --> Graph[LangGraph StateGraph]
  Graph --> Model[Demo / Gemini / OpenAI / Ollama]
  Graph --> Tools[In-Process or MCP stdio]
  Tools --> Data[Scoped Snapshot + Hybrid Index]
  Job --> DB
```

```mermaid
flowchart LR
  T[Triage] --> P[Plan + Replan]
  P -->|tool & budget| C[Collect + Validate]
  C --> P
  P -->|finish / budget=0| R[Citation Grounding Gate]
  R -->|corroborated| H[Human Review]
  R -->|sparse / contradicted| A[Abstain]
  H -->|approved| V[Isolated Toy Verification]
```

| Capability | Implementation |
|---|---|
| **Backend & Persistence** | FastAPI, Pydantic v2 strict models, SQLAlchemy Core, Alembic migrations, optimistic versioned checkpoints + event log |
| **Agent & Live LLMs** | LangGraph `StateGraph`, structured JSON schema adapters (`gemini` `responseJsonSchema`, `openai`, `ollama`, `demo`), replanning context, input/output token tracking, bounded retries |
| **MCP Tool Boundary** | Official `mcp` stdio server (`mcp_server/server.py`) with isolated `TRACEPILOT_SCOPE`, 8 read-only tools + approval-gated verification |
| **Hybrid RAG** | Section-aware SHA-256 versioned Markdown chunking, BM25 + 192-dim signed `blake2b` cosine search (exact local & `pgvector` `<=>`) + Reciprocal Rank Fusion |
| **Frontend Console** | Static Next.js 16 / React 19 / TypeScript console (`Overview`, `New incident`, `Investigation`, `Report`, `History`, `Evaluation`, `Settings`), SSE live updates, light/dark themes |

---

## Example Investigation (`TF-001`) & Evaluation Lab

In `TF-001`, the booking trace records a 3,000 ms connection borrow wait alongside 4 ms SQL execution, while the release manifest shows `pool_max` reduced from `24` to `2`. The report cites both verified IDs; operator approval replays an isolated toy pool check (`1 -> 3` passing checkouts).

| Investigation Workspace | Evaluation Lab |
|---|---|
| ![Evidence and execution timeline](docs/screenshots/investigation.png) | ![Evaluation comparison view](docs/screenshots/evaluation.png) |

---

## Verified Evaluation & Testing Evidence

### 1. Benchmark Integrity (`v1` vs `v2` Challenging Held-Out Splits)

Seed `31` generates **108 scenarios across 30 cause families** (`65 dev`, `43 test`, `25` abstentions) with **strict family-disjointness** between `dev` and `test`.
- **`v1` (20 test cases):** Clean templates where the deterministic rule double achieves `1.000` Top-1 due to shared vocabulary.
- **`v2` (23 challenging test cases):** Paraphrased logs, irrelevant deploys, multi-service cascades, 6 unseen cause families, distractor noise, incomplete telemetry, and semantic contradictions—exposing deterministic rule collapse (`0.348` Top-1, `0.043` Macro F1).

| Archived Deterministic Run (`ticketflow-rules-v1`) | Top-1 | Macro F1 | Citation Prec / Rec | Abstention | Mean Calls | P95 Latency |
|---|---:|---:|---:|---:|---:|---:|
| **`v1` (20 cases)** — Single pass / RAG / Agent | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.00 / 1.00 | 1.00 | 0.0 / 1.0 / 4.2 | 0.13 / 0.38 / 16.40 ms |
| **`v2` (23 cases)** — Single pass / RAG / Agent | 0.348 / 0.348 / 0.348 | 0.043 / 0.043 / 0.043 | — / 0.00 | 1.00 | 0.0 / 1.0 / 5.0 | 0.16 / 0.43 / 16.09 ms |
| **Combined `all` (43 cases)** — Single pass / RAG / Agent | 0.651 / 0.651 / 0.651 | 0.574 / 0.574 / 0.574 | 1.00 / 0.52 | 1.00 | 0.0 / 1.0 / 4.6 | 0.16 / 0.42 / 13.44 ms |

Retrieval evaluation (10 independent queries): **MRR 1.000**, **Recall@3 1.000**. Live LLM results populate `benchmarks/results/live/` separately when an authorized model is configured (`python -m benchmarks.evaluate --live --suite all`). See [Evaluation Report](benchmarks/results/evaluation-report.md) and [Methodology](docs/evaluation-methodology.md).

### 2. Full-Stack Docker & Automated Verification

```powershell
New-Item -ItemType Directory -Force .runtime | Out-Null
if (!(Test-Path .runtime/compose.env)) {
    Set-Content .runtime/compose.env ("TRACEPILOT_PG_PASSWORD=" + [guid]::NewGuid().ToString('N')) -Encoding ascii
}
docker compose --env-file .runtime/compose.env up --build -d --wait
.\.venv\Scripts\python.exe scripts/stack_smoke.py   # Full stack at http://127.0.0.1:8010
```

- **Backend Suite:** `29 passed`, `87%` statement coverage (`ruff` + `mypy` clean).
- **Frontend & E2E:** ESLint, TypeScript strict build, and 2 Playwright workflows (desktop `1440x980` + mobile `390x844`).
- **GitHub Actions CI:** Both `application` and `compose` jobs verified passing on `ubuntu-latest`.

---

## Trade-offs & Current Limitations

- **Verified vs Pending:** Live LLM adapters are contract-tested and schema-verified with `httpx.MockTransport`, while live metered execution, live benchmark scoring, and hosted Langfuse OTLP ingestion await configured credentials.
- **Embeddings & Workload:** Local vectors use 192-dim `blake2b` feature hashing (deterministic and offline, weak on synonyms without neural embeddings). Synthetic TicketFlow data and toy verification checks do not measure production MTTR.
- **Deployment Scope:** Loopback single-operator workspace; external multi-user production requires authentication, tenant isolation, rate/token quotas, and TLS. See [Known Limitations](docs/known-limitations.md).

---

## Documentation Index

- **Recruiter & Demo:** [Recruiter Overview](docs/recruiter-overview.md) · [Demo Script](docs/demo-script.md) · [Resume Bullets](docs/interview/resume-bullets.md)
- **Engineering:** [Technical Deep Dive](docs/technical-deep-dive.md) · [Architecture](docs/architecture.md) · [Agent Workflow](docs/agent-workflow.md) · [MCP Tools](docs/mcp-tools.md) · [RAG Pipeline](docs/rag-pipeline.md) · [Database](docs/database-design.md) · [API Reference](docs/api-reference.md) · [Deployment](docs/deployment.md) · [Testing Report](docs/testing-report.md)
- **Learning Package:** [Start Walkthrough](docs/learning/00-project-overview.md) · [57 Technical Questions](docs/interview/technical-questions.md) · [7-Day Plan](docs/interview/7-day-learning-plan.md)
