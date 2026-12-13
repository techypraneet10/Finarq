# FINARQ V2 — Phase 0.1: Real Tesseract OCR Verification

## Status: `PASS_WITH_DOCUMENTED_LIMITATIONS`
- **Engine:** `tesseract.exe` (`C:\Program Files\Tesseract-OCR\tesseract.exe`)
- **Version:** `tesseract v5.4.0.20240606` (Leptonica `1.84.1`)
- **Available Languages:** `eng`, `osd`
- **Repository Adapter Status:** `src/financial_rag/infrastructure/ocr/` currently implements `mock_ocr.py` (`PARSER_OCR_PROVIDER=mock`); no `tesseract_ocr.py` adapter exists yet in V1.
- **Real OCR Execution:** Executed `tesseract.exe` (`-l eng --psm 6` and `tsv`) on a rasterized-only scanned PDF fixture (`artifacts/v2/phase-0/ocr/scanned_financial_fixture.pdf`, `native_text_len: 0`).
  - **Text Extracted:** `ACME FINANCIAL CORP - Q4 2024 SUMMARY`, `Total Revenue: ,250.50 million`, `Net Income: (.75) million`, `Cash and Equivalents: .00 million` (`artifacts/v2/phase-0/ocr/tesseract_output.txt`).
  - **Bounding Boxes:** `30` TSV lines with word-level bounding boxes and confidence (`artifacts/v2/phase-0/ocr/tesseract_output.tsv`).
  - **Observed Limitation:** At 200 DPI, Tesseract dropped `$1`, `$42`, `$310` adjacent to `$` signs; reported as observed without manual correction.
