# Requests, resources and background work

A short request starts an investigation and lets the browser watch it. FastAPI validates the incident body. POST returns an ID. A separate POST returns a queued checkpoint and schedules work. The browser opens a stream and reads status until review.

## Follow the implementation

Open [backend/main.py](../../backend/main.py) and locate `make_app`. Follow the input through the code and compare the outcome.

> POST /api/incidents → 201, POST /api/incidents/{id}/investigate → 202

## Failure to recognize

A busy event loop makes every browser wait. Keep network calls asynchronous and isolate sustained CPU work in workers.

## Interview practice

**Why return 202?** The job exists and can be observed while its investigation is incomplete.

**How do clients recover missed updates?** They reconnect with the last event ID and read durable sequence numbers.

**What does readiness test?** A query on the migrated incident table, which verifies database access as well as process availability.

## Exercise

Use /docs to create a custom incident and follow its ID through the API.

## Revision note

The job exists and can be observed while its investigation is incomplete.
