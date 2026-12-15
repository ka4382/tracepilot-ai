# Engineering decisions

1. Bind the demo to loopback and use fictional TicketFlow data. Approval applies only to a predefined in-memory verification.
2. Store immutable observed evidence separately from benchmark answers. Split by scenario family before scoring.
3. Use one backend contract for a SQLite demo and a PostgreSQL worker profile. Persist each graph step with its event in one transaction.
4. Ship deterministic mode as the default. Live providers require explicit configuration. Record model usage and failures.
