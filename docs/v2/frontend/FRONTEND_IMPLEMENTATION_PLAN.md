# FINARQ V2 — Obsidian Frontend Implementation Plan

## 1. Current Frontend Inventory
- **Stack:** React 18 (`^18.3.1`), TypeScript (`^5.4.5`), Vite (`^5.2.11`), Tailwind CSS (`^3.4.4`), Lucide Icons (`^1.16.0`), Vitest (`^1.6.0`), Playwright (`@playwright/test`).
- **Existing Styling Issues:**
  - `frontend/index.html` uses purple favicon stroke (`#8b5cf6`) and `selection:bg-purple-600`.
  - `frontend/tailwind.config.js` and `frontend/src/styles/index.css` use `carbon` (`#08090a`) and `lime` (`#d2f800`) + `purple` accents instead of the **Obsidian** monochromatic dark charcoal palette (`#101112`, `#151618`, `#18191B`, `#1C1D1F`, `#242527`, `#2B2D30`, `#303236`, `#353638`, `#292B2E`, `#F5F5F5`, `#B5B7BA`, `#85888D`, `#E8E8E8`, `#111111`).
  - `Header.tsx` currently lacks a visible theme toggle button (even though `ThemeContext.tsx` exists) and has hardcoded notification samples.
  - Several V2 backend endpoints (`research`, `connectors`, `llmops`, multimodal `regions` and `pages/{p}/image`) are added to `frontend/src/api/client.ts`, but have no dedicated Obsidian UI screens or are not wired into existing views.

## 2. Target Obsidian Architecture
### Stage 1: Obsidian Design System & Theme Infrastructure
- Update `frontend/index.html`, `frontend/tailwind.config.js`, and `frontend/src/styles/index.css` with exact Obsidian dark and light CSS custom properties (`--bg-main`, `--bg-sidebar`, `--bg-header`, `--surface-primary`, `--surface-secondary`, `--surface-elevated`, `--surface-hover`, `--border-primary`, `--border-subtle`, `--text-primary`, `--text-secondary`, `--text-muted`, `--action-primary`, `--action-primary-text`, `--status-success`, `--status-warning`, `--status-error`, `--status-info`).
- Map Tailwind `obsidian` semantic color utilities to CSS variables so both dark (default) and light (`#F7F7F8`) modes switch instantaneously via `ThemeContext`.
- Remove all purple/lime primary accents from `index.html`, `Logo.tsx`, `App.tsx`, `Sidebar.tsx`, `Header.tsx`, `AppLayout.tsx`, and core `design-system/*` primitives (`Button`, `Card`, `Badge`, `StatusBadge`, `Input`, `Modal`, `Drawer`, `Tabs`, `Table`, `Alert`).
- Enforce `Inter` for UI/prose and `JetBrains Mono` with `tabular-nums` for all financial figures, metrics, IDs, and code.

### Stage 2: Obsidian AppShell & Grouped Navigation
- Update `Sidebar.tsx` with collapsible desktop behavior (`240px` expanded / `64px` collapsed) and mobile slide-over drawer.
- Group navigation into the Obsidian structure while preserving deep-link compatibility for existing views:
  - **WORKSPACE**: Overview (`dashboard`), Ask FINARQ (`ask`), Documents (`documents`), Research Studio (`research_studio`), Financial Analytics (`analysis`)
  - **INTELLIGENCE**: Financial Truth Graph (`truth_graph`), MCP Connectors (`datasources`), SEC EDGAR (`edgar`)
  - **OPERATIONS**: Evaluation Lab (`evaluation`), LLMOps (`llmops`), Activity & Audit (`admin` / `jobs`)
  - **SYSTEM**: Settings (`settings`)
- Upgrade `Header.tsx` (`56px` height) with active breadcrumb, `Ctrl+K` Command Palette trigger, live backend readiness indicator (`/ready`), persistent Dark/Light theme toggle, Upload Document CTA, and User/Tenant profile menu.

### Stage 3–5: Functional V1 + V2 Screen Integration
- **Overview (`DashboardView.tsx`)**: Real counts from `api.listDocuments()`, `api.listJobs()`, `api.listConnectors()`, and `api.getUsageSummary()` — zero fabricated KPI numbers.
- **Ask FINARQ (`AskView.tsx`)**: Conversational verified Q&A with Adaptive/Standard mode selector, citation badges, Evidence Drawer linkage, deterministic calculation breakdown, and confidence/uncertainty indicators.
- **Multimodal Document Inspector (`DocumentViewer.tsx`)**: Add **Regions** tab (`api.getDocumentRegions()`) and **Page Image** tab (`api.getDocumentPageImageUrl()`) alongside Text, Tables, and PDF views, with modality filtering (`TEXT`, `TABLE`, `CHART`, `FIGURE`, `HEADER`, `FOOTER`).
- **Research Studio (`ResearchStudioView.tsx`)**: Full V2 agentic research workflow (`POST /api/v1/research/sessions`, polling/inspecting `GET /api/v1/research/sessions/{id}`, `POST .../cancel`, `GET .../graph`) showing query compilation, plan steps, tool calls, conflicts, and final verified synthesis.
- **Financial Truth Graph (`TruthGraphView.tsx`)**: Visualizes facts, entities, periods, and conflicts from active research sessions (`GET /api/v1/research/sessions/{id}/graph`).
- **MCP Connectors (`DataSourcesView.tsx`)**: Wired to `GET /api/v1/connectors`, `POST /api/v1/connectors/{id}/enable`, `POST /api/v1/connectors/{id}/disable`, and `GET /api/v1/connectors/audit`.
- **SEC EDGAR (`EdgarWorkspaceView.tsx`)**: Displays real SEC EDGAR connector status from `/api/v1/connectors` and lets users launch EDGAR-backed research queries directly into Research Studio without fabricating filing data.
- **LLMOps (`LlmopsView.tsx`) & Evaluation Lab (`EvaluationView.tsx`)**: Wired to `GET /api/v1/llmops/models`, `GET /api/v1/llmops/prompts`, `POST /api/v1/llmops/prompts/{id}/activate/{version}`, `GET /api/v1/llmops/usage`, and `POST /api/v1/llmops/feedback`.

### Stage 6–7: Verification, Docker Rebuild, Playwright & Documentation
- Add Vitest unit/component tests for Obsidian theme toggle, grouped navigation, Research Studio, Connectors, LLMOps, and Document Multimodal Regions.
- Run `npm test -- --run`, `npx tsc --noEmit`, and `npm run build`.
- Rebuild and restart Docker `frontend` container (`docker compose up -d --build frontend`).
- Execute Playwright E2E across Desktop (`1440x900`), Tablet (`768x1024`), and Mobile (`390x844`) viewports, capturing screenshots in `artifacts/v2/frontend/screenshots/`.
- Write `docs/v2/frontend/DESIGN_SYSTEM.md`, `docs/v2/frontend/FRONTEND_TEST_REPORT.md`, and `docs/v2/frontend/FRONTEND_COMPLETION_REPORT.md`.
