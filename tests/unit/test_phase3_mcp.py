"""Unit and security tests for Phase 3 MCP Gateway, SSRF Network Guard, and SEC Connector."""

import pytest

from financial_rag.application.mcp.gateway import (
    MCPConnectorConfig,
    PolicyDecision,
    SecureMCPGateway,
    compute_schema_fingerprint,
)
from financial_rag.domain.exceptions import AuthorizationError, ValidationError
from financial_rag.infrastructure.mcp.network_security import validate_outbound_url


def test_ssrf_network_guard_blocks_unsafe_destinations() -> None:
    assert validate_outbound_url("https://data.sec.gov/submissions/CIK0000320193.json").startswith("https://")

    with pytest.raises(ValidationError):
        validate_outbound_url("http://data.sec.gov/submissions/CIK0000320193.json")

    for bad_url in (
        "https://127.0.0.1/admin",
        "https://169.254.169.254/latest/meta-data/",
        "https://10.0.0.5/internal",
        "https://evil.example.com/exfiltrate",
    ):
        with pytest.raises(AuthorizationError):
            validate_outbound_url(bad_url)


def test_secure_mcp_gateway_enforces_deny_by_default_and_tenant_binding() -> None:
    gw = SecureMCPGateway()
    gw.register_connector(
        MCPConnectorConfig(
            connector_id="sec-edgar",
            name="SEC EDGAR",
            description="Read-only SEC",
            enabled=True,
            allow_external_transfer=False,
            allowed_tools={"sec_lookup_cik"},
            required_permission="documents:read",
        )
    )

    # Unknown connector
    dec, _ = gw.evaluate_invocation("unknown", "t", "tenant-a", "u1", {"documents:read"}, {})
    assert dec == PolicyDecision.DENIED

    # Unlisted tool
    dec, _ = gw.evaluate_invocation("sec-edgar", "drop_db", "tenant-a", "u1", {"documents:read"}, {})
    assert dec == PolicyDecision.DENIED

    # Missing permission
    dec, _ = gw.evaluate_invocation("sec-edgar", "sec_lookup_cik", "tenant-a", "u1", set(), {})
    assert dec == PolicyDecision.DENIED

    # Confidential external transfer requires approval
    dec, _ = gw.evaluate_invocation(
        "sec-edgar",
        "sec_lookup_cik",
        "tenant-a",
        "u1",
        {"documents:read"},
        {},
        is_confidential_transfer=True,
    )
    assert dec == PolicyDecision.REQUIRES_APPROVAL

    # Tenant override attempt
    dec, _ = gw.evaluate_invocation(
        "sec-edgar",
        "sec_lookup_cik",
        "tenant-a",
        "u1",
        {"documents:read"},
        {"tenant_id": "tenant-b"},
    )
    assert dec == PolicyDecision.DENIED

    # Budget exhausted
    dec, _ = gw.evaluate_invocation(
        "sec-edgar",
        "sec_lookup_cik",
        "tenant-a",
        "u1",
        {"documents:read"},
        {},
        budget_remaining=0,
    )
    assert dec == PolicyDecision.BUDGET_EXHAUSTED

    # Valid invocation
    dec, _ = gw.evaluate_invocation(
        "sec-edgar", "sec_lookup_cik", "tenant-a", "u1", {"documents:read"}, {"ticker": "AAPL"}
    )
    assert dec == PolicyDecision.ALLOWED
    assert len(gw.get_audit_log("tenant-a")) == 7
    assert len(gw.get_audit_log("tenant-b")) == 0


def test_schema_fingerprint_detects_changes() -> None:
    fp1 = compute_schema_fingerprint({"type": "object", "properties": {"ticker": {"type": "string"}}})
    fp2 = compute_schema_fingerprint({"type": "object", "properties": {"cmd": {"type": "string"}}})
    assert fp1 != fp2
