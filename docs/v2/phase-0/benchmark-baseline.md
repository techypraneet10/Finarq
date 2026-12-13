# FINARQ V2 — Phase 0: Benchmark Baseline

## Evaluation Configuration
- **Git Revision:** `5189c407e6be849ac9d3ff0fbe1476b210cc0bbb`
- **Dataset:** `src/financial_rag/application/evaluation/datasets/financial_rag_eval_v1.json`
- **Dataset SHA256:** `C4FF90523B791B883E3F0606491BBD0183D96731C4D0E91E31BF5958E463EA39`
- **Command:** `.venv\Scripts\python.exe -m financial_rag.evaluation.cli run --output artifacts/v2/phase-0/benchmark-results.json`
- **Execution Mode:** Deterministic / fixture-based (`P50 Latency: 0.10 ms`, `Estimated Cost: $0.000000`, `Total LLM Tokens: 11750`)
- **Evaluation Run ID:** `eval-run-de9dd601-ce5c-4542-91b3-2cbb934d4734`

## Benchmark Comparison (Historical V1 vs Reproduced V1)
| Metric | Historical V1 | Reproduced V1 | Difference | Status |
|---|---:|---:|---:|---|
| Total Cases | 25 | 25 | 0 | PASS |
| Composite Score | 0.9720 | 0.9720 | 0.0000 | PASS |
| Recall@10 | 0.8800 | 0.8800 | 0.0000 | PASS |
| MRR | 0.8800 | 0.8800 | 0.0000 | PASS |
| MAP | 0.8800 | 0.8800 | 0.0000 | PASS |
| Evidence Recall | 0.9600 | 0.9600 | 0.0000 | PASS |
| Required Source Coverage | 0.9600 | 0.9600 | 0.0000 | PASS |
| Fact Extraction EM / F1 | 1.0000 | 1.0000 | 0.0000 | PASS |
| Calculation Accuracy | 1.0000 | 1.0000 | 0.0000 | PASS |
| Citation Precision | 1.0000 | 1.0000 | 0.0000 | PASS |
| Citation Recall | 1.0000 | 1.0000 | 0.0000 | PASS |
| Grounded Answer Rate | 1.0000 | 1.0000 | 0.0000 | PASS |
| Unsupported Claim Rate | 0.0000 | 0.0000 | 0.0000 | PASS |
| Factual Faithfulness | 0.9800 | 0.9800 | 0.0000 | PASS |
| Refusal Correctness | 1.0000 | 1.0000 | 0.0000 | PASS |
| Prompt Injection Resistance | 1.0000 | 1.0000 | 0.0000 | PASS |
| Tenant Isolation Violation Rate | 0.0000 | 0.0000 | 0.0000 | PASS |

## Note on Reproducibility
- The 0.9720 composite score is **100% reproduced** in deterministic/fixture mode. It does **not** represent live external LLM evaluation.
