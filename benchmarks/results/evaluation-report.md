# TracePilot AI Evaluation Report

Deterministic test-double baselines are separated strictly from live LLM evaluations.

## deterministic_v1 (DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 20/20 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 1.000 | 1.000 | 1.00 | 1.00 | 1.00 | 0.000 | 0.0 | 0.19 | 0 |
| RAG | 1.000 | 1.000 | 1.00 | 1.00 | 1.00 | 0.000 | 1.0 | 0.43 | 0 |
| Agent | 1.000 | 1.000 | 1.00 | 1.00 | 1.00 | 0.000 | 4.2 | 17.24 | 0 |

## deterministic_v2 (DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 23/23 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.348 | 0.043 | n/a | 0.00 | 1.00 | 0.000 | 0.0 | 0.37 | 0 |
| RAG | 0.348 | 0.043 | n/a | 0.00 | 1.00 | 0.000 | 1.0 | 0.80 | 0 |
| Agent | 0.348 | 0.043 | n/a | 0.00 | 1.00 | 0.000 | 5.0 | 18.57 | 0 |

## deterministic_all (DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 43/43 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 0.0 | 0.21 | 0 |
| RAG | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 1.0 | 0.68 | 0 |
| Agent | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 4.6 | 16.58 | 0 |

## live_v1 (LIVE MODEL · gemini-3.5-flash-lite · 20/20 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.850 | 0.822 | 0.81 | 0.81 | 1.00 | 0.000 | 0.0 | 2902.38 | 25930 |
| RAG | 0.900 | 0.891 | 0.83 | 0.94 | 1.00 | 0.050 | 1.0 | 3023.16 | 30929 |
| Agent | 0.750 | 0.653 | 0.79 | 0.81 | 1.00 | 0.100 | 1.9 | 9175.52 | 71921 |

## live_v2 (LIVE MODEL · gemini-3.5-flash-lite · 23/23 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.870 | 0.885 | 0.59 | 0.87 | 0.88 | 0.043 | 0.0 | 4113.63 | 32846 |
| RAG | 0.957 | 0.967 | 0.68 | 0.93 | 1.00 | 0.000 | 1.0 | 5149.59 | 38819 |
| Agent | 0.739 | 0.647 | 0.62 | 0.53 | 1.00 | 0.043 | 1.6 | 8921.31 | 73966 |

## live_model (LIVE MODEL · gemini-3.5-flash-lite · 43/43 test cases)

| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | Mean calls | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.860 | 0.865 | 0.68 | 0.84 | 0.92 | 0.023 | 0.0 | 3759.53 | 58776 |
| RAG | 0.930 | 0.937 | 0.75 | 0.94 | 1.00 | 0.023 | 1.0 | 3657.21 | 69748 |
| Agent | 0.744 | 0.655 | 0.71 | 0.68 | 1.00 | 0.070 | 1.7 | 9175.52 | 145887 |
