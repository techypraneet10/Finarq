# Changelog

All notable changes to FINARQ are documented in this file.

## [v2.0.0-rc1] - 2026-12-11

### Added
- **Phase 0 / 0.1:** Baseline engineering audit, `TesseractOCRAdapter` (`v5.4.0.20240606`) with TSV bounding boxes and numeric safeguards (`detect_uncertain_numeric_tokens`), repository data hygiene (`.gitignore` for `data/storage/tenants/` and `data/qdrant/`), and dedicated `@pytest.mark.performance` lane (`ADR-001`, `< 200 ms` p95).
- **Phase 1 (Multimodal Intelligence):** Unified `MultimodalRegion` / `ChartRegion` / `ChartDataPoint` models, `PyMuPDFLayoutAnalyzer`, `ChartExtractor`, `GeminiVisionProvider` (`gemini-3.5-flash-lite`) + `FakeVisionProvider` (25 MP decompression-bomb guard), modality-aware `classify_query_modality()` routing in `RetrievalService`, and tenant-scoped `/api/v1/documents/{id}/regions` & `/pages/{page}/image` endpoints.
- **Phase 2 (Agentic Financial Research):** `compile_research_query`, bounded DAG `build_research_plan`, `ResearchOrchestrator` (corrective RAG, budgets, cancellation, audit trail), `FinancialToolRegistry` (server-side `tenant_id` binding), `Decimal` financial calculator (`growth_rate`, `margin`, `cagr`), `FinancialTruthGraph`, `detect_evidence_conflicts`, and `/api/v1/research/sessions` endpoints.
- **Phase 3 (MCP Integration & Security):** Official `mcp==2.3.0` `stdio` `FinarqMCPClient` & `finarq_mcp_server` (`MCPServer`), deny-by-default `SecureMCPGateway`, SSRF `validate_outbound_url`, read-only `SECEdgarConnector`, and `/api/v1/connectors` management endpoints.
- **Phase 4 (LLMOps & Evaluation):** `PromptRegistry` (with evaluation-before-activation & rollback), `ModelRegistry`, policy-driven `ModelRouter`, `UsageLedger`, `ExperimentTracker`, `evaluate_quality_gates`, `FeedbackStore`, and `/api/v1/llmops/*` endpoints.
- **Phase 5 (Release Consolidation):** 50-query retrieval corpus (`Recall@5: 1.0`, `MRR: 0.99`), live SEC-connected research E2E (`2.0220%` verified growth), Docker image builds, and release packaging (`v2.0.0-rc1`).
