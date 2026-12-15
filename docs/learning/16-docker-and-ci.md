# Reproducing the full profile

Containers give the API, worker and data stores a shared, reproducible environment. Compose starts PostgreSQL with pgvector, Redis, the API and a Celery worker. The API serves the built Next.js export. CI builds the image and drives the same loopback smoke test.

## Follow the implementation

Open [docker-compose.yml](../../docker-compose.yml) and locate `worker`. Follow the input through the code and compare the outcome.

> Healthy database and broker → healthy API → worker available

## Failure to recognize

Container startup order alone cannot establish readiness. Health checks and an actual end-to-end investigation cover different failure modes.

## Interview practice

**Why use a multi-stage build?** Node builds static assets. The runtime image serves the exported files through Python.

**Why bind the published port to loopback?** This single-user demonstration assumes a trusted local operator.

**How is CI distinct from local tests?** CI runs in a fresh Linux environment on a GitHub event. Local verification cannot establish hosted CI status.

## Exercise

Read the Compose dependency graph and identify which services have no host ports.

## Revision note

Node builds static assets. The runtime image serves the exported files through Python.
