# company-report-extractor-kr

Extract Korean company report artifacts from OpenDART and DART.

## Requirements

- Python 3.10+
- Java 11+ for `opendataloader-pdf`
- OpenDART API key in `OPENDART_API_KEY` or passed with `--api-key`

Install locally:

```bash
python -m pip install -e .
```

## Scripts

Download full financial statements as JSON and CSV:

```bash
python scripts/download_financial_statement.py \
  --company 005930 \
  --year 2023 \
  --reprt-code 11011 \
  --fs-div CFS \
  --output-dir data
```

Download a `사업보고서` PDF and convert it to Markdown:

```bash
python scripts/download_business_report.py \
  --company 005930 \
  --year 2023 \
  --output-dir data
```

Download a `영업보고서` attachment PDF and convert it to Markdown:

```bash
python scripts/download_operating_report.py \
  --company 005930 \
  --year 2023 \
  --output-dir data
```

`--company` accepts an 8-digit `corp_code`, an exact Korean company name, or a 6-digit stock code such as `005930`.

The annual report search uses OpenDART `pblntf_detail_ty=A001` for the year after the business year, then selects the latest final filing. `영업보고서` is selected only from filing attachments whose title contains `영업보고서`; the parent `사업보고서` PDF is never treated as an operating report.
