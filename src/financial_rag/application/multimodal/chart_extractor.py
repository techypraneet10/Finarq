"""Chart and figure detection, cropping, and structured metadata extraction (Phase 1.4)."""

import re
from uuid import uuid4

import fitz

from financial_rag.common.types import BlockType, ModalityType, ValueCertainty
from financial_rag.domain.entities.multimodal import (
    ChartDataPoint,
    ChartRegion,
    MultimodalRegion,
)

_CHART_TITLE_RE = re.compile(r"^(?:figure|chart|exhibit)\s*\d*[:.\-]?\s*(.+)$", re.IGNORECASE)
_SUPPORTED_CHART_TYPES = ("bar", "grouped_bar", "stacked_bar", "line", "pie", "trend")


def classify_chart_type(caption_or_title: str) -> str:
    """Classify chart type from caption/title text, returning 'unknown' if ambiguous."""
    text = caption_or_title.lower()
    if "stacked" in text:
        return "stacked_bar"
    if "grouped" in text:
        return "grouped_bar"
    if "bar" in text:
        return "bar"
    if "line" in text or "trend" in text:
        return "line"
    if "pie" in text or "share" in text or "breakdown" in text:
        return "pie"
    return "unknown"


class ChartExtractor:
    """Extracts ChartRegion metadata and crops visual regions from PDF pages."""

    def extract_charts_from_regions(
        self,
        pdf_bytes: bytes,
        regions: list[MultimodalRegion],
        page_number: int,
        document_id: str,
        version_id: str,
    ) -> list[ChartRegion]:
        """Identify image/chart/figure regions on a page and associate nearby captions."""
        visual_regions = [
            r
            for r in regions
            if r.page_number == page_number
            and r.modality in (ModalityType.IMAGE, ModalityType.CHART, ModalityType.FIGURE)
        ]
        if not visual_regions:
            return []

        captions = [
            r
            for r in regions
            if r.page_number == page_number and r.block_type == BlockType.CAPTION
        ]

        charts: list[ChartRegion] = []
        for idx, vr in enumerate(visual_regions, start=1):
            caption_text = ""
            for cap in captions:
                if abs(cap.reading_order - vr.reading_order) <= 2:
                    caption_text = cap.normalized_content
                    break

            title_match = _CHART_TITLE_RE.match(caption_text)
            title = title_match.group(1).strip() if title_match else (caption_text or f"Figure {idx} (Page {page_number})")
            chart_type = classify_chart_type(caption_text or title)
            uncertainty = (
                None
                if chart_type in _SUPPORTED_CHART_TYPES
                else "Chart type could not be deterministically classified from caption/layout."
            )

            charts.append(
                ChartRegion(
                    chart_id=str(uuid4()),
                    region_id=vr.region_id,
                    document_id=document_id,
                    version_id=version_id,
                    page_number=page_number,
                    chart_type=chart_type,
                    title=title,
                    bounding_box=vr.bounding_box,
                    caption=caption_text,
                    data_points=[],
                    uncertainty_reason=uncertainty,
                )
            )
        return charts

    def crop_region_png(self, pdf_bytes: bytes, page_number: int, bbox_tuple: tuple[float, float, float, float], dpi: int = 150) -> bytes:
        """Render and crop a chart/figure region from a PDF page as PNG bytes."""
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        try:
            page = doc[page_number - 1]
            clip = fitz.Rect(*bbox_tuple)
            pix = page.get_pixmap(dpi=dpi, clip=clip)
            return bytes(pix.tobytes("png"))
        finally:
            doc.close()


def extract_explicit_chart_points(labels_and_values: list[tuple[str, float | None, bool]]) -> list[ChartDataPoint]:
    """Build ChartDataPoint items preserving EXACT vs ESTIMATED vs MISSING certainty."""
    points: list[ChartDataPoint] = []
    for label, val, is_explicit in labels_and_values:
        if val is None:
            certainty = ValueCertainty.MISSING
        elif is_explicit:
            certainty = ValueCertainty.EXACT
        else:
            certainty = ValueCertainty.ESTIMATED
        points.append(ChartDataPoint(label=label, value=val, certainty=certainty))
    return points
