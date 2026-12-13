"""Deterministic fake Vision Language Model provider for automated testing."""

import io

from PIL import Image

from financial_rag.domain.exceptions import ValidationError
from financial_rag.domain.interfaces.vision import (
    VisionAnalysisRequest,
    VisionAnalysisResult,
    VisionProviderProtocol,
)

MAX_IMAGE_PIXELS = 25_000_000  # Decompression-bomb guard (25 MP)


def validate_vision_image(image_bytes: bytes) -> tuple[int, int]:
    """Validate image bytes and enforce decompression-bomb / dimension limits."""
    if not image_bytes:
        raise ValidationError(message="Empty image bytes provided to vision provider")
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            w, h = img.size
            if w <= 0 or h <= 0 or (w * h) > MAX_IMAGE_PIXELS:
                raise ValidationError(
                    message=f"Image dimensions {w}x{h} exceed safety limits",
                    details={"width": w, "height": h, "max_pixels": MAX_IMAGE_PIXELS},
                )
            return w, h
    except ValidationError:
        raise
    except Exception as ex:
        raise ValidationError(message=f"Invalid or malformed image bytes: {ex}") from ex


class FakeVisionProvider(VisionProviderProtocol):
    """Deterministic fake vision provider for offline and CI regression tests."""

    async def analyze_image(self, request: VisionAnalysisRequest) -> VisionAnalysisResult:
        w, h = validate_vision_image(request.image_bytes)
        return VisionAnalysisResult(
            description=(
                f"[FakeVision Candidate] Analyzed {w}x{h} region on page {request.page_number}."
            ),
            detected_modality="chart",
            extracted_labels=["FY2023", "FY2024"],
            candidate_values=[],
            confidence=0.85,
            provider="fake",
            model="fake-vision-v1",
            tokens_used=64,
            is_candidate_only=True,
        )

    async def health_check(self) -> bool:
        return True
