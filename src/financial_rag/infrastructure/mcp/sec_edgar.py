"""Read-only SEC EDGAR official financial data connector (Phase 3.6)."""

import asyncio
import time
from typing import Any

import httpx

from financial_rag.domain.exceptions import ExternalServiceError
from financial_rag.infrastructure.mcp.network_security import validate_outbound_url

MAX_SEC_RESPONSE_BYTES = 10 * 1024 * 1024  # 10 MB cap


class SECEdgarConnector:
    """Read-only connector for official SEC EDGAR APIs (www.sec.gov & data.sec.gov)."""

    def __init__(
        self,
        user_agent: str = "FINARQ-Research-Platform/2.0 (contact@finarq.local)",
        timeout_seconds: float = 20.0,
        min_interval_seconds: float = 0.15,
    ) -> None:
        self._headers = {"User-Agent": user_agent, "Accept": "application/json"}
        self._timeout = timeout_seconds
        self._min_interval = min_interval_seconds
        self._last_request_ts = 0.0
        self._cache: dict[str, Any] = {}

    async def _get_json(self, url: str) -> dict[str, Any]:
        validate_outbound_url(url)
        if url in self._cache:
            return dict(self._cache[url])

        elapsed = time.monotonic() - self._last_request_ts
        if elapsed < self._min_interval:
            await asyncio.sleep(self._min_interval - elapsed)

        try:
            async with httpx.AsyncClient(
                timeout=self._timeout, follow_redirects=False, headers=self._headers
            ) as client:
                resp = await client.get(url)
            self._last_request_ts = time.monotonic()
            resp.raise_for_status()
            if len(resp.content) > MAX_SEC_RESPONSE_BYTES:
                raise ExternalServiceError(
                    service_name="sec_edgar",
                    message="SEC EDGAR response exceeded maximum allowed size.",
                )
            data = dict(resp.json())
            self._cache[url] = data
            return data
        except ExternalServiceError:
            raise
        except Exception as ex:
            raise ExternalServiceError(
                service_name="sec_edgar",
                message=f"SEC EDGAR request failed: {type(ex).__name__}",
                details={"url": url},
            ) from ex

    async def lookup_cik_by_ticker(self, ticker: str) -> dict[str, str]:
        """Resolve a stock ticker symbol to a 10-digit zero-padded SEC CIK."""
        t_clean = ticker.upper().strip()
        data = await self._get_json("https://www.sec.gov/files/company_tickers.json")
        for entry in data.values():
            if str(entry.get("ticker", "")).upper() == t_clean:
                cik_str = str(entry["cik_str"]).zfill(10)
                return {
                    "ticker": t_clean,
                    "cik": cik_str,
                    "title": str(entry.get("title", "")),
                    "source_url": f"https://data.sec.gov/submissions/CIK{cik_str}.json",
                }
        raise ExternalServiceError(
            service_name="sec_edgar",
            message=f"Ticker '{t_clean}' not found in SEC company_tickers.json",
        )

    async def get_recent_filings(
        self, cik: str, forms: tuple[str, ...] = ("10-K", "10-Q"), limit: int = 10
    ) -> list[dict[str, Any]]:
        """Discover recent 10-K / 10-Q / 8-K filings for a CIK."""
        cik_padded = str(cik).strip().zfill(10)
        url = f"https://data.sec.gov/submissions/CIK{cik_padded}.json"
        data = await self._get_json(url)
        recent = data.get("filings", {}).get("recent", {})
        form_list = recent.get("form", [])
        acc_list = recent.get("accessionNumber", [])
        date_list = recent.get("filingDate", [])
        doc_list = recent.get("primaryDocument", [])

        results: list[dict[str, Any]] = []
        cik_int = str(int(cik_padded))
        for form, acc, fdate, pdoc in zip(form_list, acc_list, date_list, doc_list, strict=False):
            if form in forms:
                acc_nodash = acc.replace("-", "")
                results.append(
                    {
                        "cik": cik_padded,
                        "entity_name": data.get("name", ""),
                        "form": form,
                        "accession_number": acc,
                        "filing_date": fdate,
                        "primary_document": pdoc,
                        "source_url": f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{pdoc}",
                    }
                )
                if len(results) >= limit:
                    break
        return results
