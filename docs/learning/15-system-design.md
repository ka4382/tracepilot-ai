# Making retries and concurrency safe

A user can press Start twice while the queue delivers the same task twice. A database uniqueness constraint collapses duplicate starts. A versioned transition claims each run. A periodic sweep recovers queued or expired work after interruption.

## Follow the implementation

Open [backend/runtime.py](../../backend/runtime.py) and locate `create`. Follow the input through the code and compare the outcome.

> Two start requests for one incident → the same investigation ID

## Failure to recognize

Per-process locks cannot protect competing workers across containers. The database coordinates them.

## Interview practice

**What is the consistency boundary?** One checkpoint update and one event insertion share a transaction.

**How would you isolate tenants?** Add authenticated principals, tenant-scoped resource keys, policies on every query and multi-tenant tests before any external rollout.

**Which part will scale poorly first?** Large JSON snapshots rewritten each step and status aggregation over them. Profile before normalizing evidence and counters.

## Exercise

Draw the race between two workers and identify the SQL predicate that prevents duplicate commits.

## Revision note

One checkpoint update and one event insertion share a transaction.
