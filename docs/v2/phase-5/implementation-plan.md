# FINARQ V2 — Phase 5: Production Hardening, Deployment & Final Release Gate Plan

## 1. Consolidated Cross-Phase Traceability Summary
- **Phase 0 / 0.1:** Baseline verified, `data/storage/tenants/` untracked from Git, `TesseractOCRAdapter` (`v5.4.0.20240606`) integrated, `@pytest.mark.performance` lane established (`ADR-001`, `< 200 ms` p95).
- **Phase 1:** Unified `MultimodalRegion` / `ChartRegion`, `PyMuPDFLayoutAnalyzer`, `ChartExtractor`, `GeminiVisionProvider` (`gemini-3.5-flash-lite` verified live across 5 synthetic fixtures), `classify_query_modality()` in `RetrievalService`, `/documents/{id}/regions` & `/pages/{p}/image`.
- **Phase 2:** `compile_research_query`, `build_research_plan` (DAG validation), `ResearchOrchestrator`, `FinancialToolRegistry`, `Decimal` calculator (`growth_rate`, `margin`, `cagr`), `FinancialTruthGraph`, `detect_evidence_conflicts`, `/api/v1/research/sessions`.
- **Phase 3:** Official `mcp==2.3.0` (`MCPServer` & `FinarqMCPClient` over `stdio`), `SecureMCPGateway`, `validate_outbound_url` SSRF guard, `SECEdgarConnector` (verified live on `AAPL`), `/api/v1/connectors`.
- **Phase 4:** `PromptRegistry`, `ModelRouter` & `UsageLedger`, `ExperimentTracker`, `evaluate_quality_gates`, `FeedbackStore`, `/api/v1/llmops/*`, 120-case `financial_system_eval_v1.json`.

## 2. Phase 5 Release Gate Objectives
1. Expand retrieval evaluation to a **50-query independently labeled financial corpus** (`Recall@1`, `Recall@5`, `Recall@10`, `MRR`, latency).
2. Execute a live **SEC-connected agentic research workflow** end-to-end.
3. Add frontend release tests and verify Vitest, `tsc`, and `vite build`.
4. Verify Ruff, MyPy, 25-case V1 benchmark (`0.9720`), and **two consecutive complete backend validation runs**.
5. Document Docker Desktop, browser automation, and AWS staging status honestly in `PHASE_5_COMPLETION_REPORT.md`.
