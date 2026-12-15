# Decision ledger

1. Bind the demo to loopback and use fictional TicketFlow data. Approval applies only to a predefined in-memory verification.
2. Store immutable observed evidence separately from benchmark answers. Split by scenario family before scoring.
3. Use one backend contract for SQLite and PostgreSQL. Persist each graph step with its event in one transaction.
4. Ship deterministic mode by default. Live providers require explicit configuration. Record returned model usage and surface failures without falling back to deterministic rules.
5. Serve a static Next.js export from FastAPI so browser events, uploads, docs and downloads share one origin.
6. Use hashed embeddings over the small offline corpus so both profiles generate identical vectors offline; replace with neural embeddings only alongside a versioned index migration and measured benchmark gains.
7. Keep hosted verification separate from local verification, and separate `benchmarks/results/deterministic/` from `benchmarks/results/live/`.
8. Preserve `v1` (`TF-001..TF-060`) for baseline regression while introducing `v2` (`TF-061..TF-108`) with paraphrased symptoms, distractor noise, cascades, unseen causes, and non-keyword semantic contradictions so rule-based shortcuts cannot score 100%.
9. Use `fetch-depth: 0` with `actions/checkout@v7` in GitHub Actions so CI checks out pushed commits reliably without shallow remote-ref failures.

[Architecture trade-offs](docs/design-decisions.md) · [Evaluation contract](docs/evaluation-methodology.md)
