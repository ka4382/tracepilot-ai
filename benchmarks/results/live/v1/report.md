# Investigation benchmark
LIVE MODEL · gemini-3.5-flash-lite · 20/20 test cases (v1, status=complete)
| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.850 | 0.822 | 0.81 | 0.81 | 1.00 | 0.000 | 2902.38 | 25930 |
| RAG | 0.900 | 0.891 | 0.83 | 0.94 | 1.00 | 0.050 | 3023.16 | 30929 |
| Agent | 0.750 | 0.653 | 0.79 | 0.81 | 1.00 | 0.100 | 9175.52 | 71921 |

## Failure analysis
10 wrong or failed trials out of 60. See trials.json for predictions and expected citations.
- Agent / baseline: 5
- RAG / baseline: 2
- Single pass / baseline: 3
