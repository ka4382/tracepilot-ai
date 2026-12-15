# System design discussion

**How would a second worker safely consume the same queue?** Claim through the versioned database update. A duplicate delivery can read the state, but only one writer commits the same next version.

**What if a model call finishes immediately before a crash?** The committed state may lack its result. Recovery can repeat the call. Provider-side idempotency where available or a durable request/result ledger could reduce duplicate charges.

**What changes at ten million observations?** Store normalized observations with immutable IDs and independent retention, page them at the API, replace full-state metric scans with aggregates and benchmark a vector index.

**What changes for external customers?** Add identity, tenant scoping at every read and write, database policies, audit controls, quotas and backup/restore drills. Verify isolation with at least two tenants.

**How would you compare a learned encoder?** Version the model, embed the same corpus into a parallel index and compare recall, reciprocal rank, latency and memory on a held-out query set.
