# Validation at the Python boundary

A typed object gives a noisy JSON request a predictable shape. Pydantic validates the service and tool budget, checks line lengths and normalises uploaded text. The request reaches the database only after validation succeeds.

## Follow the implementation

Open [backend/domain.py](../../backend/domain.py) and locate `IncidentInput`. Follow the input through the code and compare the outcome.

> A budget of 0 → HTTP 422. A line containing token=fixture → token=[redacted]

## Failure to recognize

An annotation alone does not validate a browser request. Send an unsupported service and inspect the validation response.

## Interview practice

**Why use a list default factory?** Each incident gets its own list of uploaded lines.

**Why measure bytes and characters separately?** A file transfer limit constrains bytes. A line limit constrains what the display and model receive.

**What does extra=forbid catch?** Unexpected request keys, including attempts to supply an unrecognised execution option.

## Exercise

Add a new fictional service and a test for an invalid service spelling.

## Revision note

Each incident gets its own list of uploaded lines.
