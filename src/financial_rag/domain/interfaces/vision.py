"""Provider-agnostic Vision Language Model (VLM) interface (Phase 1.5)."""

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class VisionAnalysisRequest:
    """Input for region-level or page-level vision analysis."""

    image_bytes: bytes
    prompt: str
    tenant_id: str
    document_id: str
    page_number: int = 1
    region_id: str | None = None
    max_tokens: int = 1024
    timeout_seconds: float = 30.0


@dataclass(frozen=True)
class VisionAnalysisResult:
    """Structured candidate evidence returned by a vision model (always untrusted)."""

    description: str
    detected_modality: str = "unknown"
    extracted_labels: list[str] = field(default_factory=list)
    candidate_values: list[dict[str, Any]] = field(default_factory=list)
    confidence: float = 0.0
    provider: str = "unknown"
    model: str = "unknown"
    tokens_used: int = 0
    is_candidate_only: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class VisionProviderProtocol(Protocol):
    """Contract for multimodal vision providers (Gemini, OpenAI, Fake)."""

    async def analyze_image(self, request: VisionAnalysisRequest) -> VisionAnalysisResult:
        """Analyze an image region and return structured candidate evidence."""
        ...

    async def health_check(self) -> bool:
        """Verify vision provider availability."""
        ...
