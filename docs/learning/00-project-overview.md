# From a symptom to a reviewed report

An alert tells the operator where to look. Two independent observations can distinguish a slow query from waiting for a database connection. The start endpoint snapshots an incident into an investigation and schedules a worker. The report keeps each supporting ID, so the operator can inspect the observation before approving a toy check.

## Follow the implementation

Open [backend/main.py](../../backend/main.py) and locate `start`. Follow the input through the code and compare the outcome.

> TF-001 → pool_capacity → approved replay, three successful checkouts

## Failure to recognize

A single slow request can fit several causes. Repeat the demonstration with a tool budget of one and inspect the abstention.

## Interview practice

**Why keep the action separate from the diagnosis?** A report is a claim about observations. Approval is a separate state transition with a recorded reviewer decision.

**Why use fictional incidents?** They make faults reproducible and allow a reviewer to inspect observations and labels without customer data.

**How would you demonstrate uncertainty?** Open TF-003 and point to its evidence inventory and abstention, then compare with the independent release record in TF-001.

## Exercise

Run both cases and write a two-sentence explanation of the different outcomes.

## Revision note

A report is a claim about observations. Approval is a separate state transition with a recorded reviewer decision.
