"""FastAPI Connector Management endpoints for Phase 3 MCP Integrations."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from financial_rag.api.dependencies import require_permission
from financial_rag.application.mcp.gateway import MCPConnectorConfig, SecureMCPGateway
from financial_rag.domain.entities.security import Permission, PrincipalContext

router = APIRouter(prefix="/connectors", tags=["MCP Connectors & Integrations"])

_gateway = SecureMCPGateway()
_gateway.register_connector(
    MCPConnectorConfig(
        connector_id="sec-edgar",
        name="SEC EDGAR Official API",
        description="Read-only company CIK lookup, 10-K/10-Q/8-K filing discovery, and XBRL metadata.",
        enabled=True,
        read_only=True,
        allow_external_transfer=False,
        allowed_tools={"sec_lookup_cik", "sec_recent_filings"},
        required_permission=Permission.DOCUMENTS_READ.value,
    )
)
_gateway.register_connector(
    MCPConnectorConfig(
        connector_id="finarq-mcp-local",
        name="FINARQ Verified Financial Tools (MCP)",
        description="Local stdio MCP server exposing deterministic financial math and citation verification.",
        enabled=True,
        read_only=True,
        allow_external_transfer=False,
        allowed_tools={"calculate_financial_metric", "verify_financial_citation"},
        required_permission=Permission.ANSWERS_EXECUTE.value,
    )
)


@router.get("", summary="List configured MCP connectors (credentials never returned)")
async def list_connectors(
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    return {
        "tenant_id": principal.tenant_id,
        "connectors": [
            {
                "connector_id": c.connector_id,
                "name": c.name,
                "description": c.description,
                "enabled": c.enabled,
                "read_only": c.read_only,
                "allowed_tools": sorted(c.allowed_tools),
            }
            for c in _gateway.list_connectors()
        ],
    }


@router.post("/{connector_id}/enable", summary="Enable an approved MCP connector")
async def enable_connector(
    connector_id: str,
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_WRITE)),
) -> dict[str, Any]:
    cfg = _gateway.set_connector_enabled(connector_id, True)
    if not cfg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connector not found.")
    return {"connector_id": cfg.connector_id, "enabled": cfg.enabled}


@router.post("/{connector_id}/disable", summary="Disable an MCP connector")
async def disable_connector(
    connector_id: str,
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_WRITE)),
) -> dict[str, Any]:
    cfg = _gateway.set_connector_enabled(connector_id, False)
    if not cfg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connector not found.")
    return {"connector_id": cfg.connector_id, "enabled": cfg.enabled}


@router.get("/audit", summary="Retrieve tenant-scoped MCP gateway audit history")
async def get_connector_audit(
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    records = _gateway.get_audit_log(principal.tenant_id)
    return {
        "tenant_id": principal.tenant_id,
        "audit_records": [
            {
                "connector_id": r.connector_id,
                "tool_name": r.tool_name,
                "decision": r.decision.value,
                "reason": r.reason,
            }
            for r in records
        ],
    }
