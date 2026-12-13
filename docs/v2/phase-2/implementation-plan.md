# FINARQ V2 — Phase 2: Agentic Financial Research & Advanced RAG Implementation Plan

## 1. Architecture & Dependency Decisions
- **Orchestration Engine:** Lightweight typed Python state-machine (`ResearchOrchestrator` in `src/financial_rag/application/research/orchestrator.py`) instead of introducing LangGraph, avoiding competing frameworks and keeping execution deterministic, inspectable, and Windows-friendly.
- **Financial Truth Graph:** In-memory/SQL-compatible adjacency model (`src/financial_rag/domain/entities/truth_graph.py`) with tenant-scoped traversal (`CONTAINS`, `EXTRACTED_FROM`, `VALID_FOR_PERIOD`, `SUPPORTS`, `CONTRADICTS`, `CALCULATED_USING`, `CITES`) instead of Neo4j.
- **No Phase 3 MCP:** Tool registry (`src/financial_rag/application/research/tool_registry.py`) is strictly internal with server-side tenant injection and clean interfaces for future Phase 3 MCP exposure.

## 2. Core Modules
1. **2.1 Financial Query Compiler (`application/research/query_compiler.py`)**
2. **2.2 Research Planning Engine (`application/research/planner.py`)**
3. **2.3–2.6 Agentic Orchestrator, Adaptive/Multi-hop & Corrective RAG (`application/research/orchestrator.py`, `sufficiency.py`)**
4. **2.7–2.8 Financial Tool Registry & Verified Calculations (`application/research/tool_registry.py`, `calculator.py`)**
5. **2.9–2.11 Financial Truth Graph, Temporal Consistency & Conflict Detection (`domain/entities/truth_graph.py`, `application/research/temporal.py`, `conflict_detector.py`)**
6. **2.12–2.15 Durable Research Sessions, Budgets, Audit Trail & Report Generation (`application/research/session_store.py`)**
7. **2.16–2.17 FastAPI `/api/v1/research` Endpoints & React Research Mode (`api/v1/endpoints/research.py`, `frontend/src/components/research/`)**
8. **2.20–2.21 100-Case Agentic Benchmark (`financial_agentic_eval_v1.json`) & Unit/Integration/Security/E2E Tests**
