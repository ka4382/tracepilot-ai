# Evaluation contract v1
Freeze the fixtures, split and scorer before running the held-out split. IDs, labels and split metadata stay in the evaluator. Group all variants of a cause family together. Seed 31 produces 40 development and 20 test incidents. Sparse, conflicting and healthy alerts use the canonical label `abstain`.

| System | Access to evidence | Decision budget |
|---|---|---|
| A · Single pass | All raw observations for this incident | One synthesis |
| B · RAG | Same observations plus top three runbook sections | One retrieval and one synthesis |
| C · Agent | Same observations through scoped tools plus the same document index | Up to six tools and seven decisions |

Live demo snapshots additionally resolve synthetic release excerpts, topology and request IDs from data/runtime-context.json. The evaluator deliberately uses the frozen v1 observations for all three systems; those optional viewer details are outside this benchmark.

Use the same provider/model for all three. These budgets compare operational designs and are unequal in calls and latency. The deterministic provider was written with fixture vocabulary; its accuracy tests the harness and cannot estimate generalization. The small benchmark contains related templates even across distinct families. A live benchmark requires explicit operator selection and spending authorization.

Top-1 is exact diagnosis agreement, including correct abstention. Top-3 counts the final diagnosis plus ranked alternatives up to three distinct labels. Macro F1 averages label F1 over the union of truth and prediction. Citation precision and recall pool predicted and required observation IDs across cases. Correct abstention is abstentions on ground-truth abstention cases divided by their count. False diagnosis is incorrect positive diagnoses divided by all cases. Completion counts successful report generation. Tool success divides successful recorded calls by attempts. Verification replays eligible toy checks after simulated benchmark approval, divided by eligible checks. Return null for undefined denominators. Use nearest-rank P50 and P95 and wall-clock milliseconds. Token counts use provider usage. Estimated cost stays null without verified pricing.

Retrieval uses ten independent labelled queries. Each references a document stem and section. Score precision@3 against the first three retrieved entries, recall@3 as any hit, and reciprocal rank within the first three. Timings are machine-specific. Record failure details and per-case outputs for inspection.
