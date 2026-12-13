"""Vision Language Model infrastructure package."""

from financial_rag.domain.interfaces.vision import (
    VisionAnalysisRequest,
    VisionAnalysisResult,
    VisionProviderProtocol,
)
from financial_rag.infrastructure.vision.fake_vision import (
    FakeVisionProvider,
    validate_vision_image,
)
from financial_rag.infrastructure.vision.gemini_vision import GeminiVisionProvider


def get_vision_provider(
    provider: str = "fake",
    api_key: str = "",
    model_name: str = "gemini-3.5-flash-lite",
    allow_external_transfer: bool = False,
) -> VisionProviderProtocol:
    """Factory returning configured vision provider (defaults to deterministic FakeVisionProvider)."""
    if provider == "gemini":
        return GeminiVisionProvider(
            api_key=api_key,
            model_name=model_name,
            allow_external_transfer=allow_external_transfer,
        )
    return FakeVisionProvider()


__all__ = [
    "FakeVisionProvider",
    "GeminiVisionProvider",
    "VisionAnalysisRequest",
    "VisionAnalysisResult",
    "VisionProviderProtocol",
    "get_vision_provider",
    "validate_vision_image",
]
