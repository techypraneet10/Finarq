"""Unified multimodal document region, chart, and evidence models (Phase 1)."""

from dataclasses import dataclass, field
from typing import Any

from financial_rag.common.types import (
    BlockType,
    ExtractionMethod,
    ModalityType,
    ValueCertainty,
)
from financial_rag.domain.entities.value_objects import BoundingBox


@dataclass(frozen=True)
class MultimodalRegion:
    """Unified backward-compatible document region across text, tables, charts, and figures."""

    region_id: str
    tenant_id: str
    document_id: str
    version_id: str
    page_number: int
    bounding_box: BoundingBox
    block_type: BlockType
    modality: ModalityType
    reading_order: int
    extraction_method: ExtractionMethod
    confidence: float
    raw_content_ref: str = ""
    normalized_content: str = ""
    parent_region_id: str | None = None
    validation_status: str = "unverified"
    schema_version: str = "2.0"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ChartDataPoint:
    """Single data point extracted from a financial chart."""

    label: str
    value: float | None
    certainty: ValueCertainty
    unit: str = ""
    period: str = ""


@dataclass(frozen=True)
class ChartRegion:
    """Structured representation of a detected financial chart or figure."""

    chart_id: str
    region_id: str
    document_id: str
    version_id: str
    page_number: int
    chart_type: str  # bar, grouped_bar, stacked_bar, line, pie, trend, unknown
    title: str
    bounding_box: BoundingBox
    x_axis_label: str = ""
    y_axis_label: str = ""
    units: str = ""
    series_names: list[str] = field(default_factory=list)
    data_points: list[ChartDataPoint] = field(default_factory=list)
    caption: str = ""
    image_ref: str = ""
    uncertainty_reason: str | None = None

    def has_verified_exact_values(self) -> bool:
        """Return True only if at least one data point has EXACT certainty."""
        return any(
            dp.certainty == ValueCertainty.EXACT and dp.value is not None
            for dp in self.data_points
        )
