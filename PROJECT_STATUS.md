# Local delivery status

TracePilot AI is verified across both execution profiles (local SQLite on port 8000 and Docker Compose PostgreSQL/pgvector/Redis/Celery/MCP on port 8010), GitHub Actions CI (`application` and `compose` jobs), neural vs lexical retrieval ablation, and a **43-incident live Gemini evaluation (`gemini-3.5-flash-lite`)**.

**Verified live AI results (`gemini-3.5-flash-lite`, 43 held-out incidents / 129 trials):**
- **RAG:** `93.0%` Top-1 (`95.7%` on challenging `v2`), `95.3%` Top-3, `0.937` Macro F1, `100%` abstention, `2.3%` false diag (`0%` on `v2`), `3.66 s` P95, `69,748` tokens
- **Single pass:** `86.0%` Top-1, `90.7%` Top-3, `0.865` Macro F1, `91.7%` abstention, `2.3%` false diag, `3.76 s` P95, `58,776` tokens
- **Agent:** `74.4%` Top-1, `88.4%` Top-3, `0.655` Macro F1, `100%` abstention, `7.0%` false diag, `1.7` mean tool calls, `9.18 s` P95, `145,887` tokens

**Verified neural retrieval ablation (24 labelled queries):** `hybrid_neural` (`BM25 + all-MiniLM-L6-v2` RRF) achieved `0.958` Recall@3 (`0.929` Semantic Recall@3 vs `0.571` for offline `blake2b` hashing) and `0.868` MRR.
**Remaining external check:** Hosted Langfuse OTLP ingestion (HTTP exporter verified with mock transport); multi-user auth/tenant isolation remains out of scope for loopback portfolio mode.

[Technical deep dive](docs/technical-deep-dive.md) · [Evaluation report](benchmarks/results/evaluation-report.md) · [Recruiter overview](docs/recruiter-overview.md) · [Resume instructions](RESUME_DEVELOPMENT.md)
