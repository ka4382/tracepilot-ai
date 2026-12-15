# Snapshots, constraints and transactions

The database remembers the exact state an operator reviewed. A conditional update checks the expected version, writes the new checkpoint and inserts the matching event in one transaction. Concurrent writers cannot both advance the same version.

## Follow the implementation

Open [backend/runtime.py](../../backend/runtime.py) and locate `change`. Follow the input through the code and compare the outcome.

> Expected version 4 → one update to 5 and event 5. A second writer with version 4 → conflict

## Failure to recognize

A crash between independent writes could leave an event with no matching checkpoint. The transaction ties them together.

## Interview practice

**Why have a unique incident_id on investigations?** Repeated start requests resolve to the same investigation.

**What is a compare-and-swap update?** The WHERE clause includes the previously read version. A row count of zero tells the caller that another writer won.

**Why store evidence in JSON?** An immutable incident snapshot is easy to reconstruct. Large-scale filtering would benefit from normalized evidence rows.

## Exercise

Run the stale-writer regression, then examine the event primary key in the migration.

## Revision note

Repeated start requests resolve to the same investigation.
