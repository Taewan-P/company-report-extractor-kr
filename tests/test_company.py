import io
import zipfile
from pathlib import Path

import pytest

from opendart_report_downloader.company import CompanyResolver
from opendart_report_downloader.errors import CompanyNotFoundError


class FakeClient:
    def __init__(self):
        self.downloads = 0

    def corp_code_zip(self):
        self.downloads += 1
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<result>
  <list><corp_code>00126380</corp_code><corp_name>삼성전자</corp_name><stock_code>005930</stock_code></list>
  <list><corp_code>00401731</corp_code><corp_name>LG전자</corp_name><stock_code>066570</stock_code></list>
  <list><corp_code>99999999</corp_code><corp_name>중복회사</corp_name><stock_code>000001</stock_code></list>
  <list><corp_code>88888888</corp_code><corp_name>중복회사</corp_name><stock_code>000002</stock_code></list>
</result>"""
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as zf:
            zf.writestr("CORPCODE.xml", xml)
        return payload.getvalue()


def test_direct_corp_code():
    resolver = CompanyResolver(FakeClient(), Path("unused.xml"))

    company = resolver.resolve("00126380")

    assert company.corp_code == "00126380"


def test_stock_code_and_name_resolution(tmp_path):
    client = FakeClient()
    resolver = CompanyResolver(client, tmp_path / "corpCode.xml")

    assert resolver.resolve("005930").corp_name == "삼성전자"
    assert resolver.resolve("LG전자").corp_code == "00401731"
    assert client.downloads == 1


def test_ambiguous_company_fails(tmp_path):
    resolver = CompanyResolver(FakeClient(), tmp_path / "corpCode.xml")

    with pytest.raises(CompanyNotFoundError, match="Ambiguous"):
        resolver.resolve("중복회사")
