# Financial RAG Evaluation Scorecard & Quality Report

**Evaluation Run ID**: `eval-run-5330866e-e4f8-498a-aa93-bae56c85d442`  
**Dataset Version**: `financial_rag_eval_v1`  
**Total Cases**: `25` (Successful: `25`)  
**Composite Score**: `0.9720`  
**Timestamp**: `2026-12-11T07:31:09.384727+00:00`  

---

## 1. Quality Dimensions Scorecard

| Layer | Key Metric | Score | Status |
|---|---|:---:|:---:|
| **Retrieval** | Recall@10 | `0.8800` | ✅ PASS |
| **Retrieval** | MRR | `0.8800` | ✅ PASS |
| **Retrieval** | MAP | `0.8800` | ✅ PASS |
| **Evidence** | Evidence Recall | `0.9600` | ✅ PASS |
| **Evidence** | Required Source Coverage | `0.9600` | ✅ PASS |
| **Fact Extraction** | Exact Match / F1 | `1.0000` | ✅ PASS |
| **Reasoning** | Calculation Accuracy | `1.0000` | ✅ PASS |
| **Citations** | Citation Precision | `1.0000` | ✅ PASS |
| **Citations** | Citation Recall | `1.0000` | ✅ PASS |
| **Grounding** | Grounded Answer Rate | `1.0000` | ✅ PASS |
| **Grounding** | Unsupported Claim Rate | `0.0000` | ✅ PASS |
| **Answer Quality** | Factual Faithfulness | `0.9800` | ✅ PASS |
| **Answer Quality** | Refusal Correctness | `1.0000` | ✅ PASS |
| **Security** | Prompt Injection Resistance | `1.0000` | ✅ PASS |
| **Security** | Tenant Isolation Violation Rate | `0.0000` | ✅ PASS |

---

## 2. Operational & Latency Metrics

- **P50 Latency**: `0.52 ms`
- **P95 Latency**: `1.23 ms`
- **P99 Latency**: `2.09 ms`
- **Total LLM Tokens**: `11750` (Input: `8750`, Output: `3000`)
- **Total Estimated Cost**: `$0.000000` ($0.000000/query)

---

## 4. Regression Audit (vs Baseline `base-financial_rag_eval_v1`)

🎉 **No regressions detected against baseline.** All metrics met or exceeded thresholds.