from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode
from urllib.error import URLError
from urllib.request import Request, urlopen

from .errors import OpenDartError


OPENDART_BASE = "https://opendart.fss.or.kr/api"


@dataclass
class OpenDartClient:
    api_key: str
    base_url: str = OPENDART_BASE
    timeout: int = 30

    def _url(self, endpoint: str, params: dict[str, str]) -> str:
        payload = {"crtfc_key": self.api_key, **params}
        return f"{self.base_url}/{endpoint}?{urlencode(payload)}"

    def _get_json(self, endpoint: str, params: dict[str, str]) -> dict[str, Any]:
        request = Request(self._url(endpoint, params), headers={"User-Agent": "company-report-extractor-kr/0.1"})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
            data = json.loads(body)
        except (OSError, URLError, json.JSONDecodeError) as exc:
            raise OpenDartError(f"OpenDART request failed for {endpoint}: {exc}") from exc
        status = str(data.get("status", "000"))
        if status != "000":
            raise OpenDartError(f"OpenDART error {status}: {data.get('message', 'unknown error')}")
        return data

    def download_bytes(self, endpoint: str, params: dict[str, str]) -> bytes:
        request = Request(self._url(endpoint, params), headers={"User-Agent": "company-report-extractor-kr/0.1"})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return response.read()
        except (OSError, URLError) as exc:
            raise OpenDartError(f"OpenDART download failed for {endpoint}: {exc}") from exc

    def list_disclosures(self, corp_code: str, year: int) -> list[dict[str, Any]]:
        data = self._get_json(
            "list.json",
            {
                "corp_code": corp_code,
                "bgn_de": f"{year + 1}0101",
                "end_de": f"{year + 1}1231",
                "last_reprt_at": "Y",
                "pblntf_detail_ty": "A001",
                "sort": "date",
                "sort_mth": "desc",
                "page_no": "1",
                "page_count": "100",
            },
        )
        return list(data.get("list") or [])

    def full_financial_statement(self, corp_code: str, year: int, reprt_code: str, fs_div: str) -> dict[str, Any]:
        return self._get_json(
            "fnlttSinglAcntAll.json",
            {
                "corp_code": corp_code,
                "bsns_year": str(year),
                "reprt_code": reprt_code,
                "fs_div": fs_div,
            },
        )

    def corp_code_zip(self) -> bytes:
        return self.download_bytes("corpCode.xml", {})

    def document_zip(self, rcept_no: str) -> bytes:
        return self.download_bytes("document.xml", {"rcept_no": rcept_no})
