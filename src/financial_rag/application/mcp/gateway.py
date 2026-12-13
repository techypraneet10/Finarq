"""Secure MCP Gateway enforcing deny-by-default policy checks (Phase 3.4 & 3.5)."""

import hashlib
import json
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class PolicyDecision(StrEnum):
    ALLOWED = "allowed"
    DENIED = "denied"
    REQUIRES_APPROVAL = "requires_approval"
    BUDGET_EXHAUSTED = "budget_exhausted"
    CONNECTOR_UNAVAILABLE = "connector_unavailable"


@dataclass
class MCPConnectorConfig:
    connector_id: str
    name: str
    description: str
    enabled: bool = True
    read_only: bool = True
    allow_external_transfer: bool = False
    allowed_tools: set[str] = field(default_factory=set)
    required_permission: str = "answers:execute"
    schema_fingerprints: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class GatewayAuditRecord:
    connector_id: str
    tool_name: str
    tenant_id: str
    user_id: str
    decision: PolicyDecision
    reason: str


def compute_schema_fingerprint(schema: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(schema, sort_keys=True).encode("utf-8")).hexdigest()[:16]


class SecureMCPGateway:
    """Deny-by-default policy enforcement layer for MCP tool discovery and invocation."""

    def __init__(self) -> None:
        self._connectors: dict[str, MCPConnectorConfig] = {}
        self._audit_log: list[GatewayAuditRecord] = []

    def register_connector(self, config: MCPConnectorConfig) -> None:
        self._connectors[config.connector_id] = config

    def list_connectors(self) -> list[MCPConnectorConfig]:
        return list(self._connectors.values())

    def set_connector_enabled(self, connector_id: str, enabled: bool) -> MCPConnectorConfig | None:
        cfg = self._connectors.get(connector_id)
        if not cfg:
            return None
        cfg.enabled = enabled
        return cfg

    def get_audit_log(self, tenant_id: str) -> list[GatewayAuditRecord]:
        return [r for r in self._audit_log if r.tenant_id == tenant_id]

    def evaluate_invocation(
        self,
        connector_id: str,
        tool_name: str,
        tenant_id: str,
        user_id: str,
        granted_permissions: set[str],
        arguments: dict[str, Any],
        is_confidential_transfer: bool = False,
        budget_remaining: int = 1,
    ) -> tuple[PolicyDecision, str]:
        """Enforce deny-by-default checks before any MCP tool call executes."""
        cfg = self._connectors.get(connector_id)
        if not cfg:
            rec = GatewayAuditRecord(
                connector_id, tool_name, tenant_id, user_id, PolicyDecision.DENIED, "Unknown connector"
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        if not cfg.enabled:
            rec = GatewayAuditRecord(
                connector_id,
                tool_name,
                tenant_id,
                user_id,
                PolicyDecision.CONNECTOR_UNAVAILABLE,
                "Connector is disabled",
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        if tool_name not in cfg.allowed_tools:
            rec = GatewayAuditRecord(
                connector_id,
                tool_name,
                tenant_id,
                user_id,
                PolicyDecision.DENIED,
                f"Tool '{tool_name}' is not in connector allowlist",
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        if cfg.required_permission not in granted_permissions:
            rec = GatewayAuditRecord(
                connector_id,
                tool_name,
                tenant_id,
                user_id,
                PolicyDecision.DENIED,
                f"Missing required permission '{cfg.required_permission}'",
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        if is_confidential_transfer and not cfg.allow_external_transfer:
            rec = GatewayAuditRecord(
                connector_id,
                tool_name,
                tenant_id,
                user_id,
                PolicyDecision.REQUIRES_APPROVAL,
                "External transfer of confidential data requires explicit authorization",
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        if budget_remaining <= 0:
            rec = GatewayAuditRecord(
                connector_id,
                tool_name,
                tenant_id,
                user_id,
                PolicyDecision.BUDGET_EXHAUSTED,
                "Execution budget exhausted",
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        if "tenant_id" in arguments and arguments["tenant_id"] != tenant_id:
            rec = GatewayAuditRecord(
                connector_id,
                tool_name,
                tenant_id,
                user_id,
                PolicyDecision.DENIED,
                "Caller attempted to override server-bound tenant_id",
            )
            self._audit_log.append(rec)
            return rec.decision, rec.reason

        rec = GatewayAuditRecord(
            connector_id, tool_name, tenant_id, user_id, PolicyDecision.ALLOWED, "Policy checks passed"
        )
        self._audit_log.append(rec)
        return rec.decision, rec.reason
