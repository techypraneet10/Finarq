# ADR-001: Dedicated Fresh-Process Performance Test Lane

## Status
Accepted

## Context
`tests/load/test_load_concurrency.py::test_high_concurrency_in_memory` enforces `latency_p95_ms < 200.0` across 150 concurrent in-memory ASGI requests (`concurrency=10, requests_per_worker=15`). When executed inside the 350+ test functional `pytest` process, accumulated in-process state/GC/logging overhead from ~115 preceding tests causes the initial 10-request batch to spike to `313–344 ms`, failing `p95 < 200.0 ms`, whereas 5/5 isolated runs and `pytest tests/load/` pass (`0.46s–1.13s`).

## Decision
Separate performance validation into a dedicated fresh-process lane using `@pytest.mark.performance`:
- **Functional lane:** `pytest -m "not performance"`
- **Performance lane (mandatory, release-blocking):** `pytest -m performance` in a fresh Python process.
- The `200.0 ms` p95 threshold and `10 x 15 = 150` workload remain unchanged.
