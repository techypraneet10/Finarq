# FINARQ v2.0.0-rc1 — Release Manifest

- **Release Candidate:** `v2.0.0-rc1`
- **Base Commit:** `5189c407e6be849ac9d3ff0fbe1476b210cc0bbb` (branch `main`, with local Phase 0–5 additions)
- **Backend Tests:** `381` functional passed + `1` performance passed (`< 200 ms` p95), verified across 2 consecutive runs.
- **Frontend Tests & Build:** `22` Vitest passed (5 files), `tsc --noEmit` 0 errors, `vite build` succeeded.
- **Static Analysis:** `ruff check src tests` passed; `mypy src` 0 issues across `207` source files.
- **Benchmarks:**
  - V1 25-case (`financial_rag_eval_v1`): Composite Score `0.9720`, `0` regressions.
  - 50-query Retrieval Corpus: `Recall@1: 0.98`, `Recall@5: 1.0`, `Recall@10: 1.0`, `MRR: 0.99`.
  - Phase 1 Multimodal (`financial_multimodal_eval_v1`): 60 cases (`55/55` non-ambiguous modality routing).
  - Phase 2 Agentic (`financial_agentic_eval_v1`): 100 cases (`100/100` valid plans, `100/100` budget compliant, `10/10` abstention).
  - Phase 3 MCP (`financial_mcp_eval_v1`): 80 cases (`80/80` passed, `0` unauthorized).
  - Phase 4 System (`financial_system_eval_v1`): 120 cases (`quality_gates: passed`).
