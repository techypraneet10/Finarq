# FINARQ V2 — Phase 0: Environment Setup & Reproducibility

## Verified Runtime Versions
| Tool | Observed Version | Status |
|---|---|---|
| Python (`.venv`) | `3.12.4` | Verified (`requires-python >= 3.11`) |
| Node.js | `v24.11.0` | Verified |
| npm | `11.6.1` | Verified |
| Docker | `29.8.1` | Installed; **Docker Desktop daemon not running** |
| Tesseract OCR | Not found in `PATH` | Missing system executable (`PARSER_OCR_PROVIDER=mock` in dev) |

## Python Packaging & `financial_rag` Import Resolution
- `pyproject.toml` uses `hatchling` with `packages = ["src/financial_rag"]`.
- `.venv` has `financial-rag==0.1.0` installed in **editable mode** (`Editable project location: C:\Users\Praneet\OneDrive\Desktop\FINARQ`).
- `pytest` also configures `pythonpath = ["src"]` in `pyproject.toml`.
- No `ModuleNotFoundError: No module named 'financial_rag'` occurs when using `.venv\Scripts\python.exe`.

## Local Execution Path (Verified)
Because Docker Desktop is not running, the verified local execution path is native:
1. **Backend:** `.venv\Scripts\python.exe scripts\run_dev.py` (port `8000`, uses SQLite/aiosqlite + local filesystem storage + local/in-memory Qdrant + `mock` LLM/embedding providers as configured in `.env`).
2. **Frontend:** `cd frontend && npm run dev` (port `5173`).

## Missing / Optional System Dependencies
- **Tesseract:** Not installed in `PATH`. Real OCR on scanned PDFs requires installing Tesseract or configuring a non-mock OCR provider.
- **Docker Desktop:** Daemon not started; `docker compose up` cannot be executed until Docker Desktop is running.
