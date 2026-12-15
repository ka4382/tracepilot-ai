# Following a failed investigation

Start at the last durable event and reproduce the smallest failing boundary. The failure test selects a live adapter with a missing model ID. The worker stores a failed checkpoint and a classified error. The report is never presented as a successful demo fallback.

## Follow the implementation

Open [tests/test_runtime.py](../../tests/test_runtime.py) and locate `test_provider_failure_checkpoint`. Follow the input through the code and compare the outcome.

> Invalid model configuration → failed run with a provider error

## Failure to recognize

Repeated retries cannot repair invalid configuration. A checkpoint retains its model identity for reproducibility; a newly configured incident can start a fresh run.

## Interview practice

**Which failure should be retried?** Transient transport errors and selected temporary HTTP errors have a bounded retry path.

**What is the first check for missing live events?** Read /timeline and compare sequence numbers with the stream cursor.

**How do you debug a slow browser workflow?** Compare API latency, graph timings, tool durations and browser network activity before changing the model.

## Exercise

Inject a malformed provider response, inspect the error, then restore the mock and run the suite.

## Revision note

Transient transport errors and selected temporary HTTP errors have a bounded retry path.
