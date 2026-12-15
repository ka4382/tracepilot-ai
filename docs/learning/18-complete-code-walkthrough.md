# Walking a request through the entire stack

Follow one incident from a browser button to an exported decision. The browser creates the incident and starts investigation. backend/main.py schedules backend/runtime.py, which advances backend/graph.py. Tools return evidence, report validation checks references, and the browser posts the review decision.

## Follow the implementation

Open [frontend/app/page.tsx](../../frontend/app/page.tsx) and locate `start`. Follow the input through the code and compare the outcome.

> Investigate sample → TF-001 → awaiting_review → approve → export JSON

## Failure to recognize

A UI can show stale state after a concurrent change. The server remains authoritative and rejects invalid transitions.

## Interview practice

**Which file would you open first for an incorrect diagnosis?** Inspect the stored evidence, then the ranking provider and report gate in backend/graph.py.

**Which test demonstrates the full experience?** frontend/tests/workspace.spec.ts drives actual Chrome through creation, report, approval and export.

**What would you show a reviewer in five minutes?** Run a sample, open its citations, compare a sparse incident, show the measured A/B/C results and mention the real-model gap.

## Exercise

Give a five-minute walkthrough without notes, then trace every claim back to one file or test.

## Revision note

Inspect the stored evidence, then the ranking provider and report gate in backend/graph.py.
