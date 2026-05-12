from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urljoin
from urllib.error import URLError
from urllib.request import HTTPCookieProcessor, Request, build_opener

from .errors import ArtifactNotFoundError


DART_BASE = "https://dart.fss.or.kr"
OPTION_RE = re.compile(
    r'<option[^>]+value="rcpNo=(?P<rcp>\d+)&amp;dcmNo=(?P<dcm>\d+)"[^>]*>(?P<title>.*?)</option>',
    re.DOTALL,
)
DCM_RE = re.compile(r"\['dcmNo'\]\s*=\s*\"(?P<dcm>\d+)\"")
PDF_HREF_RE = re.compile(r'href="(?P<href>/pdf/download/pdf\.do\?[^"]+)"')


@dataclass(frozen=True)
class DocumentArtifact:
    rcept_no: str
    dcm_no: str
    title: str
    source_route: str


class DartDocumentClient:
    def __init__(self, base_url: str = DART_BASE, timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.opener = build_opener(HTTPCookieProcessor())

    def filing_page(self, rcept_no: str) -> str:
        return self._read_text(f"{self.base_url}/dsaf001/main.do?rcpNo={rcept_no}")

    def select_business_report(self, rcept_no: str) -> DocumentArtifact:
        page = self.filing_page(rcept_no)
        match = DCM_RE.search(page)
        if not match:
            raise ArtifactNotFoundError(f"No main document dcmNo was found for filing {rcept_no}.")
        return DocumentArtifact(rcept_no=rcept_no, dcm_no=match.group("dcm"), title="사업보고서", source_route="main-disclosure")

    def select_operating_report(self, rcept_no: str) -> DocumentArtifact:
        page = self.filing_page(rcept_no)
        matches = [artifact for artifact in self._parse_attachments(page) if _is_operating_report(artifact.title)]
        if not matches:
            raise ArtifactNotFoundError(f"No 영업보고서 attachment was found for filing {rcept_no}.")
        return sorted(matches, key=lambda item: (len(item.title), item.dcm_no))[0]

    def download_pdf(self, artifact: DocumentArtifact) -> bytes:
        page = self._read_text(
            f"{self.base_url}/pdf/download/main.do?rcp_no={artifact.rcept_no}&dcm_no={artifact.dcm_no}"
        )
        match = PDF_HREF_RE.search(page)
        if not match:
            raise ArtifactNotFoundError(f"No PDF download link was found for dcmNo {artifact.dcm_no}.")
        payload = self._read_bytes(urljoin(self.base_url, html.unescape(match.group("href"))))
        if not payload.startswith(b"%PDF"):
            raise ArtifactNotFoundError(f"Downloaded artifact for dcmNo {artifact.dcm_no} was not a PDF.")
        return payload

    def _parse_attachments(self, page: str) -> Iterable[DocumentArtifact]:
        for match in OPTION_RE.finditer(page):
            title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(match.group("title")))).strip()
            yield DocumentArtifact(
                rcept_no=match.group("rcp"),
                dcm_no=match.group("dcm"),
                title=title,
                source_route="attachment",
            )

    def _read_text(self, url: str) -> str:
        return self._read_bytes(url).decode("utf-8", errors="replace")

    def _read_bytes(self, url: str) -> bytes:
        request = Request(url, headers={"User-Agent": "company-report-extractor-kr/0.1"})
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                return response.read()
        except (OSError, URLError) as exc:
            raise ArtifactNotFoundError(f"DART document request failed for {url}: {exc}") from exc


def _is_operating_report(title: str) -> bool:
    normalized = re.sub(r"\s+", "", title)
    return "영업보고서" in normalized
