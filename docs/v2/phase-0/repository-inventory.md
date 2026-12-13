# FINARQ V2 — Phase 0: Repository Inventory

- **Repository Root:** `c:\Users\Praneet\OneDrive\Desktop\Finarq`
- **Active Branch:** `main`
- **Initial Commit SHA:** `5189c407e6be849ac9d3ff0fbe1476b210cc0bbb`
- **Remote (`origin`):** `https://github.com/techypraneet10/finarq-financial-rag-platform.git`
- **Release Tags:** None found (`git tag -l` returned empty)

## Pre-existing Working Tree Modifications (Preserved)
- **Staged:**
  - `frontend/node_modules/.vite/vitest/results.json`
- **Unstaged:**
  - `frontend/node_modules/.vite/deps/_metadata.json`
  - `src/financial_rag/application/evaluation/baselines/baseline_financial_rag_eval_v1.json`
  - `src/financial_rag/infrastructure/vector_store/__init__.py`
  - `src/financial_rag/infrastructure/vector_store/qdrant.py`
- **Untracked:**
  - `data/qdrant/`
  - `data/storage/tenants/` (additional tenant directories)
  - `run_backend.bat`, `run_finarq.bat`, `run_frontend.bat`
  - `scripts/test_e2e_flow.py`

## Directory Structure & Component Responsibilities
- `src/financial_rag/`: Core Python backend (`financial-rag` v0.1.0, `src`-layout)
  - `api/`: FastAPI app, routers (`auth`, `documents`, `ingestion`, `retrieval`, `answers`, `reasoning`, `evaluation`, `governance`, `health`), middleware, schemas.
  - `application/`: Use-case services (`ingestion`, `retrieval`, `reasoning`, `answers`, `evaluation`, `auth`).
  - `domain/`: Domain entities, value objects, financial reasoning models, validation models.
  - `infrastructure/`: Adapters for PostgreSQL/SQLite (`sqlalchemy`), Qdrant (`qdrant_client`), filesystem/S3 storage, LLM/embedding providers, OCR, Redis/in-memory cache, observability.
  - `config/`: Pydantic-settings configuration (`settings.py`).
  - `common/`: Shared logging, errors, utilities.
  - `evaluation/`: Evaluation CLI (`cli.py`).
- `frontend/`: React 18 + TypeScript + Vite + TailwindCSS SPA (`financial-rag-frontend` v1.0.0)
  - `src/api/`: Typed API clients.
  - `src/components/`: UI views (Dashboard, Ask FINARQ, Document Repository, Document Viewer, Citation Viewer, Company Intelligence, Financial Analysis, Company Comparison, Research Library, Collections, Ingestion Pipeline, Evaluation, Audit & Governance).
  - `src/__tests__/`: Vitest unit/component tests (4 files, 21 tests).
- `tests/`: Pytest suite (353 tests across `unit/`, `integration/`, `evaluation/`, `regression/`, `deployment/`, `load/`, `fixtures/`).
- `docker/`: `Dockerfile` and container entrypoints.
- `infra/`: Terraform modules (`modules/`) and environment configs (`environments/`).
- `.github/workflows/`: CI/CD GitHub Actions workflows.
- `scripts/`: Operational scripts (`run_dev.py`, `run_worker.py`, `migrate.py`, `lint.py`, `test.py`, `test_e2e_flow.py`, etc.).
- `docs/`: Architecture, API, decisions, disaster-recovery, operations, security, and `docs/v2/phase-0/`.

## Entry Points
- **Backend API:** `python scripts/run_dev.py` or `financial-rag` (`financial_rag.main:main`)
- **Background Worker:** `python scripts/run_worker.py` or `financial-rag-worker` (`financial_rag.worker:main`)
- **Frontend UI:** `cd frontend && npm run dev` (Vite dev server on `http://localhost:5173`)
- **Evaluation CLI:** `python -m financial_rag.evaluation.cli {run|compare|ablation|check-gates}`
- **Full-stack Windows Launcher:** `run_finarq.bat` (`run_backend.bat` + `run_frontend.bat`)
