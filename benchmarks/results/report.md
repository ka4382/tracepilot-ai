# Investigation benchmark
DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 20 test cases
| System | Top-1 | Citation recall | P95 ms |
|---|---:|---:|---:|
| Single pass | 1.000 | 1.0 | 0.17 |
| RAG | 1.000 | 1.0 | 0.41 |
| Agent | 1.000 | 1.0 | 15.72 |

## Failure analysis
0 wrong or failed trials out of 60. See trials.json for predictions and expected citations.
A rule-based provider shares the synthetic vocabulary. These results establish harness behavior only. Compare latency alongside the unequal call budgets.
