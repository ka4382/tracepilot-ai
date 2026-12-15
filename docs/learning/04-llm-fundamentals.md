# Structured model decisions

A model proposes a tool and hypotheses. The application validates the proposal before acting. The adapter sends a schema, an allowlist, known labels and observed evidence. It parses JSON into a Decision. Malformed output or a disallowed tool produces a failure checkpoint.

## Follow the implementation

Open [backend/providers.py](../../backend/providers.py) and locate `decide`. Follow the input through the code and compare the outcome.

> A valid search_logs decision → one scoped read. An unlisted tool → ProviderError

## Failure to recognize

Transport retries can repeat metered requests. The adapter bounds attempts and records returned usage; missing usage cannot establish a real cost.

## Interview practice

**Why set temperature to zero?** It reduces sampling variation. Provider changes and inference can still change outputs.

**What is the difference between input and output tokens?** They represent encoded prompt content and generated content. The adapter records the provider-reported total.

**What does a schema prove?** It proves structure and types. The report builder checks evidence and causal support separately.

## Exercise

Change the mock response to an invalid JSON value and inspect the worker failure.

## Revision note

It reduces sampling variation. Provider changes and inference can still change outputs.
