# FINARQ V2 — Frontend API & UI Integration Matrix

| Feature | Existing Backend API | Existing Frontend Client | Target UI Component | Integration Status |
|---|---|---|---|---|
| Authentication & Session | `POST /api/v1/auth/login`, `/register`, `GET /api/v1/auth/me` | `api.login`, `api.register`, `api.getMe` | `LoginForm.tsx`, `RegisterForm.tsx`, `AuthContext.tsx` | Integrated (upgrade to Obsidian) |
| Health & Readiness | `GET /health`, `GET /ready` | `api.getHealth`, `api.getReadiness` | `Header.tsx`, `SystemMetricsView.tsx` | Integrated (upgrade to Obsidian) |
| Document List & Upload | `GET /api/v1/documents`, `POST /api/v1/documents/upload` | `api.listDocuments`, `api.uploadDocument` | `DocumentListView.tsx`, `DocumentUploadModal.tsx` | Integrated (upgrade to Obsidian) |
| Document Pages & Tables | `GET /api/v1/documents/{id}/pages`, `/tables` | `api.getDocumentPages`, `api.getDocumentTables` | `DocumentViewer.tsx`, `FinancialTableViewer.tsx` | Integrated (upgrade to Obsidian) |
| Multimodal Document Regions | `GET /api/v1/documents/{id}/regions` | `api.getDocumentRegions` | `DocumentViewer.tsx` (Regions tab) | Client Ready -> Wire UI |
| Document Page Raster Image | `GET /api/v1/documents/{id}/pages/{page}/image` | `api.getDocumentPageImageUrl` | `DocumentViewer.tsx` (Page Image tab) | Client Ready -> Wire UI |
| Financial QA & Calculations | `POST /api/v1/answers/generate` | `api.generateAnswer` | `AskView.tsx`, `AnswerPackageView.tsx`, `CalculationBlock.tsx` | Integrated (upgrade to Obsidian) |
| Hybrid Retrieval Search | `POST /api/v1/retrieval/search` | `api.search` | `SearchView.tsx` | Integrated (upgrade to Obsidian) |
| Agentic Research Sessions | `POST /api/v1/research/sessions`, `GET /api/v1/research/sessions/{id}`, `POST .../cancel` | `api.createResearchSession`, `api.getResearchSession`, `api.cancelResearchSession` | `ResearchStudioView.tsx` | Client Ready -> Build & Wire UI |
| Financial Truth Graph | `GET /api/v1/research/sessions/{id}/graph` | Add `api.getResearchGraph` | `TruthGraphView.tsx` | Backend Ready -> Wire Client & UI |
| MCP Connectors & Audit | `GET /api/v1/connectors`, `POST .../{id}/enable`, `disable`, `GET .../audit` | `api.listConnectors`, `enableConnector`, `disableConnector` (+ add `getConnectorAudit`) | `DataSourcesView.tsx` | Client Ready -> Wire UI |
| LLMOps Models, Prompts, Usage | `GET /api/v1/llmops/models`, `/prompts`, `POST .../activate/{v}`, `GET /usage`, `POST /feedback` | `api.listLlmopsModels`, `listPrompts`, `getUsageSummary` (+ add `activatePrompt`, `submitFeedback`) | `LlmopsView.tsx` | Client Ready -> Build & Wire UI |
| Evaluation & Quality Gates | `GET /api/v1/evaluation/*`, `POST /api/v1/llmops/quality-gates` | `api.getEvaluationMetrics` (+ add `runQualityGates`) | `EvaluationView.tsx` | Partially Integrated -> Upgrade |
| Ingestion Jobs & Audit | `GET /api/v1/jobs`, `GET /api/v1/audit` | `api.listJobs`, `api.listAuditLogs` | `IngestionJobsView.tsx`, `AdminView.tsx` | Integrated (upgrade to Obsidian) |
