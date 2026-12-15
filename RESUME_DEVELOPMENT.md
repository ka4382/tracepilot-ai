# Resume TracePilot development

**Current state.** Published to `https://github.com/ka4382/tracepilot-ai` (`main`). All Phase 26 real AI validation, live 43-incident benchmarking (`gemini-3.5-flash-lite`), `all-MiniLM-L6-v2` neural retrieval ablation, UI screenshots, and recruiter documentation are complete and verified.

**Verified live & local metrics:**
- **Live Benchmark (`gemini-3.5-flash-lite`, 43 held-out cases / 129 trials):** `RAG 93.0%` Top-1 (`95.7%` on `v2`, `69,748` tokens), `Single pass 86.0%` (`58,776` tokens), `Agent 74.4%` (`88.4%` Top-3, `100%` abstention, `145,887` tokens). Archived in `benchmarks/results/live/`.
- **Neural Retrieval Ablation (24 queries):** `hybrid_neural` (`BM25 + all-MiniLM-L6-v2`) achieved `0.958` Recall@3 / `0.868` MRR (`0.929` Semantic Recall@3 vs `0.571` for `hybrid_hashing`). Archived in `benchmarks/results/retrieval_comparison.json`.
- **Tests:** 32 backend tests (`86%` coverage), Ruff, mypy, ESLint, Next.js build, 2 Playwright E2E tests, Docker Compose smoke, and GitHub Actions CI (`application` + `compose`) passing.

**Outstanding external optional dependency:**
- Hosted Langfuse OTLP ingestion (`LANGFUSE_BASE_URL`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_PROJECT_ID` in git-ignored `.env`).

**Quick verification commands:**
```powershell
git status -sb
.\scripts\test.ps1
.\.venv\Scripts\python.exe -m benchmarks.evaluate --retrieval-eval
.\.venv\Scripts\python.exe -m benchmarks.evaluate --live --split test --suite all   # resumes from checkpoint.jsonl cleanly
```
