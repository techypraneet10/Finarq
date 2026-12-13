# FINARQ V2 — Phase 3: MCP Integration & Security Implementation Plan

## 1. Architecture & Protocol Decisions
- **Protocol & SDK:** Official `mcp` Python SDK (`stdio` transport for independent client-server process communication + standards-compliant JSON-RPC 2.0 `initialize`, `tools/list`, `tools/call`).
- **Secure MCP Gateway (`application/mcp/gateway.py`):** Deny-by-default 14-point policy enforcement layer between `ResearchOrchestrator` and MCP tools (server identity, allowlist, schema validation, tenant/user RBAC, data classification, external data-transfer policy, execution budget, SSRF/host allowlist, response validation, audit trail).
- **Read-Only Financial Connectors:**
  - **SEC EDGAR Connector (`infrastructure/mcp/sec_edgar.py`):** Official `data.sec.gov` / `www.sec.gov` REST API with mandatory `User-Agent` identification, rate limiting, response size bounds, and XBRL metadata preservation.
  - **External Evidence & Truth Graph (`domain/entities/truth_graph.py`, `application/mcp/evidence_normalizer.py`):** Cross-source verification between uploaded documents and external filings.
- **Connector Management API & Frontend (`api/v1/endpoints/connectors.py`, `frontend/src/api/client.ts`):** Tenant-scoped connector catalog, enable/disable, tool discovery, and audit history with zero plaintext credential exposure.
