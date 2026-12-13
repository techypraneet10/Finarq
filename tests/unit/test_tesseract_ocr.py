"""Unit and real-engine tests for TesseractOCRAdapter and financial numeric safeguards."""

import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from financial_rag.domain.exceptions import OCRError
from financial_rag.infrastructure.ocr import get_ocr_adapter
from financial_rag.infrastructure.ocr.mock_ocr import MockOCRAdapter
from financial_rag.infrastructure.ocr.tesseract import (
    TesseractOCRAdapter,
    detect_uncertain_numeric_tokens,
)


def test_detect_uncertain_numeric_tokens_flags_malformed_values() -> None:
    sample = "Total Revenue: ,250.50 million\nNet Income: (.75) million\nCash: $310.00 million"
    findings = detect_uncertain_numeric_tokens(sample)
    reasons = {f["reason"] for f in findings}
    assert "leading_comma_amount" in reasons
    assert "missing_integer_decimal" in reasons


def test_get_ocr_adapter_preserves_mock_default() -> None:
    adapter = get_ocr_adapter()
    assert isinstance(adapter, MockOCRAdapter)


@pytest.mark.asyncio
async def test_tesseract_missing_executable_raises_ocr_error() -> None:
    adapter = TesseractOCRAdapter()
    with patch("shutil.which", return_value=None), pytest.raises(OCRError, match="not found"):
        await adapter.ocr_page(b"fake-bytes", page_number=1)


@pytest.mark.asyncio
async def test_tesseract_timeout_raises_ocr_error() -> None:
    adapter = TesseractOCRAdapter(timeout_seconds=0.1, executable_path="tesseract")
    with (
        patch("PIL.Image.open"),
        patch("PIL.ImageOps.grayscale"),
        patch("subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="tesseract", timeout=0.1)),
        pytest.raises(OCRError, match="timed out"),
    ):
        await adapter.ocr_page(b"fake-bytes", page_number=1)


@pytest.mark.asyncio
@pytest.mark.skipif(shutil.which("tesseract") is None, reason="Tesseract CLI not installed")
async def test_real_tesseract_ocr_on_scanned_financial_fixture() -> None:
    img_path = Path("artifacts/v2/phase-0/ocr/scanned_page_1_300dpi.png")
    if not img_path.exists():
        pytest.skip("Scanned financial fixture not present")

    adapter = TesseractOCRAdapter(lang="eng", psm=6, grayscale=True)
    assert await adapter.health_check() is True

    result = await adapter.ocr_page(img_path.read_bytes(), page_number=1)
    assert "$1,250.50" in result.text
    assert "($42.75)" in result.text
    assert "$310.00" in result.text
    assert len(result.blocks) > 0
    assert result.confidence > 0.8
    assert result.metadata["numeric_integrity_ok"] is True
