"""Unit tests for Phase 1 Multimodal Financial Document Intelligence."""

import io

import fitz
import pytest
from PIL import Image

from financial_rag.application.multimodal.query_router import classify_query_modality
from financial_rag.common.types import BlockType, ModalityType, ValueCertainty
from financial_rag.domain.entities.multimodal import ChartDataPoint, ChartRegion
from financial_rag.domain.entities.value_objects import BoundingBox
from financial_rag.domain.exceptions import ValidationError
from financial_rag.domain.interfaces.vision import VisionAnalysisRequest
from financial_rag.infrastructure.layout import PyMuPDFLayoutAnalyzer
from financial_rag.infrastructure.vision import FakeVisionProvider


def test_chart_region_distinguishes_exact_vs_estimated_values() -> None:
    bbox = BoundingBox(x0=0, y0=0, x1=100, y1=100, page_width=612, page_height=792)
    est_only = ChartRegion(
        chart_id="c1",
        region_id="r1",
        document_id="d1",
        version_id="v1",
        page_number=1,
        chart_type="bar",
        title="Revenue Trend",
        bounding_box=bbox,
        data_points=[ChartDataPoint(label="FY24", value=120.0, certainty=ValueCertainty.ESTIMATED)],
    )
    assert est_only.has_verified_exact_values() is False

    with_exact = ChartRegion(
        chart_id="c2",
        region_id="r2",
        document_id="d1",
        version_id="v1",
        page_number=1,
        chart_type="bar",
        title="Revenue Trend",
        bounding_box=bbox,
        data_points=[ChartDataPoint(label="FY24", value=125.5, certainty=ValueCertainty.EXACT)],
    )
    assert with_exact.has_verified_exact_values() is True


def test_pymupdf_layout_analyzer_extracts_typed_regions() -> None:
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 30), "ACME CORP 10-K", fontsize=10)
    page.insert_text((72, 120), "CONSOLIDATED BALANCE SHEET", fontsize=14)
    page.insert_text((72, 160), "Figure 1: Revenue growth chart", fontsize=11)
    pdf_bytes = doc.tobytes()

    analyzer = PyMuPDFLayoutAnalyzer()
    regions = analyzer.analyze_page(pdf_bytes, 1, "tenant-a", "doc-1", "ver-1")
    block_types = [r.block_type for r in regions]
    assert BlockType.HEADER in block_types
    assert BlockType.HEADING in block_types
    assert BlockType.CAPTION in block_types


@pytest.mark.asyncio
async def test_fake_vision_provider_validates_image_and_returns_candidate() -> None:
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color="white").save(buf, format="PNG")
    provider = FakeVisionProvider()
    assert await provider.health_check() is True

    res = await provider.analyze_image(
        VisionAnalysisRequest(
            image_bytes=buf.getvalue(),
            prompt="Describe chart",
            tenant_id="tenant-a",
            document_id="doc-1",
        )
    )
    assert res.is_candidate_only is True
    assert res.provider == "fake"

    with pytest.raises(ValidationError):
        await provider.analyze_image(
            VisionAnalysisRequest(
                image_bytes=b"",
                prompt="Describe chart",
                tenant_id="tenant-a",
                document_id="doc-1",
            )
        )


def test_classify_query_modality_routes_cross_modal_queries() -> None:
    plan = classify_query_modality("Compare FY2024 balance sheet revenue and the annual report chart")
    assert plan.is_cross_modal is True
    assert ModalityType.TABLE in plan.target_modalities
    assert ModalityType.CHART in plan.target_modalities
