# Known limitations

- The incident dataset and isolated recovery components are synthetic (TicketFlow). While `v2` eliminates `v1` vocabulary coupling, synthetic snapshots contain 5–8 evidence rows rather than multi-megabyte production log streams—which favors single-turn `RAG` (`93.0%` Top-1) over multi-step `Agent` tool loops (`74.4%` Top-1, `88.4%` Top-3).
- Live model accuracy (`gemini-3.5-flash-lite`) exhibits modest run-to-run variance on borderline single-tool stops (e.g., `TF-076` replanned to `abstain` in one audit run after calling `get_service_metrics`, but stopped early after `search_logs` in another).
- Optional neural retrieval (`all-MiniLM-L6-v2`, 384-dim) requires installing `requirements-semantic.txt` and increases query latency from ~0.2 ms (offline `blake2b` 192-dim hashing) to ~15 ms on CPU.
- Hosted Langfuse OTLP ingestion is contract-tested with HTTP test doubles only; live ingestion requires external Langfuse credentials.
- Human approval executes a predefined, isolated toy check where mapped; unmapped causes record the review decision without an executable replay.
- Each graph update snapshots JSON state and `/metrics` scans stored checkpoints, requiring optimization before high-volume traffic.
- Both execution profiles assume a single trusted loopback operator; public or multi-tenant deployment requires authentication, tenant authorization, rate/token budgets, and TLS.
