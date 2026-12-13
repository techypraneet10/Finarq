"""Layout-aware document understanding using PyMuPDF (Phase 1.2)."""

from typing import Protocol, runtime_checkable
from uuid import uuid4

import fitz

from financial_rag.common.types import BlockType, ExtractionMethod, ModalityType
from financial_rag.domain.entities.multimodal import MultimodalRegion
from financial_rag.domain.entities.value_objects import BoundingBox


@runtime_checkable
class LayoutAnalyzerProtocol(Protocol):
    """Provider abstraction for document layout analysis."""

    def analyze_page(
        self,
        pdf_bytes: bytes,
        page_number: int,
        tenant_id: str,
        document_id: str,
        version_id: str,
    ) -> list[MultimodalRegion]:
        """Extract typed layout regions in reading order for a single page."""
        ...


class PyMuPDFLayoutAnalyzer(LayoutAnalyzerProtocol):
    """CPU-friendly, Windows-compatible layout analyzer built on PyMuPDF."""

    def __init__(self, header_margin_ratio: float = 0.08, footer_margin_ratio: float = 0.92) -> None:
        self._header_ratio = header_margin_ratio
        self._footer_ratio = footer_margin_ratio

    def analyze_page(
        self,
        pdf_bytes: bytes,
        page_number: int,
        tenant_id: str,
        document_id: str,
        version_id: str,
    ) -> list[MultimodalRegion]:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        try:
            if page_number < 1 or page_number > len(doc):
                return []
            page = doc[page_number - 1]
            width = float(page.rect.width)
            height = float(page.rect.height)
            page_dict = page.get_text("dict")
            raw_blocks = page_dict.get("blocks", [])

            regions: list[MultimodalRegion] = []
            # Sort by column-aware reading order (top-to-bottom, left-to-right)
            sorted_blocks = sorted(
                raw_blocks,
                key=lambda b: (round(float(b["bbox"][1]) / 20.0), float(b["bbox"][0])),
            )

            for idx, blk in enumerate(sorted_blocks, start=1):
                x0, y0, x1, y1 = (float(v) for v in blk["bbox"])
                bbox = BoundingBox(
                    x0=x0, y0=y0, x1=x1, y1=y1, page_width=width, page_height=height
                )
                blk_type_num = blk.get("type", 0)

                if blk_type_num == 1:
                    block_type = BlockType.IMAGE
                    modality = ModalityType.IMAGE
                    content = f"[Image Region on Page {page_number}]"
                else:
                    lines = blk.get("lines", [])
                    text = " ".join(
                        span.get("text", "")
                        for line in lines
                        for span in line.get("spans", [])
                    ).strip()
                    if not text:
                        continue
                    rel_y0 = y0 / height if height > 0 else 0.0
                    rel_y1 = y1 / height if height > 0 else 0.0
                    if rel_y1 <= self._header_ratio:
                        block_type = BlockType.HEADER
                    elif rel_y0 >= self._footer_ratio:
                        block_type = BlockType.FOOTER
                    elif text.lower().startswith(("figure ", "chart ", "table ")):
                        block_type = BlockType.CAPTION
                    elif len(text) < 90 and text.isupper():
                        block_type = BlockType.HEADING
                    else:
                        block_type = BlockType.PARAGRAPH
                    modality = ModalityType.TEXT
                    content = text

                regions.append(
                    MultimodalRegion(
                        region_id=str(uuid4()),
                        tenant_id=tenant_id,
                        document_id=document_id,
                        version_id=version_id,
                        page_number=page_number,
                        bounding_box=bbox,
                        block_type=block_type,
                        modality=modality,
                        reading_order=idx,
                        extraction_method=ExtractionMethod.NATIVE,
                        confidence=0.95,
                        normalized_content=content,
                    )
                )
            return regions
        finally:
            doc.close()
