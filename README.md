# FINARQ

**Verified Financial Intelligence**

A multimodal, agentic financial intelligence platform for evidence-grounded financial analysis, deterministic calculation, and auditable reasoning.

---

## Overview

Conventional document chatbots and basic RAG pipelines treat financial filings as flat text, often hallucinating figures, misreading accounting parentheses, or losing page-level provenance. **FINARQ** enforces a strict architectural rule:

> **The LLM is not the source of truth.**  
> Source documents are the sole ground truth. Numerical operations execute deterministically using `Decimal` arithmetic, every factual claim links to page- and region-level citations, and uncertain or missing operands are rejected rather than guessed.

---

## Application Screenshots (Obsidian UI)

### Overview — Dark Theme (Default)
![FINARQ Obsidian Overview Dark](docs/assets/screenshots/02-overview-dark-desktop.png)

### Overview — Light Theme
![FINARQ Obsidian Overview Light](docs/assets/screenshots/03-overview-light-desktop.png)

### Research Studio (Bounded Agentic Research)
![FINARQ Research Studio](docs/assets/screenshots/04-research-studio-desktop.png)

### MCP Connectors & Secure Gateway
![FINARQ MCP Connectors](docs/assets/screenshots/05-mcp-connectors-desktop.png)

### LLMOps & Governance
![FINARQ LLMOps](docs/assets/screenshots/06-llmops-desktop.png)

---

## Key Capabilities

- **Multimodal Financial Document Intelligence:** Native PDF parsing (`PyMuPDF`), real `Tesseract OCR`, layout-aware reading order, header/footer filtering, financial table normalization (`($42.75)` -> `-42.75`), chart/figure region extraction, and configurable `GeminiVisionProvider` analysis.
- **Hybrid & Adaptive Retrieval:** Okapi BM25 sparse retrieval + Qdrant dense vector search fused via Reciprocal Rank Fusion (RRF) and cross-encoder reranking, with modality-aware routing.
- **Bounded Agentic Research:** Financial query compilation, DAG-validated research plans, bounded `ResearchOrchestrator`, corrective RAG, and evidence sufficiency evaluation.
- **Deterministic Financial Reasoning:** `Decimal`-precision arithmetic engine with explicit uncertainty/missing-value guards and 8-stage post-generation answer validation.
- **Citation & Evidence Verification:** Page-, block-, and cell-level provenance tracking with visual bounding-box and region inspection.
- **Financial Truth Graph:** Structured fact graph with temporal consistency checks and cross-source conflict detection.
- **MCP & SEC EDGAR Integration:** Local stdio MCP server (`finarq-mcp-local`), `SecureMCPGateway` with SSRF/policy controls, and read-only SEC EDGAR CIK & filing discovery.
- **Evaluation & LLMOps:** Model registry & router, versioned prompt registry, tenant-scoped usage/cost ledger, quality regression gates, and analyst feedback store.
- **Multi-Tenant Security:** JWT authentication, Scrypt password hashing, 4-tier RBAC, and strict tenant isolation across PostgreSQL, Qdrant, and RustFS object storage.
- **Obsidian Frontend:** React 18 + TypeScript workspace with layered charcoal dark mode (`#101112`), light mode (`#F7F7F8`), `Inter` + `JetBrains Mono` (`tabular-nums`), and responsive desktop/tablet/mobile layouts.

---

## System Architecture

```mermaid
flowchart LR
  UI["React 18 + TypeScript<br/>(Obsidian UI)"] --> API["FastAPI Backend<br/>(Auth, RBAC, Tenant Isolation)"]
  API --> Ingest["Ingestion Pipeline<br/>(PyMuPDF, Tesseract OCR, Table & Chart Extraction)"]
  API --> Retrieval["Hybrid Retrieval<br/>(BM25 + Qdrant + RRF + Reranker)"]
  API --> Research["Agentic ResearchOrchestrator<br/>(Query Compiler, Corrective RAG, Truth Graph)"]
  API --> Reasoning["Deterministic Reasoning<br/>(Decimal Math + 8-Stage Validator)"]
  API --> MCP["Secure MCP Gateway<br/>(Local MCP Server & SEC EDGAR)"]
  API --> LLMOps["LLMOps & Evaluation<br/>(Model Router, Prompt Registry, Usage Ledger)"]

  Ingest --> PG[("PostgreSQL 16")]
  Ingest --> Qdrant[("Qdrant Vector DB")]
  Ingest --> RustFS[("RustFS S3 Storage")]
  API --> Redis[("Redis")]
  Research --> LLM["LLM / Vision Providers<br/>(Gemini / Mock)"]
```

---

## Technology Stack

- **Programming Languages:** Python 3.12, TypeScript 5.4, SQL
- **Frontend:** React 18, Vite 5, Tailwind CSS, Lucide Icons, Vitest, Playwright
- **Backend:** FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0 (async), Alembic
- **Artificial Intelligence:** Google Gemini Vision (`google-genai`), Tesseract OCR 5.x, PyMuPDF, Cross-Encoder Reranking, Model Context Protocol (`mcp`)
- **Retrieval & Embeddings:** Okapi BM25, Dense Embeddings, Qdrant, Reciprocal Rank Fusion
- **Databases & Storage:** PostgreSQL 16, Qdrant, Redis, RustFS (S3-compatible object storage via `aioboto3`)
- **Infrastructure:** Docker, Docker Compose, Nginx Alpine, Terraform (AWS IaC templates)
- **Testing & Quality:** Pytest, Vitest, Playwright, Ruff, MyPy
- **Security:** JWT (`PyJWT`), Scrypt, RBAC, SSRF & prompt-injection guards, `SecureMCPGateway`

---

## Evaluation Results

FINARQ V2 includes 435 evaluation cases and queries across 6 datasets/corpora:

| Benchmark / Corpus | Size | Mode / Scope | Recorded Result |
|---|---|---|---|
| Financial RAG Benchmark (`baseline_financial_rag_eval_v1.json`) | 25 cases | Deterministic fixture mode | Composite score: `0.9720` |
| Multimodal Evaluation (`financial_multimodal_eval_v1.json`) | 60 cases | Deterministic fixture mode | `55/55` non-ambiguous modality routing cases |
| Agentic Research Benchmark (`financial_agentic_eval_v1.json`) | 100 cases | Deterministic fixture mode | `100/100` valid plans, `100/100` budget-compliant, `10/10` abstentions |
| MCP Gateway & Policy Benchmark (`financial_mcp_eval_v1.json`) | 80 cases | Local gateway policy mode | Policy & SSRF enforcement verified |
| System Evaluation Dataset (`financial_system_eval_v1.json`) | 120 cases | Unified system evaluation | Integrated into evaluation runner |
| Retrieval Corpus | 50 queries | BM25 lexical corpus mode | Recall@1: `0.98`, Recall@5: `1.00`, Recall@10: `1.00`, MRR: `0.99`, p95: `~0.233ms` |

*Note: Composite score (`0.9720`) reflects deterministic fixture-mode evaluation rather than live-LLM production accuracy, and BM25 corpus metrics measure lexical retrieval rather than full live hybrid retrieval.*

---

## Testing & Reliability

- **Backend Functional Tests:** `396` tests (`pytest -q --ignore=tests/load/test_load_concurrency.py`)
- **Backend Performance Lane:** `1` dedicated isolated concurrency test (`tests/load/test_load_concurrency.py`, `p95 < 200ms`)
- **Frontend Unit & Component Tests:** `27` Vitest tests across `6` test files (`npm test -- --run`)
- **Browser E2E Tests:** `1` managed Playwright E2E suite (`frontend/e2e/finarq.spec.ts`) across desktop (`1440x900`), tablet (`768x1024`), and mobile (`390x844`) viewports
- **Combined Automated Inventory:** `425` tests

---

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.12+ (for local backend dev/tests)
- Node.js 20+ (for local frontend dev/tests)
- Optional: `GEMINI_API_KEY` for live Gemini Vision / LLM calls

### 1. Clone & Configure Environment
```bash
git clone https://github.com/techypraneet10/FINARQ.git
cd FINARQ
cp .env.example .env
```
Edit `.env` to set your local secrets (and optionally `GEMINI_API_KEY` if testing live Gemini Vision).

### 2. Start the Full Stack with Docker Compose
```bash
docker compose up -d --build
```
Docker Compose automatically runs:
- `postgres`, `qdrant`, `redis`, `rustfs`
- `migration` (Alembic database migrations)
- `rustfs-init-buckets` (idempotent S3 bucket initialization)
- `api`, `worker`, and `frontend`

### 3. Access the Application
- **Obsidian Frontend:** `http://localhost:5173`
- **FastAPI Backend:** `http://127.0.0.1:8000`
- **Swagger / OpenAPI Docs:** `http://127.0.0.1:8000/docs`
- **Health / Readiness:** `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/ready`

### 4. Run Tests Locally
```bash
# Backend functional tests + isolated performance lane
pytest -q --ignore=tests/load/test_load_concurrency.py
pytest tests/load/test_load_concurrency.py -q
ruff check src tests
mypy src

# Frontend tests, typecheck, build, and Playwright E2E
cd frontend
npm test -- --run
npx tsc --noEmit
npm run build
npx playwright test --reporter=list
```

### 5. Stop Services Safely
```bash
docker compose down
```
*(Preserves persistent PostgreSQL, Qdrant, Redis, and RustFS volumes.)*

---

## Project Structure

```text
FINARQ/
├── .github/                  # CI workflows and release gates
├── artifacts/                # Verification outputs and E2E screenshots
├── docker/                   # Backend Dockerfile
├── docs/
│   ├── assets/screenshots/   # Sanitized Obsidian UI screenshots
│   ├── decisions/            # Architecture Decision Records (ADRs)
│   └── v2/                   # Phase 0-5, Frontend, DR, and Release reports
├── frontend/
│   ├── e2e/                  # Playwright managed browser tests
│   └── src/                  # React 18 + TypeScript Obsidian workspace
├── migrations/               # Alembic PostgreSQL migrations
├── scripts/                  # Backup, restore, and E2E smoke scripts
├── src/financial_rag/        # Domain, Application, Infrastructure, API, Worker
├── terraform/                # AWS ECS/RDS/S3/Qdrant IaC definitions
├── tests/                    # Unit, integration, security, and load tests
├── docker-compose.yml        # Full local stack orchestration
└── pyproject.toml            # Python package and tooling configuration
```

---

## Security & Privacy

- Tenant isolation is enforced on document storage, PostgreSQL queries, Qdrant payload filters, research sessions, and MCP connector audits.
- External data transfer to Gemini Vision / external models is gated by tenant configuration.
- Runtime tenant storage (`data/storage/tenants/`), `.env`, keys, and database files are excluded via `.gitignore` and stripped from published history.

---

## Known Limitations

- **AWS Staging Deployment:** Terraform templates are included, but live AWS deployment has not been independently verified due to unavailable cloud IAM credentials.
- **Evaluation Modes:** Multi-case benchmarks run primarily in deterministic fixture or local policy modes; live-provider accuracy varies with external model behavior.
- **Frontend Dev Dependencies:** Production npm dependencies have 0 critical/high advisories; remaining `npm audit` findings are confined to development-only build/test tooling.
- **Disaster Recovery Scope:** Backup and restore procedures were verified in an isolated local Docker recovery environment using synthetic data.
- **Browser Coverage:** Playwright E2E verifies core Obsidian workflows and responsive viewports on Chromium; exhaustive cross-browser matrix testing is not included.

---

## Author

**P. Praneet Naidu**  
- GitHub: [https://github.com/techypraneet10](https://github.com/techypraneet10)  
- LinkedIn: [https://www.linkedin.com/in/praneetnaidupyla/](https://www.linkedin.com/in/praneetnaidupyla/)
