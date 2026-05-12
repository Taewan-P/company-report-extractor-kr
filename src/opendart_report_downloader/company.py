from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

from .client import OpenDartClient
from .errors import CompanyNotFoundError


CORP_CODE_RE = re.compile(r"^\d{8}$")
STOCK_CODE_RE = re.compile(r"^\d{6}$")


@dataclass(frozen=True)
class Company:
    corp_code: str
    corp_name: str
    stock_code: str


class CompanyResolver:
    def __init__(self, client: OpenDartClient, cache_path: Path | None = None) -> None:
        self.client = client
        self.cache_path = cache_path or Path("data") / "corpCode.xml"

    def resolve(self, query: str) -> Company:
        normalized = query.strip()
        if CORP_CODE_RE.match(normalized):
            return Company(corp_code=normalized, corp_name=normalized, stock_code="")

        companies = self._load_companies()
        if STOCK_CODE_RE.match(normalized):
            matches = [company for company in companies if company.stock_code == normalized]
        else:
            matches = [company for company in companies if company.corp_name == normalized]

        if not matches:
            raise CompanyNotFoundError(f"No company matched {query!r}.")
        if len(matches) > 1:
            names = ", ".join(f"{item.corp_name}({item.corp_code})" for item in matches[:5])
            raise CompanyNotFoundError(f"Ambiguous company {query!r}: {names}")
        return matches[0]

    def _load_companies(self) -> list[Company]:
        if not self.cache_path.exists():
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            archive = self.client.corp_code_zip()
            with zipfile.ZipFile(io.BytesIO(archive)) as zf:
                xml_name = next((name for name in zf.namelist() if name.lower().endswith(".xml")), None)
                if not xml_name:
                    raise CompanyNotFoundError("corpCode.zip did not contain an XML file.")
                self.cache_path.write_bytes(zf.read(xml_name))

        root = ElementTree.fromstring(self.cache_path.read_bytes())
        companies: list[Company] = []
        for item in root.findall(".//list"):
            corp_code = (item.findtext("corp_code") or "").strip()
            corp_name = (item.findtext("corp_name") or "").strip()
            stock_code = (item.findtext("stock_code") or "").strip()
            if corp_code and corp_name:
                companies.append(Company(corp_code=corp_code, corp_name=corp_name, stock_code=stock_code))
        return companies
