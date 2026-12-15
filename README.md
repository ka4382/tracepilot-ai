# TracePilot AI

**Autonomous AI Incident Investigation & Root-Cause Analysis Platform** — built with **FastAPI, LangGraph, MCP, Hybrid RAG (BM25 + Sentence Transformers / pgvector), PostgreSQL/SQLite, Redis/Celery, and Next.js/TypeScript**.

TracePilot investigates incidents in *TicketFlow* (a simulated booking and payment microservice architecture), correlates runtime logs, metrics, release diffs, topology, and runbooks over scoped read-only tools, ranks evidence-grounded hypotheses (or **abstains** when evidence is insufficient or contradicted), and pauses for **human approval** before running an isolated recovery check.

[![Verify TracePilot CI](https://github.com/ka4382/tracepilot-ai/actions/workflows/verify.yml/badge.svg)](https://github.com/ka4382/tracepilot-ai/actions/workflows/verify.yml)

![TracePilot operations overview](docs/screenshots/overview.png)

---

## Business Problem & Solution (30-Second Summary)

- **Problem:** During production outages, engineers lose critical time pivoting across logs, metrics, deploy diffs, and runbooks. Naive LLM wrappers hallucinate causes, cite non-existent log IDs, or miss disconfirming evidence.
- **Solution:** TracePilot executes a **bounded, checkpointed LangGraph agent** (`triage -> plan -> collect -> report`) over scoped **MCP** tools and a **hybrid BM25 + neural/hashed vector** runbook index. Every diagnosis must pass an **anti-hallucination citation gate** (verifying cited IDs and zero contradictions, otherwise forcing `abstain`) and persists atomically per step for SSE streaming, lease recovery, human review, and JSON audit export.

---

## Quick Start

Requires **Python 3.11** and **Node 22**. In PowerShell at the repository root:

```powershell
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open **http://127.0.0.1:8000** and click **Investigate sample** (`TF-001` booking pool capacity, `TF-003` abstention, or `TF-063` multi-service cascade). Interactive OpenAPI docs run at **/docs**. Stop with `.\scripts\stop.ps1`.

<details>
<summary>Live Gemini / OpenAI / Ollama & Optional Neural Embeddings Setup</summary>

Copy `.env.example` to `.env` (git-ignored) and configure your provider without committing secrets:

```dotenv
TRACEPILOT_PROVIDER=gemini
TRACEPILOT_MODEL=gemini-3.5-flash-lite
GEMINI_API_KEY=<your-local-key>
# Optional neural embeddings (after installing requirements-semantic.txt):
TRACEPILOT_EMBEDDINGS=sentence-transformers
TRACEPILOT_EMBEDDING_MODEL=all-MiniLM-L6-v2
```

Live execution never silently falls back to deterministic answers. See [Deployment](docs/deployment.md).

</details>

---

## Architecture & Agent Workflow

```mermaid
flowchart LR
  UI[Next.js Console] --> API[FastAPI + SSE]
  API --> DB[(SQLite or PostgreSQL + pgvector)]
  API --> Job[Local asyncio or Redis / Celery]
  Job --> Graph[LangGraph StateGraph]
  Graph --> Model[Gemini / OpenAI / Ollama / Demo]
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
| **Backend & Persistence** | FastAPI, Pydantic v2 strict models, SQLAlchemy Core, Alembic (`v001`, `v002` semantic vectors), optimistic versioned checkpoints + event log |
| **Live LLM Adapters** | `gemini` (`responseJsonSchema`), `openai`, `ollama`, and `demo`; replanning state (`completed_tools`, `prior_hypotheses`, `remaining_budget`), `input_tokens`/`output_tokens` tracking, bounded retries |
| **MCP Tool Boundary** | Official `mcp` stdio server (`mcp_server/server.py`) with isolated `TRACEPILOT_SCOPE`, 8 read-only tools + approval-gated verification |
| **Hybrid RAG** | Section-aware SHA-256 versioned Markdown chunking, BM25 + optional `all-MiniLM-L6-v2` (384-dim) or `blake2b` (192-dim) vectors (exact local & `pgvector` `<=>`) + Reciprocal Rank Fusion |
| **Frontend Console** | Static Next.js 16 / React 19 / TypeScript console showing active `provider/model`, token breakdown, planner rationale, tool status, SSE timeline, and live vs deterministic benchmarks |

---

## Live Investigation Examples (`gemini-3.5-flash-lite`)

| Scenario | Tool Sequence | Diagnosis & Citations | Tokens / Duration | Verified Behaviour |
|---|---|---|---|---|
| **`TF-001`** (`pool_capacity`) | `get_incident_timeline` -> `finish` | `pool_capacity` (`d24129b64`, `21c835630`, `95ba9930f`) | 2,563 tok / 4.06 s | Approved -> toy pool check passed (`1 -> 3`) |
| **`TF-063`** (`partner_outage`) | `get_incident_timeline` -> `finish` | `partner_outage` (`7cee77fa2`, `38fb48e08`, `da497bf1c`) | 2,668 tok / 4.13 s | Resolved upstream 503 cascade behind gateway 502 |
| **`TF-071`** (`connection_leak`, novel) | `get_incident_timeline` -> `inspect_supplied_diff` -> `finish` | `connection_leak` (`9dd295e62`, `305d1f46f`, `ca3d61730`) | 4,368 tok / 10.65 s | Multi-step diff correlation on unseen `v2` cause |
| **`TF-081`** (double-charge false alarm) | `search_logs` -> `get_incident_timeline` -> `finish` | `abstain` (contradicted by `40a985250`) | 3,760 tok / 6.52 s | Replanned from `duplicate_booking` -> `abstain` |

| Investigation Workspace | Evaluation Lab (Live + Deterministic) |
|---|---|
| ![Evidence and execution timeline](docs/screenshots/investigation.png) | ![Live vs Deterministic Evaluation view](docs/screenshots/evaluation.png) |

---

## Verified Benchmark & Retrieval Results

### 1. Live LLM Comparison (`gemini-3.5-flash-lite` on 43 Held-Out Test Incidents / 129 Trials)

Seed `31` defines **108 family-disjoint incidents across 30 families** (`65 dev`, `43 test`: `20 v1` + `23 v2` challenging cases with red herrings, cascades, unseen causes, and non-keyword semantic contradictions).

| Split & System (`gemini-3.5-flash-lite`) | Top-1 | Top-3 | Macro F1 | Cit. Prec / Rec | Abstention | False Diag | Mean Calls | P95 Latency | Total Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`all` (43 cases) — Single pass** | 0.860 | 0.907 | 0.865 | 0.68 / 0.84 | 0.92 | 0.023 | 0.0 | 3,759.5 ms | 58,776 |
| **`all` (43 cases) — RAG** | **0.930** | **0.953** | **0.937** | **0.75 / 0.94** | **1.00** | **0.023** | 1.0 | **3,657.2 ms** | 69,748 |
| **`all` (43 cases) — Agent** | 0.744 | 0.884 | 0.655 | 0.71 / 0.68 | **1.00** | 0.070 | 1.7 | 9,175.5 ms | 145,887 |
| **`v2` challenging (23 cases) — RAG vs Single pass vs Agent** | **0.957** / 0.870 / 0.739 | **0.957** / 0.870 / 0.870 | **0.967** / 0.885 / 0.647 | 0.68 / 0.93 (RAG) | 1.00 / 0.88 / 1.00 | **0.000** / 0.043 / 0.043 | 1.0 / 0.0 / 1.6 | 5,150 / 4,114 / 8,921 ms | 38.8k / 32.8k / 74.0k |
| **Deterministic Test Double (`ticketflow-rules-v1`, 43 cases)** | 0.651 (`1.00` v1, `0.348` v2) | 0.651 | 0.574 | 1.00 / 0.52 | 1.00 | 0.000 | 0.0 / 1.0 / 4.6 | 0.21–16.58 ms | 0 |

**Empirical Engineering Finding:** On small pre-filtered snapshots (5–8 evidence rows), **RAG (`93.0%` Top-1, `95.7%` on challenging `v2`, `0%` `v2` false diagnosis)** outperformed both `Single pass` (`86.0%`) and the `Agent` (`74.4%`). `Agent` achieved `88.4%` Top-3 and `100%` abstention, but `gemini-3.5-flash-lite` frequently terminated after `1–2` tool calls (`mean 1.7`) before fetching metrics or a second corroborating observation required by the conservative grounding gate—while consuming ~2.1x tokens and ~2.5x latency compared to RAG. See [Evaluation Report](benchmarks/results/evaluation-report.md).

### 2. Neural Embeddings vs Hashing & Lexical Retrieval (24 Labelled Queries: 10 Lexical + 14 Semantic)

| Retrieval Mode | Recall@3 | Recall@5 | MRR | Semantic Recall@3 | Semantic MRR | Mean ms |
|---|---:|---:|---:|---:|---:|---:|
| `hashing_vector` (`blake2b-192`) | 0.667 | 0.708 | 0.573 | 0.429 | 0.339 | 0.14 ms |
| `lexical_bm25` | 0.750 | 0.792 | 0.682 | 0.571 | 0.455 | 0.23 ms |
| `hybrid_hashing` (BM25 + hashing RRF) | 0.750 | 0.792 | 0.712 | 0.571 | 0.506 | 0.18 ms |
| `neural_minilm` (`all-MiniLM-L6-v2` 384-dim) | 0.917 | **0.958** | 0.858 | 0.857 | 0.756 | 17.80 ms |
| **`hybrid_neural` (BM25 + `all-MiniLM-L6-v2` RRF)** | **0.958** | **0.958** | **0.868** | **0.929** | **0.774** | 14.91 ms |

Adding `all-MiniLM-L6-v2` hybrid RRF increased **Semantic Recall@3 from `57.1%` to `92.9%` (+35.8 pp)** and **Semantic MRR from `0.506` to `0.774`**, at ~15 ms query latency (vs 0.18 ms offline hashing). See [Retrieval Comparison](benchmarks/results/retrieval_comparison.md).

---

## Testing, Docker & CI Evidence

- **Backend Suite:** `32 passed`, `86%` statement coverage (`ruff` + `mypy` clean).
- **Frontend & E2E:** ESLint, TypeScript strict build, and 2 Playwright workflows (desktop `1440x980` + mobile `390x844`).
- **Full-Stack Docker (`8010`):** PostgreSQL 16 + `pgvector`, Redis 7, Celery worker, FastAPI, and MCP stdio child verified via `scripts/stack_smoke.py`.
- **GitHub Actions CI:** Both `application` and `compose` jobs verified green on `ubuntu-latest`.

---

## Trade-offs & Current Limitations

- **Agentic Stopping vs Single-Turn RAG:** On small 5–8 row snapshots, multi-turn `Agent` loops add latency/tokens and can stop prematurely with `< 2` citations unless minimum tool coverage is enforced or snapshots grow to multi-hundred-line log streams where selective search is essential.
- **Synthetic Benchmark & Single-Tenant Scope:** TicketFlow observations and toy verification checks are synthetic. Hosted Langfuse OTLP ingestion awaits external credentials; multi-user authentication, tenant isolation, and TLS are required before public deployment. See [Known Limitations](docs/known-limitations.md).

---

## Documentation Index

- **Recruiter & Demo:** [Recruiter Overview](docs/recruiter-overview.md) · [Demo Script](docs/demo-script.md) · [Resume Bullets](docs/interview/resume-bullets.md)
- **Engineering:** [Technical Deep Dive](docs/technical-deep-dive.md) · [Evaluation Report](benchmarks/results/evaluation-report.md) · [Retrieval Comparison](benchmarks/results/retrieval_comparison.md) · [Architecture](docs/architecture.md) · [Deployment](docs/deployment.md) · [Testing Report](docs/testing-report.md)
- **Learning Package:** [Start Walkthrough](docs/learning/00-project-overview.md) · [57 Technical Questions](docs/interview/technical-questions.md) · [7-Day Plan](docs/interview/7-day-learning-plan.md)
