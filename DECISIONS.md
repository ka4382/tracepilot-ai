# Decision ledger

1. Bind the demo to loopback and use fictional TicketFlow data. Approval applies only to a predefined in-memory verification.
2. Store immutable observed evidence separately from benchmark answers. Split by scenario family before scoring.
3. Use one backend contract for SQLite and PostgreSQL. Persist each graph step with its event in one transaction.
4. Ship deterministic mode by default. Live providers require explicit configuration. Record returned model usage and surface failures.
5. Serve a static Next.js export from FastAPI so browser events, uploads, docs and downloads share one origin.
6. Use hashed embeddings over the small offline corpus. Both profiles can generate identical vectors without downloading model weights.
7. Keep hosted verification separate from local verification. A tested local workflow does not establish external provider quality or hosted CI status.

[Architecture trade-offs](docs/design-decisions.md) · [Evaluation contract](docs/evaluation-methodology.md)
