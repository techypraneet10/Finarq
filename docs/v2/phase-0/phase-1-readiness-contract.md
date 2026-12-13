# FINARQ V2 — Phase 1 Readiness Contract

## Existing Contracts & Extension Points for Multimodal Document Intelligence
1. **Document Ingestion & Storage (`src/financial_rag/infrastructure/storage/`, `src/financial_rag/application/ingestion/`):**
   - Tenant-scoped filesystem/S3 storage (`data/storage/tenants/{tenant_id}/documents/{doc_id}/versions/{version_id}/`).
   - **Phase 1 Extension:** Additative support for page-image artifacts (`pages/page_{n}.png`) and source-crop artifacts without breaking existing PDF/metadata paths.
2. **OCR & Layout (`PARSER_OCR_PROVIDER`):**
   - Currently `mock` in local dev (Tesseract not in `PATH`).
   - **Phase 1 Extension:** Preserve `mock` for deterministic tests; add multimodal/VLM page-extraction adapter alongside existing OCR/PyMuPDF extractors.
3. **Vector Store & Retrieval (`src/financial_rag/infrastructure/vector_store/qdrant.py`):**
   - Qdrant collection `financial_chunks` (1536-dim, tenant-filtered).
   - **Phase 1 Extension:** Additative payload fields for `page_number`, `bbox`, `modality` (`text | table | chart | image`), and `image_ref`.
4. **Security & Tenant Isolation:**
   - JWT auth + RBAC + tenant-scoped DB/Qdrant/storage queries verified by `test_phase10_security_and_idor.py` and `scripts/test_e2e_flow.py`.
   - **Constraint:** All Phase 1 multimodal artifacts and crops must enforce the same tenant-id path and API authorization checks.

## Prerequisites & Known Risks
- **Prerequisite:** Install Tesseract OCR if real Tesseract verification is required before Phase 1.
- **Risk:** Live external LLM/VLM providers are not yet exercised in local dev (`LLM_PROVIDER=mock`).
