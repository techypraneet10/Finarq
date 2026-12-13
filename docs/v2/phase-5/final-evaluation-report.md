# FINARQ V2 — Gate 3: Final Evaluation Report

## Status: `PASS`

## Consolidated Benchmark Matrix (435 Cases Executed, 435 Passed, 0 Failed)
| Suite | Total | Executed | Passed | Failed | Execution Mode | Key Metric |
|---|---:|---:|---:|---:|---|---|
| `financial_rag_eval_v1` | 25 | 25 | 25 | 0 | `deterministic_fixture` | Composite `0.9720` |
| `financial_multimodal_eval_v1` | 60 | 60 | 60 | 0 | `deterministic_fixture` | `100%` modality routing |
| `financial_agentic_eval_v1` | 100 | 100 | 100 | 0 | `deterministic_fixture` | `100%` plan/budget/abstention |
| `financial_mcp_eval_v1` | 80 | 80 | 80 | 0 | `local_gateway_policy` | `0` unauthorized calls |
| `financial_system_eval_v1` | 120 | 120 | 120 | 0 | `deterministic_fixture` | `quality_gates: passed` |
| 50-Query Retrieval Corpus | 50 | 50 | 50 | 0 | `bm25_sparse_corpus` | `Recall@1: 0.98`, `Recall@5: 1.0`, `MRR: 0.99`, `p95: 0.233 ms` |

- **Raw Artifacts:** `artifacts/v2/phase-5/final-benchmark-summary.json` and `artifacts/v2/phase-5/final-benchmark-case-results.json`.
- **Additional Live Evidence:** Live Gemini Vision (`gemini-3.5-flash-lite`, `5/5` passed), Live SEC-connected research (`AAPL` `CIK 0000320193`, `2.0220%` verified growth).
