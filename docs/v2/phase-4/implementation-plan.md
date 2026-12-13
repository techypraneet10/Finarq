# FINARQ V2 — Phase 4: LLM Evaluation, Observability & LLMOps Implementation Plan

## 1. Architecture Decisions
- **Experiment Tracking & Prompt Registry:** Built directly into `src/financial_rag/application/llmops/` (no external MLflow/Langfuse server required locally, preserving Windows compatibility and zero-cost local execution).
- **Model Registry, Routing, Resilience & Cost Accounting:** Policy-driven `ModelRouter` + `UsageLedger` + `PromptRegistry` + `ExperimentTracker` + `FeedbackStore` integrated with `api/v1/endpoints/llmops.py`.
- **Unified Evaluation & 120-Case System Benchmark:** Measures actual retrieval Recall@5 / MRR on a real indexed corpus, table-cell exact match, deterministic financial calculation accuracy, citation resolution, and quality regression gates.
