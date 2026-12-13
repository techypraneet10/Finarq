"""Deterministic Financial Query Compiler (Phase 2.1)."""

import re

from financial_rag.application.multimodal.query_router import classify_query_modality
from financial_rag.domain.entities.research import (
    CalculationRequirement,
    FinancialEntity,
    MetricSpecification,
    PeriodKind,
    PeriodSpecification,
    ResearchQuery,
)

_FY_RE = re.compile(r"\bFY\s*(20\d{2})\b", re.IGNORECASE)
_CY_RE = re.compile(r"\b(20\d{2})\b")
_Q_RE = re.compile(r"\bQ([1-4])\s*(20\d{2})\b", re.IGNORECASE)
_TICKER_RE = re.compile(r"\b([A-Z]{2,5})\b")

_METRIC_CATALOG: dict[str, tuple[str, bool]] = {
    "revenue": ("revenue", True),
    "net income": ("net_income", True),
    "operating income": ("operating_income", True),
    "gross profit": ("gross_profit", True),
    "operating margin": ("operating_margin", True),
    "gross margin": ("gross_margin", True),
    "net margin": ("net_margin", True),
    "cash": ("cash_and_equivalents", False),
    "assets": ("total_assets", False),
    "debt": ("total_debt", False),
    "equity": ("total_equity", False),
    "current ratio": ("current_ratio", False),
}

_STOP_TICKERS = {"FY", "CY", "Q1", "Q2", "Q3", "Q4", "YOY", "QOQ", "CAGR", "ROA", "ROE", "AND", "THE", "FOR", "WHY", "HOW", "WHAT", "USD", "EUR"}


def compile_research_query(raw_query: str) -> ResearchQuery:
    """Compile a user financial question into a validated ResearchQuery specification."""
    q_clean = raw_query.strip()
    q_lower = q_clean.lower()

    # 1. Periods
    periods: list[PeriodSpecification] = []
    seen_labels: set[str] = set()
    for m in _Q_RE.finditer(q_clean):
        lbl = f"Q{m.group(1)} {m.group(2)}"
        if lbl not in seen_labels:
            seen_labels.add(lbl)
            periods.append(
                PeriodSpecification(
                    label=lbl,
                    kind=PeriodKind.FISCAL_QUARTER,
                    year=int(m.group(2)),
                    quarter=int(m.group(1)),
                )
            )
    for m in _FY_RE.finditer(q_clean):
        lbl = f"FY{m.group(1)}"
        if lbl not in seen_labels:
            seen_labels.add(lbl)
            periods.append(
                PeriodSpecification(label=lbl, kind=PeriodKind.FISCAL_YEAR, year=int(m.group(1)))
            )
    if not periods:
        for m in _CY_RE.finditer(q_clean):
            lbl = m.group(1)
            if lbl not in seen_labels:
                seen_labels.add(lbl)
                periods.append(
                    PeriodSpecification(label=lbl, kind=PeriodKind.CALENDAR_YEAR, year=int(lbl))
                )

    # 2. Metrics
    metrics = [
        MetricSpecification(name=k, normalized_key=norm_k, is_flow=is_flow)
        for k, (norm_k, is_flow) in _METRIC_CATALOG.items()
        if k in q_lower
    ]

    # 3. Entities (tickers)
    entities = [
        FinancialEntity(name=t, ticker=t)
        for t in dict.fromkeys(_TICKER_RE.findall(q_clean))
        if t not in _STOP_TICKERS
    ]

    # 4. Calculations & Comparisons
    calcs: list[CalculationRequirement] = []
    metric_keys = tuple(m.normalized_key for m in metrics)
    period_labels = tuple(p.label for p in periods)
    if "growth" in q_lower or "percentage change" in q_lower:
        calcs.append(CalculationRequirement(operation="growth", metrics=metric_keys, periods=period_labels))
    if "cagr" in q_lower:
        calcs.append(CalculationRequirement(operation="cagr", metrics=metric_keys, periods=period_labels))
    if "margin" in q_lower:
        calcs.append(CalculationRequirement(operation="margin", metrics=metric_keys, periods=period_labels))
    if "ratio" in q_lower:
        calcs.append(CalculationRequirement(operation="ratio", metrics=metric_keys, periods=period_labels))

    is_comparison = any(w in q_lower for w in ("compare", "comparison", "versus", "vs", "between"))
    modality_plan = classify_query_modality(q_clean)

    ambiguities: list[str] = []
    if not q_clean:
        ambiguities.append("Query text is empty.")
    if is_comparison and len(periods) < 2 and len(entities) < 2:
        ambiguities.append("Comparison requested without two distinct periods or entities.")

    complexity = "simple"
    if len(calcs) > 0 and (len(periods) >= 2 or is_comparison or "why" in q_lower):
        complexity = "comparison" if is_comparison else "multi_hop"

    return ResearchQuery(
        raw_query=q_clean,
        objective=q_clean,
        entities=tuple(entities),
        metrics=tuple(metrics),
        periods=tuple(periods),
        calculations=tuple(calcs),
        is_comparison=is_comparison,
        is_cross_modal=modality_plan.is_cross_modal,
        ambiguities=tuple(ambiguities),
        complexity=complexity,
    )
