from __future__ import annotations

import re
from pathlib import Path


def safe_name(value: str) -> str:
    cleaned = re.sub(r"[\\/:*?\"<>|\s]+", "_", value.strip())
    return cleaned.strip("_") or "unknown"


def financial_paths(output_dir: Path, company: str, year: int, reprt_code: str, fs_div: str) -> tuple[Path, Path]:
    stem = f"{safe_name(company)}_{year}_{reprt_code}_{fs_div}_financial_statement"
    return output_dir / f"{stem}.json", output_dir / f"{stem}.csv"


def report_paths(output_dir: Path, company: str, year: int, report_kind: str) -> tuple[Path, Path]:
    stem = f"{safe_name(company)}_{year}_{safe_name(report_kind)}"
    return output_dir / f"{stem}.pdf", output_dir / f"{stem}.md"
