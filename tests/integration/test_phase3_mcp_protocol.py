"""Real stdio MCP protocol integration tests and Connector API tests (Phase 3)."""

import json

import pytest
from httpx import ASGITransport, AsyncClient

from financial_rag.infrastructure.mcp.mcp_client import FinarqMCPClient
from financial_rag.main import app


@pytest.mark.asyncio
async def test_real_stdio_mcp_client_server_protocol_roundtrip() -> None:
    """Spawn actual finarq_mcp_server child process over stdio and verify MCP protocol."""
    client = FinarqMCPClient(timeout_seconds=20.0)
    tools = await client.list_tools()
    tool_names = {t["name"] for t in tools}
    assert "calculate_financial_metric" in tool_names
    assert "sec_lookup_cik" in tool_names
    assert "sec_recent_filings" in tool_names
    assert "verify_financial_citation" in tool_names

    calc_res = await client.call_tool(
        "calculate_financial_metric",
        {
            "operation": "growth_rate",
            "value_a": "100",
            "value_b": "125",
            "unit": "USD",
            "period_a": "FY2023",
            "period_b": "FY2024",
        },
    )
    assert calc_res["is_error"] is False
    payload = json.loads(calc_res["content"][0])
    assert payload["validation_status"] == "verified"
    assert payload["result"] == "25.0000"

    cit_res = await client.call_tool(
        "verify_financial_citation",
        {"document_id": "doc-1", "page_number": 1, "region_id": "reg-1"},
    )
    assert cit_res["is_error"] is False
    assert json.loads(cit_res["content"][0])["valid"] is True


@pytest.mark.asyncio
async def test_connectors_api_endpoints_and_rbac() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_a = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_a@financial.org", "password": "Password123!"},
        )
        assert login_a.status_code == 200
        headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}

        list_resp = await client.get("/api/v1/connectors", headers=headers_a)
        assert list_resp.status_code == 200
        ids = {c["connector_id"] for c in list_resp.json()["connectors"]}
        assert "sec-edgar" in ids
        assert "finarq-mcp-local" in ids

        dis_resp = await client.post("/api/v1/connectors/sec-edgar/disable", headers=headers_a)
        assert dis_resp.status_code == 200
        assert dis_resp.json()["enabled"] is False

        en_resp = await client.post("/api/v1/connectors/sec-edgar/enable", headers=headers_a)
        assert en_resp.status_code == 200
        assert en_resp.json()["enabled"] is True

        audit_resp = await client.get("/api/v1/connectors/audit", headers=headers_a)
        assert audit_resp.status_code == 200
