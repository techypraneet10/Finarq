"""Standards-compliant MCP Client for approved stdio MCP servers (Phase 3.2)."""

import asyncio
import sys
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class FinarqMCPClient:
    """Async MCP client communicating with approved stdio MCP servers via official SDK."""

    def __init__(
        self,
        command: str = sys.executable,
        args: list[str] | None = None,
        timeout_seconds: float = 20.0,
    ) -> None:
        self._server_params = StdioServerParameters(
            command=command,
            args=args or ["-m", "financial_rag.infrastructure.mcp.finarq_mcp_server"],
        )
        self._timeout = timeout_seconds

    async def list_tools(self) -> list[dict[str, Any]]:
        """Initialize MCP session, negotiate capabilities, and list discovered tools."""
        async with (
            stdio_client(self._server_params) as (read, write),
            ClientSession(read, write) as session,
        ):
            await asyncio.wait_for(session.initialize(), timeout=self._timeout)
            resp = await asyncio.wait_for(session.list_tools(), timeout=self._timeout)
            return [
                {
                    "name": t.name,
                    "description": t.description or "",
                    "input_schema": t.input_schema,
                }
                for t in resp.tools
            ]

    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Initialize MCP session and invoke a validated tool."""
        async with (
            stdio_client(self._server_params) as (read, write),
            ClientSession(read, write) as session,
        ):
            await asyncio.wait_for(session.initialize(), timeout=self._timeout)
            result = await asyncio.wait_for(
                session.call_tool(tool_name, arguments=arguments),
                timeout=self._timeout,
            )
            texts = [
                getattr(c, "text", str(c))
                for c in (result.content or [])
            ]
            return {
                "is_error": bool(result.is_error),
                "content": texts,
            }
