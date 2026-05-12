from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .client import OpenDartClient
from .company import CompanyResolver
from .config import resolve_api_key
from .dart_document import DartDocumentClient
from .errors import DownloaderError
from .pipelines import download_financial_statement, download_report_document


def _base_parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--company", required=True, help="corp_code, Korean company name, or 6-digit stock code")
    parser.add_argument("--year", required=True, type=int, help="Business year, e.g. 2023")
    parser.add_argument("--output-dir", default="data", type=Path)
    parser.add_argument("--api-key", help="OpenDART API key. Defaults to OPENDART_API_KEY.")
    return parser


def financial_main(argv: list[str] | None = None) -> int:
    parser = _base_parser("Download OpenDART full financial statements as JSON and CSV.")
    parser.add_argument("--reprt-code", required=True, help="OpenDART report code, e.g. 11011")
    parser.add_argument("--fs-div", required=True, help="OpenDART financial statement division, e.g. CFS or OFS")
    args = parser.parse_args(argv)
    try:
        client = OpenDartClient(resolve_api_key(args.api_key))
        outputs = download_financial_statement(
            client,
            CompanyResolver(client),
            args.company,
            args.year,
            args.reprt_code,
            args.fs_div,
            args.output_dir,
        )
    except DownloaderError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Wrote {outputs[0]}")
    print(f"Wrote {outputs[1]}")
    return 0


def report_main(report_kind: str, argv: list[str] | None = None) -> int:
    parser = _base_parser(f"Download a {report_kind} PDF and convert it to Markdown.")
    args = parser.parse_args(argv)
    try:
        client = OpenDartClient(resolve_api_key(args.api_key))
        pdf_path, markdown_path, artifact = download_report_document(
            client,
            CompanyResolver(client),
            DartDocumentClient(),
            args.company,
            args.year,
            args.output_dir,
            report_kind,
        )
    except DownloaderError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Selected {artifact.title} ({artifact.source_route}, dcmNo={artifact.dcm_no})")
    print(f"Wrote {pdf_path}")
    print(f"Wrote {markdown_path}")
    return 0
