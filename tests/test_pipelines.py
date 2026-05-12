import json
import sys
import types
from pathlib import Path

import pytest

from opendart_report_downloader.company import Company
from opendart_report_downloader.dart_document import DocumentArtifact
from opendart_report_downloader.errors import OpenDartError
from opendart_report_downloader.pipelines import download_financial_statement, download_report_document


class FakeResolver:
    def resolve(self, query):
        return Company(corp_code="00126380", corp_name="삼성전자", stock_code="005930")


class FakeOpenDartClient:
    def __init__(self, rows=None):
        self.rows = rows if rows is not None else [{"account_nm": "자산총계", "thstrm_amount": "100"}]
        self.statement_args = None

    def full_financial_statement(self, corp_code, year, reprt_code, fs_div):
        self.statement_args = (corp_code, year, reprt_code, fs_div)
        return {"status": "000", "list": self.rows}

    def list_disclosures(self, corp_code, year):
        return [{"rcept_no": "20240312000736", "rcept_dt": "20240312", "report_nm": "사업보고서 (2023.12)"}]


class FakeDocumentClient:
    def select_business_report(self, rcept_no):
        return DocumentArtifact(rcept_no, "9702846", "사업보고서", "main-disclosure")

    def select_operating_report(self, rcept_no):
        return DocumentArtifact(rcept_no, "9702870", "2024.03.12 영업보고서", "attachment")

    def download_pdf(self, artifact):
        return b"%PDF-1.7"


def test_financial_statement_writes_json_csv_and_preserves_params(tmp_path):
    client = FakeOpenDartClient()

    json_path, csv_path = download_financial_statement(
        client, FakeResolver(), "005930", 2023, "11011", "CFS", tmp_path
    )

    assert client.statement_args == ("00126380", 2023, "11011", "CFS")
    assert json.loads(json_path.read_text(encoding="utf-8"))["list"][0]["account_nm"] == "자산총계"
    assert "account_nm" in csv_path.read_text(encoding="utf-8-sig")


def test_financial_statement_no_rows_fails(tmp_path):
    with pytest.raises(OpenDartError, match="No financial"):
        download_financial_statement(FakeOpenDartClient(rows=[]), FakeResolver(), "005930", 2023, "11011", "CFS", tmp_path)


def test_report_pipeline_writes_pdf_and_markdown(monkeypatch, tmp_path):
    def fake_convert(input_path, output_dir, format):
        Path(output_dir, f"{Path(input_path).stem}.md").write_text("# converted", encoding="utf-8")

    module = types.SimpleNamespace(convert=fake_convert)
    monkeypatch.setitem(sys.modules, "opendataloader_pdf", module)

    pdf_path, markdown_path, artifact = download_report_document(
        FakeOpenDartClient(), FakeResolver(), FakeDocumentClient(), "005930", 2023, tmp_path, "영업보고서"
    )

    assert artifact.source_route == "attachment"
    assert pdf_path.read_bytes().startswith(b"%PDF")
    assert markdown_path.read_text(encoding="utf-8") == "# converted"


def test_business_report_pipeline_uses_main_disclosure_pdf(monkeypatch, tmp_path):
    def fake_convert(input_path, output_dir, format):
        Path(output_dir, f"{Path(input_path).stem}.md").write_text("# converted", encoding="utf-8")

    module = types.SimpleNamespace(convert=fake_convert)
    monkeypatch.setitem(sys.modules, "opendataloader_pdf", module)

    pdf_path, markdown_path, artifact = download_report_document(
        FakeOpenDartClient(), FakeResolver(), FakeDocumentClient(), "005930", 2023, tmp_path, "사업보고서"
    )

    assert artifact.dcm_no == "9702846"
    assert artifact.source_route == "main-disclosure"
    assert pdf_path.read_bytes().startswith(b"%PDF")
    assert markdown_path.read_text(encoding="utf-8") == "# converted"
