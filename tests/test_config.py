import pytest

from opendart_report_downloader.config import resolve_api_key
from opendart_report_downloader.errors import ConfigError


def test_cli_api_key_wins(monkeypatch):
    monkeypatch.setenv("OPENDART_API_KEY", "env-key")

    assert resolve_api_key("cli-key") == "cli-key"


def test_env_api_key_used(monkeypatch):
    monkeypatch.setenv("OPENDART_API_KEY", "env-key")

    assert resolve_api_key(None) == "env-key"


def test_missing_api_key_fails(monkeypatch):
    monkeypatch.delenv("OPENDART_API_KEY", raising=False)

    with pytest.raises(ConfigError, match="API key"):
        resolve_api_key(None)
