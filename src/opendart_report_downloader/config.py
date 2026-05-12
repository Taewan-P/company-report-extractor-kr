from __future__ import annotations

import os

from .errors import ConfigError


def resolve_api_key(api_key: str | None) -> str:
    key = (api_key or os.getenv("OPENDART_API_KEY") or "").strip()
    if not key:
        raise ConfigError("OpenDART API key is required via --api-key or OPENDART_API_KEY.")
    return key
