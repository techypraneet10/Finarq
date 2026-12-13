# FINARQ V2 — Phase 0: V2 Compatibility & Migration Readiness Matrix

| V2 Capability | Reusable V1 Components | Missing Capabilities | Migration Risk | Readiness |
|---|---|---|---|---|
| Multimodal AI | Ingestion pipeline, PDF/OCR adapters, page/chunk models | Bounding-box/source-crop storage, multimodal LLM adapter | Medium | Ready for Phase 1 |
| Agentic Research | Query analysis, retrieval, reasoning, validation, SSE streaming | Persistent multi-step agent run state, LangGraph orchestration | Medium | Ready for Phase 2 |
| Advanced RAG | Dense + BM25 + RRF + cross-encoder reranking | Hybrid metadata/graph expansion | Low | Ready |
| MCP | Provider/tool abstractions, HTTP clients | MCP server/client protocol, tool authorization | Medium | Ready |
| Financial Fact Modeling | Deterministic financial calculator, operand validation | Normalized cross-document fact store | Low | Ready |
| Evaluation | 25-case dataset, CLI (`run`, `compare`, `ablation`, `check-gates`) | Live-LLM / Ragas / DeepEval integration | Low | Ready |
| LLMOps | Provider-agnostic LLM/embedding adapters, circuit breakers | Token/cost telemetry persistence, model routing | Low | Ready |
| Observability | Structured logging, `/health`, `/ready` | Langfuse / OpenTelemetry tracing | Low | Ready |
| Security | JWT auth, RBAC, tenant-scoped DB/Qdrant/storage | Untracking `data/storage/tenants/` from Git | Low | Ready |
| Deployment | `Dockerfile`, `docker-compose.yml`, Terraform, GitHub Actions | Live AWS staging IAM verification | Medium | Blocked on AWS IAM |
