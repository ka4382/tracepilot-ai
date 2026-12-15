# Investigation benchmark
DETERMINISTIC TEST DOUBLE · ticketflow-rules-v1 · 43/43 test cases (all, status=complete)
| System | Top-1 | Macro F1 | Citation precision | Citation recall | Abstention | False diag | P95 ms | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single pass | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 0.21 | 0 |
| RAG | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 0.68 | 0 |
| Agent | 0.651 | 0.574 | 1.00 | 0.52 | 1.00 | 0.000 | 16.58 | 0 |

## Failure analysis
45 wrong or failed trials out of 129. See trials.json for predictions and expected citations.
- Agent / multi_service_cascade: 2
- Agent / novel_unseen_cause: 6
- Agent / paraphrase_and_irrelevant_deploy: 2
- Agent / paraphrase_and_noise: 3
- Agent / similar_symptom_disambiguation: 2
- RAG / multi_service_cascade: 2
- RAG / novel_unseen_cause: 6
- RAG / paraphrase_and_irrelevant_deploy: 2
- RAG / paraphrase_and_noise: 3
- RAG / similar_symptom_disambiguation: 2
- Single pass / multi_service_cascade: 2
- Single pass / novel_unseen_cause: 6
- Single pass / paraphrase_and_irrelevant_deploy: 2
- Single pass / paraphrase_and_noise: 3
- Single pass / similar_symptom_disambiguation: 2
