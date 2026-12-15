# TracePilot AI Evaluation Report

Deterministic test-double baselines are separated strictly from live LLM evaluations.

## deterministic_v1 (DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 20 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 1.000 | 1.000 | 1.00 | 1.00 | 1.00 | 0.000 | 0.0 | 0.13 | 0 |
| RAG | 1.000 | 1.000 | 1.00 | 1.00 | 1.00 | 0.000 | 1.0 | 0.38 | 0 |
| Agent | 1.000 | 1.000 | 1.00 | 1.00 | 1.00 | 0.000 | 4.2 | 16.40 | 0 |

## deterministic_v2 (DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 23 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.348 | 0.043 | n/a | 0.00 | 1.00 | 0.000 | 0.0 | 0.16 | 0 |
| RAG | 0.348 | 0.043 | n/a | 0.00 | 1.00 | 0.000 | 1.0 | 0.43 | 0 |
| Agent | 0.348 | 0.043 | n/a | 0.00 | 1.00 | 0.000 | 5.0 | 16.09 | 0 |

## deterministic_all (DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 43 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 0.0 | 0.16 | 0 |
| RAG | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 1.0 | 0.42 | 0 |
| Agent | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 4.6 | 13.44 | 0 |

## Live model status

Live model evaluation is pending an authorized API credential (`GEMINI_API_KEY` or `OPENAI_API_KEY`) or local Ollama model.
Run `python -m benchmarks.evaluate --live --suite all` after configuring a live provider to populate `benchmarks/results/live/`.
