# Technical interview questions

## From a symptom to a reviewed report

**1. Why keep the action separate from the diagnosis?** A report is a claim about observations. Approval is a separate state transition with a recorded reviewer decision.

**2. Why use fictional incidents?** They make faults reproducible and allow a reviewer to inspect observations and labels without customer data.

**3. How would you demonstrate uncertainty?** Open TF-003 and point to its evidence inventory and abstention, then compare with the independent release record in TF-001.

[Implementation](../../backend/main.py) · [Practice exercise](../learning/00-project-overview.md)

## Validation at the Python boundary

**4. Why use a list default factory?** Each incident gets its own list of uploaded lines.

**5. Why measure bytes and characters separately?** A file transfer limit constrains bytes. A line limit constrains what the display and model receive.

**6. What does extra=forbid catch?** Unexpected request keys, including attempts to supply an unrecognised execution option.

[Implementation](../../backend/domain.py) · [Practice exercise](../learning/01-python-foundations.md)

## Requests, resources and background work

**7. Why return 202?** The job exists and can be observed while its investigation is incomplete.

**8. How do clients recover missed updates?** They reconnect with the last event ID and read durable sequence numbers.

**9. What does readiness test?** A query on the migrated incident table, which verifies database access as well as process availability.

[Implementation](../../backend/main.py) · [Practice exercise](../learning/02-fastapi.md)

## Snapshots, constraints and transactions

**10. Why have a unique incident_id on investigations?** Repeated start requests resolve to the same investigation.

**11. What is a compare-and-swap update?** The WHERE clause includes the previously read version. A row count of zero tells the caller that another writer won.

**12. Why store evidence in JSON?** An immutable incident snapshot is easy to reconstruct. Large-scale filtering would benefit from normalized evidence rows.

[Implementation](../../backend/runtime.py) · [Practice exercise](../learning/03-databases.md)

## Structured model decisions

**13. Why set temperature to zero?** It reduces sampling variation. Provider changes and inference can still change outputs.

**14. What is the difference between input and output tokens?** They represent encoded prompt content and generated content. The adapter records the provider-reported total.

**15. What does a schema prove?** It proves structure and types. The report builder checks evidence and causal support separately.

[Implementation](../../backend/providers.py) · [Practice exercise](../learning/04-llm-fundamentals.md)

## LangChain ecosystem and provider boundaries

**16. Does TracePilot use a LangChain chat-model wrapper?** Its active provider path uses HTTPX and Pydantic. LangGraph supplies orchestration.

**17. How would a LangChain chat model fit?** Implement the same decide contract, translate structured output and usage, and keep the existing permission checks.

**18. What would you test before replacing an adapter?** Retry bounds, JSON validation, known tool selection, token usage and explicit failures.

[Implementation](../../backend/providers.py) · [Practice exercise](../learning/05-langchain.md)

## Conditional graphs and checkpoint boundaries

**19. What does a node return?** A state update, which LangGraph merges before choosing the next edge.

**20. How does recovery select a starting node?** The stored phase is the destination of the last committed step.

**21. Why have a terminal report node?** It applies the same application-level citation rules regardless of provider.

[Implementation](../../backend/graph.py) · [Practice exercise](../learning/06-langgraph.md)

## Tool selection and replanning

**22. How do you distinguish the demo from model-driven planning?** The UI identifies DEMO MODE. Live adapters request an explicit model decision on each planning pass.

**23. Can an agent always improve accuracy?** The deterministic comparison tied on accuracy and the additional tools increased latency.

**24. Why track used tools?** It prevents a planner from consuming its budget repeating the same read.

[Implementation](../../backend/providers.py) · [Practice exercise](../learning/07-agentic-ai.md)

## Representing text numerically

**25. Why normalize vectors?** It reduces length effects and makes cosine comparison a dot product.

**26. What is a hash collision?** Distinct terms can occupy the same dimension and create false similarity.

**27. How would you evaluate a new encoder?** Use a frozen labelled query set and measure ranking improvement, latency and index migration cost.

[Implementation](../../backend/retrieval.py) · [Practice exercise](../learning/08-embeddings.md)

## Persisting a vector index

**28. Which distance operator is used?** pgvector's cosine distance operator, <=>.

**29. Does this implementation use approximate nearest neighbors?** It uses exact ranking over a small corpus. No ANN index is needed at this size.

**30. What would change at large scale?** Benchmark an HNSW or IVFFlat index, tune recall and manage index rebuilds.

[Implementation](../../backend/vector.py) · [Practice exercise](../learning/09-vector-databases.md)

## Hybrid retrieval and citations

**31. Why combine ranks instead of scores?** BM25 and cosine use different score scales. Rank fusion avoids calibrating those scales.

**32. What does IDF do?** It gives more weight to terms that occur in fewer corpus documents.

**33. How does a citation survive an edit?** The run stores the retrieved text snapshot and versioned section ID. New ingestion produces a new ID.

[Implementation](../../backend/retrieval.py) · [Practice exercise](../learning/10-rag.md)

## Typed tools across a process boundary

**34. Who selects the fixture scope?** The parent process, before the model can call any tool.

**35. Can a tool name grant approval?** Approval is a separate parent-controlled capability. The unapproved MCP verification call fails.

**36. Why exercise a real subprocess?** An in-process unit test cannot detect transport negotiation or response-envelope mismatches.

[Implementation](../../backend/mcp_client.py) · [Practice exercise](../learning/11-mcp.md)

## Memory, recovery and evidence deduplication

**37. How is long-term context bounded?** Historical retrieval reads curated training notes. It never queries benchmark labels or previous held-out reports.

**38. How are evidence duplicates handled?** The graph merges observations into a map keyed by evidence ID.

**39. Why is a lease insufficient on its own?** A slow former owner may return after expiry. Version checks fence off stale writes.

[Implementation](../../backend/runtime.py) · [Practice exercise](../learning/12-agent-memory.md)

## Comparing three investigation designs

**40. How is macro F1 calculated?** Compute F1 per observed truth or predicted label and average equally across labels.

**41. What is leakage between variants?** A nearly identical scenario in both dev and test can make the test resemble memorization.

**42. How do you interpret P95 with 20 cases?** Nearest-rank P95 is the 19th ordered value. It is noisy at that sample size.

[Implementation](../../benchmarks/evaluate.py) · [Practice exercise](../learning/13-evaluation.md)

## Reconstructing execution from evidence

**43. Why keep correlation IDs?** They associate an HTTP response with its structured request log.

**44. Why avoid high-cardinality IDs as metric labels?** Every distinct label set creates another time series and raises storage costs.

**45. Which duration does the tool history measure?** Elapsed wall time around the tool call, including transport overhead when MCP is selected.

[Implementation](../../backend/telemetry.py) · [Practice exercise](../learning/14-observability.md)

## Making retries and concurrency safe

**46. What is the consistency boundary?** One checkpoint update and one event insertion share a transaction.

**47. How would you isolate tenants?** Add authenticated principals, tenant-scoped resource keys, policies on every query and multi-tenant tests before any external rollout.

**48. Which part will scale poorly first?** Large JSON snapshots rewritten each step and status aggregation over them. Profile before normalizing evidence and counters.

[Implementation](../../backend/runtime.py) · [Practice exercise](../learning/15-system-design.md)

## Reproducing the full profile

**49. Why use a multi-stage build?** Node builds static assets. The runtime image serves the exported files through Python.

**50. Why bind the published port to loopback?** This single-user demonstration assumes a trusted local operator.

**51. How is CI distinct from local tests?** CI runs in a fresh Linux environment on a GitHub event. Local verification cannot establish hosted CI status.

[Implementation](../../docker-compose.yml) · [Practice exercise](../learning/16-docker-and-ci.md)

## Following a failed investigation

**52. Which failure should be retried?** Transient transport errors and selected temporary HTTP errors have a bounded retry path.

**53. What is the first check for missing live events?** Read /timeline and compare sequence numbers with the stream cursor.

**54. How do you debug a slow browser workflow?** Compare API latency, graph timings, tool durations and browser network activity before changing the model.

[Implementation](../../tests/test_runtime.py) · [Practice exercise](../learning/17-debugging.md)

## Walking a request through the entire stack

**55. Which file would you open first for an incorrect diagnosis?** Inspect the stored evidence, then the ranking provider and report gate in backend/graph.py.

**56. Which test demonstrates the full experience?** frontend/tests/workspace.spec.ts drives actual Chrome through creation, report, approval and export.

**57. What would you show a reviewer in five minutes?** Run a sample, open its citations, compare a sparse incident, show the measured A/B/C results and mention the real-model gap.

[Implementation](../../frontend/app/page.tsx) · [Practice exercise](../learning/18-complete-code-walkthrough.md)
