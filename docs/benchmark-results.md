# Measured deterministic evaluation

The seed-31 held-out run compared 20 cases per system. All achieved 20/20 top-1, citation precision and recall of 1.0, and correct abstention on each labelled abstention. Agent mean calls were 4.2, P95 was 15.72 ms. Single-pass P95 was 0.17 ms and RAG P95 was 0.41 ms. All ten retrieval queries ranked their target first. The clock covers local graph execution and excludes browser, MCP subprocess startup and database writes.

The deterministic provider recognizes authored fixture vocabulary. This establishes regression behavior and reveals orchestration overhead. There is no measured live-model accuracy advantage. See [raw trials](../benchmarks/results/trials.json), [summary](../benchmarks/results/summary.json), [comparison](../benchmarks/results/comparison.csv) and [latency chart](../benchmarks/results/latency.svg).
