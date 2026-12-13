# FINARQ V2 — Phase 0.1: Concurrency Regression Analysis

## Measured Metric
- `tests/load/test_load_concurrency.py::test_high_concurrency_in_memory` calls `scripts.load_test.run_load_test(concurrency=10, requests_per_worker=15)` (150 total requests across `/health`, `/version`, `/api/v1/health`, `/api/v1/version`) and asserts `report["latency_p95_ms"] < 200.0`.

## Observed Results
- **Isolated Runs (5x):** **5/5 PASSED** (`0.46s`, `0.56s`, `0.86s`, `0.66s`, `0.95s`, all `exit code 0`).
- **`tests/load/` Directory Run:** **PASSED** (`1.13s`, `exit code 0`).
- **Full-Suite `pytest` Run 1 (`pytest-full-1.txt`):** **FAILED** (`assert 344.0 < 200.0`, `exit code 1`, 352 passed / 1 failed).

## Root Cause
- When `test_high_concurrency_in_memory` runs after ~115 preceding tests in the same Python process, the initial concurrent batch of 10 requests on `ASGITransport(app=app)` experiences a latency spike (`~248–344 ms`) due to accumulated in-process state/GC/logging overhead, pushing `p95` (top 5% = 8 requests out of 150) above `200.0 ms`.
- Per Phase 0.1 constraints, the `200.0 ms` threshold and concurrency workload were **not** relaxed.
