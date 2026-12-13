"""Standards-compliant FINARQ MCP Server exposing read-only financial tools (Phase 3.3)."""

from decimal import Decimal
from typing import Any

from mcp.server.mcpserver import MCPServer

from financial_rag.application.research.calculator import (
    calculate_cagr,
    calculate_growth_rate,
    calculate_margin,
)
from financial_rag.infrastructure.mcp.sec_edgar import SECEdgarConnector

mcp_server = MCPServer("finarq-financial-intelligence")
_sec = SECEdgarConnector()


@mcp_server.tool()
def calculate_financial_metric(
    operation: str,
    value_a: str,
    value_b: str,
    unit: str = "USD",
    period_a: str = "FY2023",
    period_b: str = "FY2024",
    years: int = 1,
) -> dict[str, Any]:
    """Execute deterministic financial calculations (growth_rate, margin, cagr) using Decimal math."""
    dec_a = Decimal(value_a)
    dec_b = Decimal(value_b)
    if operation == "growth_rate":
        res = calculate_growth_rate(dec_a, dec_b, unit, (period_a, period_b), ("mcp-tool",))
    elif operation == "margin":
        res = calculate_margin(dec_a, dec_b, "margin", period_a, ("mcp-tool",))
    elif operation == "cagr":
        res = calculate_cagr(dec_a, dec_b, years, (period_a, period_b), ("mcp-tool",))
    else:
        return {"validation_status": "rejected", "reason": f"Unsupported operation '{operation}'"}
    return {
        "formula_id": res.formula_id,
        "result": str(res.result) if res.result is not None else None,
        "unit": res.unit,
        "validation_status": res.validation_status,
        "reason": res.reason,
    }


@mcp_server.tool()
async def sec_lookup_cik(ticker: str) -> dict[str, str]:
    """Resolve a US equity ticker symbol to its official SEC EDGAR CIK."""
    return await _sec.lookup_cik_by_ticker(ticker)


@mcp_server.tool()
async def sec_recent_filings(cik: str, limit: int = 5) -> list[dict[str, Any]]:
    """Retrieve recent 10-K and 10-Q filings metadata from SEC EDGAR."""
    return await _sec.get_recent_filings(cik=cik, limit=min(max(limit, 1), 20))


@mcp_server.tool()
def verify_financial_citation(
    document_id: str,
    page_number: int,
    region_id: str,
) -> dict[str, Any]:
    """Validate that a citation reference contains required provenance identifiers."""
    valid = bool(document_id.strip()) and page_number >= 1 and bool(region_id.strip())
    return {
        "valid": valid,
        "document_id": document_id,
        "page_number": page_number,
        "region_id": region_id,
    }


if __name__ == "__main__":
    mcp_server.run(transport="stdio")
