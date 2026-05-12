class DownloaderError(Exception):
    """Base class for user-facing downloader failures."""


class ConfigError(DownloaderError):
    """Raised when required runtime configuration is missing."""


class OpenDartError(DownloaderError):
    """Raised when OpenDART returns an error or malformed response."""


class CompanyNotFoundError(DownloaderError):
    """Raised when company input cannot be resolved to one corporation."""


class FilingNotFoundError(DownloaderError):
    """Raised when no suitable filing exists for the requested input."""


class ArtifactNotFoundError(DownloaderError):
    """Raised when a report PDF or attachment cannot be selected."""


class ConversionError(DownloaderError):
    """Raised when PDF-to-Markdown conversion fails."""
