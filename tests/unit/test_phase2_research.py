"""Unit tests for Phase 2 Agentic Financial Research components."""

from decimal import Decimal

import pytest

from financial_rag.application.research.calculator import (
    calculate_cagr,
    calculate_growth_rate,
    calculate_margin,
    validate_temporal_compatibility,
)
from financial_rag.application.research.conflict_detector import detect_evidence_conflicts
from financial_rag.application.research.planner import (
    build_research_plan,
    validate_research_plan,
)
from financial_rag.application.research.query_compiler import compile_research_query
from financial_rag.application.research.tool_registry import (
    FinancialToolRegistry,
    RegisteredTool,
)
from financial_rag.common.types import ValueCertainty
from financial_rag.domain.entities.research import (
    PeriodKind,
    PeriodSpecification,
    ResearchPlan,
    ResearchStep,
)
from financial_rag.domain.entities.truth_graph import (
    FinancialTruthGraph,
    TruthGraphEdge,
    TruthGraphNode,
)
from financial_rag.domain.exceptions import AuthorizationError, ValidationError


def test_query_compiler_extracts_entities_periods_metrics_and_calcs() -> None:
    q = compile_research_query(
        "Compare AAPL and MSFT revenue growth and operating margin between FY2022 and FY2024"
    )
    assert [e.ticker for e in q.entities] == ["AAPL", "MSFT"]
    assert [p.label for p in q.periods] == ["FY2022", "FY2024"]
    assert q.is_comparison is True
    assert q.complexity == "comparison"
    assert len(q.calculations) >= 2


def test_planner_rejects_cycles_and_unregistered_tools() -> None:
    cyclic = ResearchPlan(
        plan_id="p-cyc",
        steps=[
            ResearchStep("a", "retrieval", "a", dependencies=("b",)),
            ResearchStep("b", "calculation", "b", dependencies=("a",)),
        ],
    )
    with pytest.raises(ValidationError, match="Cyclic"):
        validate_research_plan(cyclic)

    bad_tool = ResearchPlan(
        plan_id="p-bad",
        steps=[ResearchStep("a", "retrieval", "a", required_tool="exec_shell")],
    )
    with pytest.raises(ValidationError, match="Unsupported"):
        validate_research_plan(bad_tool)

    compiled = compile_research_query("Calculate revenue growth between FY2023 and FY2024")
    valid = build_research_plan(compiled)
    assert len(valid.steps) >= 3


def test_calculator_enforces_exact_certainty_and_zero_guards() -> None:
    rejected = calculate_growth_rate(
        Decimal("100"),
        Decimal("120"),
        "USD",
        ("FY23", "FY24"),
        ("ev-1",),
        certainties=[ValueCertainty.EXACT, ValueCertainty.ESTIMATED],
    )
    assert rejected.validation_status == "rejected"
    assert rejected.result is None

    ok = calculate_growth_rate(
        Decimal("100"), Decimal("125"), "USD", ("FY23", "FY24"), ("ev-1", "ev-2")
    )
    assert ok.validation_status == "verified"
    assert ok.result == Decimal("25.0000")

    margin = calculate_margin(Decimal("25"), Decimal("100"), "operating_margin", "FY24", ("ev-1",))
    assert margin.result == Decimal("25.0000")

    cagr = calculate_cagr(Decimal("100"), Decimal("121"), 2, ("FY22", "FY24"), ("ev-1",))
    assert cagr.result == Decimal("10.0000")


def test_temporal_compatibility_and_conflict_detection() -> None:
    ok, _ = validate_temporal_compatibility(
        [
            PeriodSpecification("FY2024", PeriodKind.FISCAL_YEAR, 2024),
            PeriodSpecification("Q1 2024", PeriodKind.FISCAL_QUARTER, 2024, 1),
        ]
    )
    assert ok is False

    conflicts = detect_evidence_conflicts(
        [
            {"metric": "revenue", "period": "FY2024", "value": 1250, "currency": "USD", "source_id": "s1"},
            {"metric": "revenue", "period": "FY2024", "value": 1300, "currency": "USD", "source_id": "s2"},
        ]
    )
    assert len(conflicts) == 1
    assert conflicts[0].category == "value_disagreement"


def test_truth_graph_enforces_tenant_isolation_and_version_invalidation() -> None:
    graph = FinancialTruthGraph()
    graph.add_node(TruthGraphNode("n1", "FinancialFact", "tenant-a", "Rev 100", "doc1", "v1"))
    graph.add_node(TruthGraphNode("n2", "FinancialFact", "tenant-b", "Rev 200", "doc2", "v1"))
    with pytest.raises(PermissionError):
        graph.add_edge(TruthGraphEdge("e1", "n1", "n2", "SUPPORTS", "tenant-a"))

    removed = graph.invalidate_document_version("doc1", "v1", "tenant-a")
    assert removed == 1


@pytest.mark.asyncio
async def test_tool_registry_enforces_permissions_and_server_tenant() -> None:
    reg = FinancialToolRegistry()

    async def _handler(tenant_id: str, args: dict) -> dict:
        return {"tenant_id": tenant_id, "q": args.get("q")}

    reg.register(RegisteredTool("search_docs", "Search", "documents:read", 5.0, _handler))

    with pytest.raises(AuthorizationError):
        await reg.invoke("search_docs", "tenant-a", {"q": "rev"}, set())

    res = await reg.invoke(
        "search_docs", "tenant-a", {"q": "rev", "tenant_id": "tenant-b"}, {"documents:read"}
    )
    assert res["tenant_id"] == "tenant-a"
