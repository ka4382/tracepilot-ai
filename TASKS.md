# Acceptance checks

## Phases 0–25 (Baseline, Audit, `v2` Dataset, GitHub CI, UI & Docs)
- [x] FastAPI, LangGraph, MCP stdio, hybrid RAG, SQLite/PostgreSQL checkpoints, Next.js console
- [x] 108 scenarios across 30 family-disjoint families (`v1` + 48 challenging `v2`)
- [x] GitHub publication, green GitHub Actions CI (`application` + `compose`), fresh-clone verification

## Phase 26 — Real AI Validation & Final Portfolio Completion
- [x] Verify `GEMINI_API_KEY` in git-ignored `.env`, list official Gemini models, execute live minimal + end-to-end HTTP investigations (`gemini-3.5-flash-lite`)
- [x] Implement JSONL checkpointing, duplicate prevention, quota pacing & `load_dotenv()` in `benchmarks/evaluate.py`
- [x] Run dev smoke evaluation (`4` cases) and full held-out test evaluation (`43` cases / `129` trials: `v1` + `v2`) saved to `benchmarks/results/live/`
- [x] Implement optional `sentence-transformers` (`all-MiniLM-L6-v2`, 384-dim) with disk caching, `v002` pgvector migration, and 24-query retrieval ablation
- [x] Audit contrasting live agent tool sequences (`TF-001`, `TF-063`, `TF-071`, `TF-081`, `TF-003`) & document findings
- [x] Update README, recruiter docs, demo script, evaluation screenshot, final tests, and secret scan
- [ ] Verify hosted Langfuse OTLP ingestion (optional; requires external Langfuse credentials)
