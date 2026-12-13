"""Tesseract OCR adapter for scanned financial document pages."""

import asyncio
import csv
import io
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any
from uuid import uuid4

from financial_rag.common.types import BlockType, ExtractionMethod
from financial_rag.domain.entities.models import LayoutBlock
from financial_rag.domain.entities.value_objects import BoundingBox
from financial_rag.domain.exceptions import OCRError
from financial_rag.domain.interfaces.ocr import OCRAdapterProtocol, OCRResult
from financial_rag.infrastructure.logging import get_logger

logger = get_logger("financial_rag.infrastructure.ocr.tesseract")

_SUSPICIOUS_NUMERIC_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("leading_comma_amount", re.compile(r"(?:^|[\s($]),\d{3}(?:\.\d+)?")),
    ("missing_integer_decimal", re.compile(r"(?:^|[\s($])\.\d{2}(?:\b|[)%])")),
    ("unbalanced_parentheses", re.compile(r"\([^)]*\d[^)]*$|^[^(]*\d[^)]*\)")),
)


def detect_uncertain_numeric_tokens(text: str) -> list[dict[str, str]]:
    """Flag malformed or suspicious financial numeric tokens without altering raw OCR text."""
    findings: list[dict[str, str]] = []
    for line in text.splitlines():
        for reason, pattern in _SUSPICIOUS_NUMERIC_PATTERNS:
            for match in pattern.finditer(line):
                findings.append({"token": match.group(0).strip(), "reason": reason})
    return findings


class TesseractOCRAdapter(OCRAdapterProtocol):
    """OCR adapter leveraging the Tesseract CLI engine with TSV bounding boxes."""

    def __init__(
        self,
        lang: str = "eng",
        psm: int = 6,
        timeout_seconds: float = 30.0,
        grayscale: bool = True,
        executable_path: str | None = None,
    ) -> None:
        self._lang = lang
        self._psm = psm
        self._timeout_seconds = timeout_seconds
        self._grayscale = grayscale
        self._executable_path = executable_path

    def _resolve_executable(self) -> str:
        exe = self._executable_path or shutil.which("tesseract")
        if not exe:
            raise OCRError(
                message="Tesseract executable not found in PATH",
                details={"executable": self._executable_path or "tesseract"},
            )
        return exe

    def _parse_tsv_blocks(
        self, tsv_text: str, page_number: int, width: float, height: float
    ) -> tuple[list[LayoutBlock], float]:
        blocks: list[LayoutBlock] = []
        confidences: list[float] = []
        reader = csv.DictReader(io.StringIO(tsv_text), delimiter="\t")
        order = 1
        for row in reader:
            word = (row.get("text") or "").strip()
            if not word:
                continue
            try:
                conf_raw = float(row.get("conf", "-1"))
            except ValueError:
                conf_raw = -1.0
            conf = max(0.0, min(1.0, conf_raw / 100.0)) if conf_raw >= 0 else 0.0
            if conf_raw >= 0:
                confidences.append(conf)

            try:
                left = float(row.get("left", 0))
                top = float(row.get("top", 0))
                w = float(row.get("width", 0))
                h = float(row.get("height", 0))
            except ValueError:
                continue

            blocks.append(
                LayoutBlock(
                    id=str(uuid4()),
                    page_number=page_number,
                    block_type=BlockType.TEXT,
                    content=word,
                    reading_order=order,
                    bounding_box=BoundingBox(
                        x0=left,
                        y0=top,
                        x1=left + max(w, 1.0),
                        y1=top + max(h, 1.0),
                        page_width=width,
                        page_height=height,
                    ),
                    confidence=conf,
                    source_method=ExtractionMethod.OCR,
                )
            )
            order += 1

        mean_conf = sum(confidences) / len(confidences) if confidences else 0.0
        return blocks, round(mean_conf, 4)

    async def ocr_page(self, image_bytes: bytes, page_number: int = 1) -> OCRResult:
        """Execute Tesseract OCR on rendered page image."""
        exe = self._resolve_executable()

        def _sync_ocr() -> OCRResult:
            from PIL import Image, ImageOps

            image: Image.Image = Image.open(io.BytesIO(image_bytes))
            if self._grayscale:
                image = ImageOps.grayscale(image)
            width, height = float(image.size[0]), float(image.size[1])

            with tempfile.TemporaryDirectory() as tmpdir:
                img_path = Path(tmpdir) / f"page_{page_number}.png"
                image.save(img_path, format="PNG")

                base_cmd = [
                    exe,
                    str(img_path),
                    "stdout",
                    "-l",
                    self._lang,
                    "--psm",
                    str(self._psm),
                ]
                txt_proc = subprocess.run(
                    base_cmd,
                    capture_output=True,
                    text=True,
                    timeout=self._timeout_seconds,
                    check=True,
                )
                tsv_proc = subprocess.run(
                    [*base_cmd, "tsv"],
                    capture_output=True,
                    text=True,
                    timeout=self._timeout_seconds,
                    check=True,
                )

            extracted_text = txt_proc.stdout.strip()
            blocks, mean_conf = self._parse_tsv_blocks(
                tsv_proc.stdout, page_number, width, height
            )
            uncertain_tokens = detect_uncertain_numeric_tokens(extracted_text)
            metadata: dict[str, Any] = {
                "engine": "tesseract",
                "lang": self._lang,
                "psm": self._psm,
                "page_number": page_number,
                "word_count": len(blocks),
                "uncertain_numeric_tokens": uncertain_tokens,
                "numeric_integrity_ok": len(uncertain_tokens) == 0,
            }
            return OCRResult(
                text=extracted_text,
                blocks=blocks,
                confidence=mean_conf,
                metadata=metadata,
            )

        try:
            return await asyncio.to_thread(_sync_ocr)
        except subprocess.TimeoutExpired as ex:
            raise OCRError(
                message=f"Tesseract OCR timed out after {self._timeout_seconds}s on page {page_number}",
                details={"page_number": page_number, "timeout_seconds": self._timeout_seconds},
            ) from ex
        except subprocess.CalledProcessError as ex:
            raise OCRError(
                message=f"Tesseract OCR failed for page {page_number}: {ex.stderr}",
                details={"page_number": page_number, "returncode": ex.returncode},
            ) from ex
        except OCRError:
            raise
        except Exception as ex:
            logger.warning(f"Tesseract OCR failed: {ex}")
            raise OCRError(
                message=f"Tesseract OCR failed for page {page_number}: {ex}",
                details={"page_number": page_number, "error": str(ex)},
            ) from ex

    async def health_check(self) -> bool:
        try:
            exe = self._resolve_executable()
            proc = await asyncio.to_thread(
                subprocess.run,
                [exe, "--version"],
                capture_output=True,
                text=True,
                timeout=5.0,
            )
            return proc.returncode == 0
        except Exception:
            return False
