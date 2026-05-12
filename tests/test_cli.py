import pytest

from opendart_report_downloader.cli import financial_main


def test_financial_cli_requires_reprt_code(capsys):
    with pytest.raises(SystemExit) as exc:
        financial_main(["--company", "005930", "--year", "2023", "--fs-div", "CFS", "--api-key", "x"])

    assert exc.value.code == 2
    assert "--reprt-code" in capsys.readouterr().err


def test_financial_cli_requires_fs_div(capsys):
    with pytest.raises(SystemExit) as exc:
        financial_main(["--company", "005930", "--year", "2023", "--reprt-code", "11011", "--api-key", "x"])

    assert exc.value.code == 2
    assert "--fs-div" in capsys.readouterr().err
