# Verification evidence

Verification date: 15 December 2026, Windows, Python 3.11.6, Node 22.16.0, local Docker engine 29.8.0.

| Check | Result |
|---|---|
| Python suite | 26 passed, 0 failed, 0 skipped |
| Backend statement coverage | 675 of 765 executable statements, 88.24% (pytest-cov display 88%) |
| Ruff | Passed on backend, tests, simulator, benchmarks, MCP, migrations and scripts |
| mypy | Passed on 14 backend source files |
| Browser | Two Playwright workflows on installed Chrome, desktop 1440×980 and mobile 390×844 |
| Dashboard | ESLint, TypeScript strict check and Next.js production export passed |
| Migration | Clean migration plus two upgrades over existing prototype data passed |
| MCP | Real stdio discovery, scoped fixture read, rejected unapproved check and accepted grant passed |
| Graph and adapters | Conditional routing, budget exhaustion, untrusted text, unknown and irrelevant citations, abstention, retry and response-contract tests passed |
| Checkpoint store | Stale writer rejected; expired lease resumed from plan; cancel/resume and failure checkpoint passed |
| Local smoke | Windows setup/start/stop and a real HTTP create → investigate → approve → export passed |
| Full stack | Docker Compose build and real HTTP smoke passed through PostgreSQL, pgvector, Redis, Celery and the MCP SDK |
| Benchmark | Smoke, 40-case development run and 20-case held-out run completed; a later run reproduced all 60 held-out system decisions, citations and call outcomes |
| OTLP exporter | Mock HTTP success/failure and payload privacy checks passed |
| Live model / hosted Langfuse / GitHub Actions | Unverified externally |

The first two Compose smoke investigations produced IDs `2ebe1300-7d5c-404c-a55a-10eba5bfb054` and `0a79b8a6-ac75-461c-8810-30506aafb38b`. The second ran against the rebuilt image and its overview included both completed pool-capacity diagnoses. The final image with source excerpts completed a third investigation, `166a822e-a055-4a5e-93a7-f0d230e85400`. The fixture replay changed the successful checkout count from one to three. PostgreSQL reported pgvector 1.0.0 and 14 indexed sections.

Coverage is from the local backend pytest process. The external worker and PostgreSQL vector queries run in containers and contribute no lines to that coverage result. Screenshots are captured by Playwright against a separate synthetic browser database. See [tests](../tests), [browser tests](../frontend/tests/workspace.spec.ts) and [benchmark records](../benchmarks/results/summary.json).
