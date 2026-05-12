import pytest

from opendart_report_downloader.errors import FilingNotFoundError
from opendart_report_downloader.filing import select_latest_final_filing


def test_selects_latest_final_annual_filing():
    selected = select_latest_final_filing(
        [
            {"rcept_no": "1", "rcept_dt": "20240301", "report_nm": "사업보고서 (2023.12)"},
            {"rcept_no": "3", "rcept_dt": "20240302", "report_nm": "사업보고서 (2023.12)"},
            {"rcept_no": "2", "rcept_dt": "20240302", "report_nm": "사업보고서 (2023.12)"},
        ]
    )

    assert selected["rcept_no"] == "3"


def test_missing_annual_filing_fails():
    with pytest.raises(FilingNotFoundError):
        select_latest_final_filing([{"rcept_no": "1", "rcept_dt": "20240301", "report_nm": "분기보고서"}])
