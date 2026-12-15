# Reconstructing execution from evidence

A timeline should explain what happened without exposing model reasoning. The database holds each step and timing. Optional OTLP export sends identifiers, model, token and call counts. Export errors leave the local investigation intact.

## Follow the implementation

Open [backend/telemetry.py](../../backend/telemetry.py) and locate `export_trace`. Follow the input through the code and compare the outcome.

> One report → a metadata-only Langfuse span when configured

## Failure to recognize

Traces can leak raw inputs if fields are copied indiscriminately. A mock transport test inspects the actual request body.

## Interview practice

**Why keep correlation IDs?** They associate an HTTP response with its structured request log.

**Why avoid high-cardinality IDs as metric labels?** Every distinct label set creates another time series and raises storage costs.

**Which duration does the tool history measure?** Elapsed wall time around the tool call, including transport overhead when MCP is selected.

## Exercise

Compare /metrics before and after one run, then locate the same work in its event timeline.

## Revision note

They associate an HTTP response with its structured request log.
