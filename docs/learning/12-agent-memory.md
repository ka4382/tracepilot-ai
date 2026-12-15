# Memory, recovery and evidence deduplication

An investigation can continue from its last committed observation. The worker reads the checkpoint and claims a lease. Each graph update commits the next phase, unique evidence IDs and budget. Expired work can be claimed again by a sweeper.

## Follow the implementation

Open [backend/runtime.py](../../backend/runtime.py) and locate `run`. Follow the input through the code and compare the outcome.

> Expired running lease with phase=plan → resume planning without repeating triage

## Failure to recognize

Remote calls can finish just before a process dies. At-least-once execution can repeat an external read or model charge across that boundary.

## Interview practice

**How is long-term context bounded?** Historical retrieval reads curated training notes. It never queries benchmark labels or previous held-out reports.

**How are evidence duplicates handled?** The graph merges observations into a map keyed by evidence ID.

**Why is a lease insufficient on its own?** A slow former owner may return after expiry. Version checks fence off stale writes.

## Exercise

Run the stale-checkpoint test and inspect which step does not repeat.

## Revision note

Historical retrieval reads curated training notes. It never queries benchmark labels or previous held-out reports.
