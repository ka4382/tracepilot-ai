# TracePilot AI engineering delivery

**Recommended repository description:** Evidence-grounded incident investigation with LangGraph, MCP, hybrid retrieval, human-reviewed verification and a reproducible synthetic evaluation.

The application supports the full incident → evidence → diagnosis or abstention → human review → export workflow. The FastAPI server serves a Next.js console, persists versioned graph checkpoints and emits ordered events over SSE. A zero-key SQLite profile and a PostgreSQL/Redis/Celery/MCP profile both completed a real HTTP investigation. The full demo was left running on loopback port 8010 at handoff. Only synthetic records were created.

## Acceptance by phase

| Phase | Delivered and verified | Qualification |
|---|---|---|
| 0 · Environment | Windows/Python/Node/Git audit and remote ref comparison | Preserved original license commit |
| 1 · Foundations | Weighted roadmap, architecture and local lockfiles | 16 weighted milestones |
| 2 · Vertical slice | Browser creation, investigation, citation inspection and export | Both desktop and mobile exercised |
| 3 · Simulator | 60 fixtures, 24 families, 12 abstentions, five toy components | Data-only fixtures identified separately |
| 4 · Orchestration | Typed LangGraph, conditional routes, four provider modes, grounding and abstention | Live provider contract tested; external model execution unverified |
| 5 · Retrieval | Section versioning, BM25, vector similarity, reciprocal rank fusion | Exact local and pgvector search; 12 technical and two historical sections indexed |
| 6 · MCP | Typed SDK server/client, scoped discovery, read and verification grant | Exercised real stdio in Windows and Linux worker |
| 7 · Durability | Transactional state/events, idempotence, lease recovery, cancel/resume | External model calls may repeat across a crash |
| 8 · UI | Seven views, SSE, themes, pagination, upload and export | Real screenshots committed |
| 9 · Review | Approve/reject, single-use review state, isolated replay | Unsupported causes receive review without a toy check |
| 10 · Evaluation | Three systems, frozen family splits, labelled retrieval and independent rerun | Deterministic harness; live accuracy unmeasured |
| 11 · Observability | Structured request logs, metrics, local timeline, optional Langfuse OTLP | Mocked export verified; hosted ingestion unverified |
| 12 · QA | 26 backend and two browser tests, Ruff, mypy, ESLint, TypeScript and production build | Backend statement coverage 88.24% |
| 13 · Deployment | Setup/start/stop/test/benchmark scripts, multi-stage build and Compose smoke | Hosted Actions awaits authorized publication |
| 14 · Documentation | README, screenshots, API, architecture and operator manuals | Local links verified |
| 15 · Learning | 19 chapters, nine interview guides and 57 answered questions | Hands-on exercises and honest AI-assisted attribution |
| 16 · Review | Code, evaluation, operations, portfolio presentation and repository audit | External checks recorded explicitly |

Sixteen of the 17 numbered phases meet their locally applicable acceptance conditions in full. Phase 4 retains an external execution check. The weighted ledger reserves six points for that combined adapter-verification check, producing **94/100**. Hosted tracing and CI are separately marked unverified. See TASKS.md and the progress dashboard for individual checks.

## Measured results and verification

The archived held-out run used 20 synthetic incidents and three deterministic systems. Each matched all 20 canonical outcomes and required citations. Single-pass P95 was 0.17 ms, RAG 0.41 ms and agent 15.72 ms. Agent mean calls were 4.2. No paid model was invoked. A subsequent run reproduced all 60 decisions, citation lists and tool outcomes. Tool-failure injection now ensures an unsuccessful read remains in the denominator. The final local profile exposes separate richer release excerpts and request identifiers; the benchmark keeps its frozen v1 observations.

The final rebuilt Docker image completed investigation `166a822e-a055-4a5e-93a7-f0d230e85400`, with persisted source excerpts, request identifiers, an approved toy check and exported timeline. Its packaged benchmark content contains only summary.json. The full evidence, Linux deployment details, coverage boundaries, raw trials and screenshots are linked from [testing evidence](testing-report.md), [benchmark results](benchmark-results.md) and [demo instructions](demo-guide.md).

## Audit findings and disposition

| Perspective | Finding | Disposition |
|---|---|---|
| AI engineer | Referencing real but irrelevant observations could support a claim | Cause-specific evidence gate and regression test |
| Software engineer | Multiple event messages could trigger redundant HTTP refreshes | Coalesced refreshes and reran browser suite |
| Evaluation engineer | Failed tool reads could vanish from tool-success accounting | Count attempts at dispatch and preserve successful counts separately |
| Hiring manager | An unexplained perfect score could imply real-model quality | Identify the test double, family split, small corpus and measured latency throughout |
| Technical interviewer | A label alone does not show how the system reached it | Inspectable release excerpts, trace IDs, separate approval gate and executable walkthrough |
| Maintainer | Local model setup, publication and secrets have external dependencies | Loopback default, ignored local credentials, explicit profiles and recovery guide |

## Operating and publication status

Start the SQLite demo with `.\scripts\setup.ps1` then `.\scripts\start.ps1`, and open http://127.0.0.1:8000. Existing full-stack demo: http://127.0.0.1:8010. Use /docs for the API. No environment variables are required for the lightweight demo. The README gives an idempotent way to create the private Compose password file. [README](../README.md) · [Deployment](deployment.md)

The repository is ready for local review and demonstration. It is single-user, loopback-only and requires authentication, tenant isolation and operational hardening before public deployment. All changes were committed locally. Remote main was rechecked at 726e7b5. Publication, paid calls and external deployment require separate authorization. For resume wording and interview rehearsal, use the [evidence-backed bullets](interview/resume-bullets.md) and [seven-day plan](interview/7-day-learning-plan.md).

Run `git log --oneline --graph --decorate --all`, `git rev-list --count origin/main..HEAD`, `git diff --diff-filter=A --name-only origin/main..HEAD` and `git status` for current delivery metadata. The local handoff snapshot in .runtime/delivery.txt records the actual final hashes, counts, elapsed time and working-tree status after the last commit.
