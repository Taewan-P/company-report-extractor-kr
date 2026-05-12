from __future__ import annotations

import json
from pathlib import Path

from .client import OpenDartClient
from .company import CompanyResolver
from .converter import convert_pdf_to_markdown
from .csv_writer import write_financial_csv
from .dart_document import DartDocumentClient, DocumentArtifact
from .errors import OpenDartError
from .filing import select_latest_final_filing
from .paths import financial_paths, report_paths


def download_financial_statement(
    client: OpenDartClient,
    resolver: CompanyResolver,
    company_query: str,
    year: int,
    reprt_code: str,
    fs_div: str,
    output_dir: Path,
) -> tuple[Path, Path]:
    company = resolver.resolve(company_query)
    data = client.full_financial_statement(company.corp_code, year, reprt_code, fs_div)
    rows = list(data.get("list") or [])
    if not rows:
        raise OpenDartError("No financial statement rows were returned.")
    json_path, csv_path = financial_paths(output_dir, company_query, year, reprt_code, fs_div)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    write_financial_csv(rows, csv_path)
    return json_path, csv_path


def download_report_document(
    client: OpenDartClient,
    resolver: CompanyResolver,
    document_client: DartDocumentClient,
    company_query: str,
    year: int,
    output_dir: Path,
    report_kind: str,
) -> tuple[Path, Path, DocumentArtifact]:
    company = resolver.resolve(company_query)
    filing = select_latest_final_filing(client.list_disclosures(company.corp_code, year))
    rcept_no = str(filing["rcept_no"])
    artifact = (
        document_client.select_business_report(rcept_no)
        if report_kind == "사업보고서"
        else document_client.select_operating_report(rcept_no)
    )
    pdf_path, markdown_path = report_paths(output_dir, company_query, year, report_kind)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.write_bytes(document_client.download_pdf(artifact))
    convert_pdf_to_markdown(pdf_path, markdown_path)
    return pdf_path, markdown_path, artifact
