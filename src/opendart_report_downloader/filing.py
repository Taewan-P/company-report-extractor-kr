from __future__ import annotations

from typing import Any

from .errors import FilingNotFoundError


def select_latest_final_filing(filings: list[dict[str, Any]]) -> dict[str, Any]:
    candidates = [
        filing
        for filing in filings
        if "사업보고서" in str(filing.get("report_nm", "")) and "첨부" not in str(filing.get("report_nm", ""))
    ]
    if not candidates:
        raise FilingNotFoundError("No annual 사업보고서 filing was found.")
    return sorted(candidates, key=lambda item: (str(item.get("rcept_dt", "")), str(item.get("rcept_no", ""))), reverse=True)[0]
