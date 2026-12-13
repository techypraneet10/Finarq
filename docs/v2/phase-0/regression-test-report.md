# FINARQ V2 — Phase 0: Regression Test Report

## Summary
All existing backend, frontend, static analysis, and build checks passed on the unmodified baseline.

| Suite / Check | Command | Exit Code | Duration | Result | Artifact |
|---|---|---|---|---|---|
| Backend Pytest | `.venv\Scripts\python.exe -m pytest --tb=short -q` | `0` | `83s` (`1m23s`) | **353 passed**, 0 failed, 0 skipped | `artifacts/v2/phase-0/test-results/pytest-initial.txt` |
| Frontend Vitest | `cd frontend; npm test -- --run` | `0` | `21.78s` | **21 passed** (4 files), 0 failed | `artifacts/v2/phase-0/test-results/vitest-initial.txt` |
| Ruff Lint | `.venv\Scripts\python.exe -m ruff check src tests` | `0` | `<5s` | **All checks passed** | `artifacts/v2/phase-0/test-results/ruff-initial.txt` |
| MyPy Type Check | `.venv\Scripts\python.exe -m mypy src` | `0` | `21s` | **Success: no issues found in 178 source files** | `artifacts/v2/phase-0/test-results/mypy-initial.txt` |
| TypeScript Check | `cd frontend; npx tsc --noEmit` | `0` | `17s` | **0 errors** | `artifacts/v2/phase-0/test-results/tsc-initial.txt` |
| Frontend Prod Build | `cd frontend; npm run build` | `0` | `13s` (Vite `5.65s`) | **Built** (`dist/index.html`, CSS `49.85 kB`, JS `434.25 kB`) | `artifacts/v2/phase-0/test-results/frontend-build-initial.txt` |

## Total Automated Tests
- **374 passed** (353 backend + 21 frontend), matching the historical claim of 374 passing tests.
