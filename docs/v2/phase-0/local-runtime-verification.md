# FINARQ V2 — Phase 0: Local Runtime Verification

## Startup Commands & Service Status
| Service | Startup Command | URL / Port | Health Status | Verification Evidence |
|---|---|---|---|---|
| FastAPI Backend | `.venv\Scripts\python.exe scripts\run_dev.py` | `http://127.0.0.1:8000` | Healthy (`200 OK`) | `/health` returned `{"status":"healthy","app_name":"FINARQ","version":"0.1.0","environment":"development"}` |
| Readiness Probe | — | `http://127.0.0.1:8000/ready` | Ready (`200 OK`) | `database`: healthy, `object_storage`: healthy (`filesystem`), `vector_store`: healthy (`Qdrant collection: financial_chunks`), `embedding_provider`: healthy (`mock`, Dim: 1536), `llm_provider`: configured (`mock`, `mock-financial-llm`) |
| OpenAPI Docs | — | `http://127.0.0.1:8000/docs` | `200 OK` | HTTP GET returned status `200` |
| React Frontend (Vite) | `cd frontend; npm run dev` | `http://localhost:5173/` | `200 OK` | HTTP GET returned status `200` |
| Docker Compose Stack | `docker compose up --build` | N/A | **NOT EXECUTED** | Docker Desktop daemon not running (`open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`) |

## Browser Verification
- **Status:** `NOT EXECUTED` (Chrome DevTools remote debugging not enabled: `Could not find DevToolsActivePort`).
- **Manual Verification Steps:**
  1. Open `http://localhost:5173/` in a browser.
  2. Sign in with a local dev account.
  3. Upload a sample PDF in Document Repository, wait for `completed` status, and submit a question in Ask FINARQ.
