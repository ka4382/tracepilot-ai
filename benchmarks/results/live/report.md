# Investigation benchmark
LIVE MODEL · gemini-3.5-flash-lite · 43/43 test cases (all, status=complete)
| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.860 | 0.865 | 0.68 | 0.84 | 0.92 | 0.023 | 3759.53 | 58776 |
| RAG | 0.930 | 0.937 | 0.75 | 0.94 | 1.00 | 0.023 | 3657.21 | 69748 |
| Agent | 0.744 | 0.655 | 0.71 | 0.68 | 1.00 | 0.070 | 9175.52 | 145887 |

## Failure analysis
20 wrong or failed trials out of 129. See trials.json for predictions and expected citations.
- Agent / baseline: 5
- Agent / multi_service_cascade: 1
- Agent / novel_unseen_cause: 2
- Agent / paraphrase_and_irrelevant_deploy: 1
- Agent / paraphrase_and_noise: 2
- RAG / baseline: 2
- RAG / multi_service_cascade: 1
- Single pass / baseline: 3
- Single pass / multi_service_cascade: 1
- Single pass / paraphrase_and_noise: 1
- Single pass / semantic_contradiction: 1
