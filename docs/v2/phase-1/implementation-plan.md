# FINARQ V2 — Phase 1: Multimodal Financial Document Intelligence Implementation Plan

## 1. Entry Gate & Baseline
- **Branch:** `main` | **Base Commit:** `5189c407e6be849ac9d3ff0fbe1476b210cc0bbb`
- **Verified Baseline:** 357 functional backend tests + 1 dedicated performance test (`< 200 ms` p95), 21 frontend tests, Ruff/MyPy/TypeScript/Vite passing, 25-case V1 benchmark (`0.9720`, 0 regressions), real Tesseract OCR (`v5.4.0.20240606`) integrated.

## 2. Phase 1 Architecture & Stages
1. **1.1 Unified Multimodal Document Model:** Extend `BlockType` (`TABLE_CELL`, `CHART`, `FIGURE`, `IMAGE`, `CAPTION`, `FOOTNOTE`, `HEADER`, `FOOTER`, `UNKNOWN`) and `ModalityType` (`TEXT`, `TABLE`, `CHART`, `FIGURE`, `IMAGE`) in `src/financial_rag/common/types.py` and `domain/entities/models.py` with backward-compatible defaults (`schema_version="2.0"`).
2. **1.2 Layout-Aware Document Understanding:** Provider-agnostic `LayoutAnalyzerProtocol` + `PyMuPDFLayoutAnalyzer` (multi-column reading order, header/footer filtering, figure/table/caption detection).
3. **1.3–1.4 Financial Table & Chart Intelligence:** Structured `TableCell` / `ChartRegion` models distinguishing `exact`, `estimated`, `missing`, `not_applicable`, and `uncertain` values; chart crop & metadata extraction.
4. **1.5 Vision Language Model (VLM) Integration:** Provider-agnostic `VisionProviderProtocol` + `FakeVisionProvider` for deterministic tests + `GeminiVisionProvider` / `OpenAIVisionProvider` when credentials are configured (external VLM outputs treated as untrusted candidate evidence).
5. **1.6–1.10 Multimodal Evidence, Indexing, Retrieval, Reasoning & Citation:** Modality-aware query routing, rank fusion, table-cell & chart-region citations, deterministic calculation over verified operands only.
6. **1.11–1.14 API, Frontend, Security & Observability:** Tenant-scoped region/table/chart/image endpoints, React multimodal inspector & Ask FINARQ modality badges, decompression-bomb/image-dimension limits, and multimodal telemetry.
7. **1.15–1.17 Evaluation, Testing & Documentation:** `financial_multimodal_eval_v1` (60+ cases), unit/integration/security/frontend tests, and Phase 1 completion report.
