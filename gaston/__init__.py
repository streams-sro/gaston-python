"""Python client library for the Gaston API.

Transcription, translation, AI digests and full-text search of sentences within
transcribed recordings.
"""

from __future__ import annotations

from .client import GastonClient
from .constants import (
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

__version__ = "1.0.0"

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
    "Digest",
    "DigestText",
    "DigestCitation",
    "TranscribeResult",
    "TranslateResult",
    "AlignTranslationResult",
    "SearchResults",
    # constants
    "DIGEST_DETAILS",
    "EXPORT_FORMATS",
    "SUPPORTED_LANGUAGES",
    "TRANSLATION_LANGUAGES",
    "TRANSLATION_OPTIONS",
]