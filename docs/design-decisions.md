# Design decisions

| Choice | Benefit | Cost |
|---|---|---|
| Same-origin static Next.js export | One local port and one runtime server | UI changes require a build |
| Application-managed graph checkpoints | Status, event and next node advance together | Recovery semantics must be tested explicitly |
| Scope-limited stdio MCP | Real protocol discovery and isolation of fixture input | Child startup costs more than local calls |
| Shared hashed vector encoder | Reproducible offline retrieval in both profiles | Limited semantic generalization |
| Versioned snapshots in JSON | Easy replay and citation resolution | Full-state writes and scans cost more as volume grows |
| Family-disjoint labelled benchmark | Prevents closely related variants crossing splits | Small held-out sample and narrow synthetic vocabulary |
| One trusted local operator | Easy zero-key demonstration | Authentication and tenant isolation are required for external service |

[Decision ledger](../DECISIONS.md) · [Measured benchmark](benchmark-results.md)
