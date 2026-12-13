"""Typed Internal Financial Tool Registry with server-side tenant injection (Phase 2.7)."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from financial_rag.domain.exceptions import AuthorizationError, ValidationError


@dataclass(frozen=True)
class RegisteredTool:
    tool_id: str
    description: str
    required_permission: str
    timeout_seconds: float
    handler: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]]


class FinancialToolRegistry:
    """Allowlisted tool registry enforcing server-side tenant_id and argument validation."""

    def __init__(self) -> None:
        self._tools: dict[str, RegisteredTool] = {}

    def register(self, tool: RegisteredTool) -> None:
        self._tools[tool.tool_id] = tool

    def list_tools(self) -> list[str]:
        return sorted(self._tools.keys())

    async def invoke(
        self,
        tool_id: str,
        tenant_id: str,
        arguments: dict[str, Any],
        granted_permissions: set[str],
    ) -> dict[str, Any]:
        tool = self._tools.get(tool_id)
        if not tool:
            raise ValidationError(message=f"Tool '{tool_id}' is not registered.")
        if tool.required_permission not in granted_permissions:
            raise AuthorizationError(
                message=f"Missing permission '{tool.required_permission}' for tool '{tool_id}'."
            )
        # Never allow caller/LLM arguments to override server-injected tenant_id
        sanitized_args = {k: v for k, v in arguments.items() if k != "tenant_id"}
        return await tool.handler(tenant_id, sanitized_args)
