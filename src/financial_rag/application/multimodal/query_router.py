"""Modality-aware query routing for multimodal financial retrieval (Phase 1.8)."""

from dataclasses import dataclass

from financial_rag.common.types import ModalityType


@dataclass(frozen=True)
class QueryModalityPlan:
    """Routing plan specifying target modalities and weights for a query."""

    primary_modality: ModalityType
    target_modalities: tuple[ModalityType, ...]
    is_cross_modal: bool


_CHART_KEYWORDS = ("chart", "graph", "bar", "line", "pie", "trend", "plot", "figure", "visual")
_TABLE_KEYWORDS = ("table", "balance sheet", "income statement", "cash flow", "row", "column", "fy20")


def classify_query_modality(query: str) -> QueryModalityPlan:
    """Classify a financial query into target retrieval modalities."""
    q = query.lower()
    wants_chart = any(kw in q for kw in _CHART_KEYWORDS)
    wants_table = any(kw in q for kw in _TABLE_KEYWORDS)

    if wants_chart and wants_table:
        return QueryModalityPlan(
            primary_modality=ModalityType.TABLE,
            target_modalities=(ModalityType.TABLE, ModalityType.CHART, ModalityType.TEXT),
            is_cross_modal=True,
        )
    if wants_chart:
        return QueryModalityPlan(
            primary_modality=ModalityType.CHART,
            target_modalities=(ModalityType.CHART, ModalityType.FIGURE, ModalityType.TEXT),
            is_cross_modal=False,
        )
    if wants_table:
        return QueryModalityPlan(
            primary_modality=ModalityType.TABLE,
            target_modalities=(ModalityType.TABLE, ModalityType.TEXT),
            is_cross_modal=False,
        )
    return QueryModalityPlan(
        primary_modality=ModalityType.TEXT,
        target_modalities=(ModalityType.TEXT, ModalityType.TABLE),
        is_cross_modal=False,
    )
