# Investigation benchmark
LIVE MODEL · gemini-3.5-flash-lite · 23/23 test cases (v2, status=complete)
| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.870 | 0.885 | 0.59 | 0.87 | 0.88 | 0.043 | 4113.63 | 32846 |
| RAG | 0.957 | 0.967 | 0.68 | 0.93 | 1.00 | 0.000 | 5149.59 | 38819 |
| Agent | 0.739 | 0.647 | 0.62 | 0.53 | 1.00 | 0.043 | 8921.31 | 73966 |

## Failure analysis
10 wrong or failed trials out of 69. See trials.json for predictions and expected citations.
- Agent / multi_service_cascade: 1
- Agent / novel_unseen_cause: 2
- Agent / paraphrase_and_irrelevant_deploy: 1
- Agent / paraphrase_and_noise: 2
- RAG / multi_service_cascade: 1
- Single pass / multi_service_cascade: 1
- Single pass / paraphrase_and_noise: 1
- Single pass / semantic_contradiction: 1
