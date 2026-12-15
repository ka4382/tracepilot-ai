# HTTP API

Interactive schemas are available at `/docs` and `/openapi.json`. The default origin is http://127.0.0.1:8000. Mutation requests require a bounded request body and same-origin browser access.

| Method and path | Purpose |
|---|---|
| GET /health, /ready, /metrics | Process health, database readiness, Prometheus text |
| GET /api/settings, /api/overview, /api/scenarios | Runtime configuration and workspace data |
| POST /api/incidents | Create with scenario or description, service, optional logs and budget |
| GET /api/incidents, /api/incidents/{id} | Paginated listing or immutable incident snapshot |
| POST /api/incidents/{id}/investigate | Idempotently schedule one investigation, HTTP 202 |
| GET /api/investigations, /api/investigations/{id} | Paginated history or current checkpoint |
| GET /api/investigations/{id}/events | SSE, resume by Last-Event-ID or after query parameter |
| GET /api/investigations/{id}/timeline | Ordered persisted events |
| GET /api/investigations/{id}/evidence, /hypotheses, /action | Evidence, competing explanations or proposal under the same investigation prefix |
| POST /api/investigations/{id}/review | JSON decision approved or rejected |
| POST /api/investigations/{id}/cancel, /resume | State-checked operator transitions |
| GET /api/investigations/{id}/export | Download checkpoint, report, observations and timeline |
| GET /api/benchmarks | Archived held-out summary |

List endpoints take limit (1–100) and offset. Unknown records return 404. Invalid state transitions return 409. Invalid bodies or scenarios return 422. Large requests return 413. Start with `{"scenario":"TF-001","budget":6}`. An investigation which abstains completes directly.
