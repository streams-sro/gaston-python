"""Python client library for the Gaston API.

Transcription, translation, AI digests and full-text search of sentences within
transcribed recordings.
"""

from __future__ import annotations

from .client import GastonClient
from .constants import (
    ALERT_NOTIFICATIONS,
    DIGEST_DETAILS,
    EXPORT_FORMATS,
    SUPPORTED_LANGUAGES,
    TRANSLATION_LANGUAGES,
    TRANSLATION_OPTIONS,
)
from .exceptions import (
    AuthenticationError,
    BadRequestError,
    ConflictError,
    GastonAPIError,
    GastonError,
    NotFoundError,
    RateLimitError,
)
from .models import (
    Alert,
    AlertList,
    AlertSource,
    AlignTranslationResult,
    Digest,
    DigestCitation,
    DigestText,
    Directory,
    Media,
    MediaExport,
    MediaList,
    SearchResults,
    Sentence,
    Source,
    SourceDownload,
    SourceList,
    SourceResult,
    TranscribeResult,
    TranslateResult,
    Usage,
    User,
)

__version__ = "1.1.0"

__all__ = [
    "GastonClient",
    # exceptions
    "GastonError",
    "GastonAPIError",
    "AuthenticationError",
    "BadRequestError",
    "ConflictError",
    "NotFoundError",
    "RateLimitError",
    # models
    "User",
    "Usage",
    "Media",
    "MediaList",
    "MediaExport",
    "Sentence",
    "Directory",
    "Source",
    "SourceList",
    "SourceResult",
    "SourceDownload",
    "Alert",
    "AlertList",
    "AlertSource",
    "Digest",
    "DigestText",
    "DigestCitation",
    "TranscribeResult",
    "TranslateResult",
    "AlignTranslationResult",
    "SearchResults",
    # constants
    "ALERT_NOTIFICATIONS",
    "DIGEST_DETAILS",
    "EXPORT_FORMATS",
    "SUPPORTED_LANGUAGES",
    "TRANSLATION_LANGUAGES",
    "TRANSLATION_OPTIONS",
]