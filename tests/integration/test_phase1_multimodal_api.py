"""Integration and security tests for Phase 1 multimodal APIs, ingestion, and vision."""

import fitz
import pytest
from httpx import ASGITransport, AsyncClient

from financial_rag.application.multimodal.chart_extractor import (
    extract_explicit_chart_points,
)
from financial_rag.common.types import ValueCertainty
from financial_rag.domain.exceptions import ExternalServiceError
from financial_rag.domain.interfaces.vision import VisionAnalysisRequest
from financial_rag.infrastructure.vision import GeminiVisionProvider, get_vision_provider
from financial_rag.main import app


def _make_chart_pdf_bytes() -> bytes:
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 72), "ACME CORP FY2024", fontsize=14)
    page.insert_text((72, 110), "Total Revenue: $1,250.50 million", fontsize=12)
    page.insert_text((72, 140), "Figure 1: Revenue Bar Chart FY2022-FY2024", fontsize=11)
    return doc.tobytes()


def test_chart_extractor_distinguishes_exact_estimated_missing() -> None:
    pts = extract_explicit_chart_points(
        [("FY22", 900.0, True), ("FY23", 1050.0, False), ("FY24", None, False)]
    )
    assert pts[0].certainty == ValueCertainty.EXACT
    assert pts[1].certainty == ValueCertainty.ESTIMATED
    assert pts[2].certainty == ValueCertainty.MISSING


@pytest.mark.asyncio
async def test_gemini_vision_provider_enforces_transfer_and_key_guards() -> None:
    provider = get_vision_provider(provider="gemini", api_key="", allow_external_transfer=False)
    assert isinstance(provider, GeminiVisionProvider)
    req = VisionAnalysisRequest(
        image_bytes=b"abc",
        prompt="Describe chart",
        tenant_id="tenant-a",
        document_id="doc-1",
    )
    with pytest.raises(ExternalServiceError, match="disabled"):
        await provider.analyze_image(req)

    provider_no_key = GeminiVisionProvider(api_key="", allow_external_transfer=True)
    with pytest.raises(ExternalServiceError, match="API key"):
        await provider_no_key.analyze_image(req)


@pytest.mark.asyncio
async def test_multimodal_regions_and_page_image_endpoints_enforce_tenant_isolation() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_a = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_a@financial.org", "password": "Password123!"},
        )
        assert login_a.status_code == 200
        headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}

        pdf_bytes = _make_chart_pdf_bytes()
        upload = await client.post(
            "/api/v1/documents",
            headers=headers_a,
            files={"file": ("acme_multimodal.pdf", pdf_bytes, "application/pdf")},
        )
        assert upload.status_code == 202
        doc_id = upload.json()["document_id"]

        regions_resp = await client.get(f"/api/v1/documents/{doc_id}/regions", headers=headers_a)
        assert regions_resp.status_code == 200
        data = regions_resp.json()
        assert data["document_id"] == doc_id
        assert len(data["regions"]) >= 2

        img_resp = await client.get(f"/api/v1/documents/{doc_id}/pages/1/image", headers=headers_a)
        assert img_resp.status_code == 200
        assert img_resp.headers["content-type"] == "image/png"
        assert img_resp.content[:4] == b"\x89PNG"

        # Cross-tenant IDOR check
        login_b = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_b@financial.org", "password": "Password123!"},
        )
        assert login_b.status_code == 200
        headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}

        idor_regions = await client.get(f"/api/v1/documents/{doc_id}/regions", headers=headers_b)
        assert idor_regions.status_code == 404

        idor_img = await client.get(f"/api/v1/documents/{doc_id}/pages/1/image", headers=headers_b)
        assert idor_img.status_code == 404
