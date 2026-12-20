"""Typed models for Gaston API responses.

Every model keeps the original decoded payload in ``raw`` so that fields not
explicitly mapped here are still accessible.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .constants import (
    DIGEST_STATE_ERROR,
    DIGEST_STATE_READY,
    SOURCE_DOWNLOAD_STATE_ERROR,
    SOURCE_DOWNLOAD_STATE_FINISHED,
)


@dataclass
class Usage:
    """Account usage information."""

    files_left: int
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Usage":
        return cls(files_left=data.get("filesLeft", 0), raw=data)


@dataclass
class User:
    """The authenticated user (``GET /user/me``)."""

    id: str
    email: str
    enabled: bool
    usage: Usage
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "User":
        return cls(
            id=data.get("id"),
            email=data.get("email"),
            enabled=data.get("enabled", False),
            usage=Usage.from_dict(data.get("usage", {})),
            raw=data,
        )


@dataclass
class Sentence:
    """A single transcribed (or translated) sentence."""

    id: int | None
    speaker: Any | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Sentence":
        return cls(id=data.get("id"), speaker=data.get("speaker"), raw=data)

    @property
    def text(self) -> str | None:
        return self.raw.get("body")


@dataclass
class Media:
    """Full media detail (``GET /media``)."""

    id: str
    title: str | None
    state: str | None
    origin: str | None
    origin_url: str | None
    file: str | None
    error: str | None
    thumbnail: str | None
    duration: int | None
    published_at: Any | None
    added_at: Any | None
    transcription_progress: int | None
    download_progress: int | None
    language: str | None
    available_languages: dict[str, Any]
    sentences: list[Sentence]
    diarized_sentences: dict[str, Any]
    translation_alignment: dict[str, Any]
    directory_id: int | None = None
    #: Whether ``sentences`` cover only the beginning of the media because of a
    #: free plan limit. Only reported by :meth:`GastonClient.get_media`.
    truncated: bool = False
    #: Why the transcript is truncated, when it is.
    truncated_reason: str | None = None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Media":
        return cls(
            id=data.get("id"),
            title=data.get("title"),
            state=data.get("state"),
            origin=data.get("origin"),
            origin_url=data.get("originUrl"),
            file=data.get("file"),
            error=data.get("error"),
            thumbnail=data.get("thumbnail"),
            duration=data.get("duration"),
            published_at=data.get("published_at"),
            added_at=data.get("added_at"),
            transcription_progress=data.get("transcription_progress"),
            download_progress=data.get("download_progress"),
            language=data.get("language"),
            available_languages=data.get("available_languages") or {},
            sentences=[Sentence.from_dict(s) for s in data.get("sentences") or []],
            diarized_sentences=data.get("diarized_sentences") or {},
            translation_alignment=data.get("translation_alignment") or {},
            directory_id=data.get("directory_id", data.get("dir_id")),
            truncated=bool(data.get("truncated")),
            truncated_reason=data.get("truncated_reason"),
            raw=data,
        )


@dataclass
class MediaList:
    """A page of media items (``GET /media/list``).

    Each item is a :class:`Media`. Note that the listing endpoint returns a
    lighter view than :meth:`get_media`: ``sentences`` is empty, ``language`` is
    ``None`` (use ``available_languages`` instead) and only ``directory_id`` is
    populated.
    """

    media: list["Media"]
    total: int
    pages: int
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MediaList":
        return cls(
            media=[Media.from_dict(m) for m in data.get("media") or []],
            total=data.get("total", 0),
            pages=data.get("pages", 0),
            raw=data,
        )

    def __iter__(self):
        return iter(self.media)

    def __len__(self) -> int:
        return len(self.media)


@dataclass
class TranscribeResult:
    """Result of a transcription request (``id`` + ``state``)."""

    id: str
    state: str | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TranscribeResult":
        return cls(id=data.get("id"), state=data.get("state"), raw=data)


@dataclass
class TranslateResult:
    """Result of a translation request."""

    id: str
    available_languages: dict[str, Any]
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TranslateResult":
        return cls(
            id=data.get("id"),
            available_languages=data.get("available_languages") or {},
            raw=data,
        )


@dataclass
class AlignTranslationResult:
    """Result of a word-level translation alignment request."""

    id: str
    target_lang: str | None
    alignment_progress: int | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AlignTranslationResult":
        return cls(
            id=data.get("id"),
            target_lang=data.get("target_lang"),
            alignment_progress=data.get("alignment_progress"),
            raw=data,
        )


@dataclass
class MediaExport:
    """An exported media file (``GET /media/export``).

    Unlike the other models this wraps a file rather than a JSON payload, so
    there is no ``raw`` dict.
    """

    content: bytes
    filename: str | None
    content_type: str | None

    @property
    def text(self) -> str:
        """The content decoded as UTF-8 (for the text, CSV and SRT formats)."""
        return self.content.decode("utf-8")

    def save(self, path: str | os.PathLike[str]) -> Path:
        """Write the export to ``path``.

        If ``path`` is an existing directory, the file is written inside it
        using :attr:`filename` as suggested by the server.

        Returns:
            The path the file was written to.
        """
        target = Path(path)
        if target.is_dir():
            if not self.filename:
                raise ValueError("The server did not suggest a filename; pass a file path.")
            target = target / self.filename
        target.write_bytes(self.content)
        return target


@dataclass
class Source:
    """A source of media: a YouTube channel, a website or your own uploads."""

    id: str
    title: str | None
    #: ``user`` (uploads), ``youtube`` or ``web``.
    type: str | None
    thumbnail: str | None
    #: Default language of the source, if known.
    language: str | None
    #: Whether the source can be monitored and fully downloaded (YouTube
    #: channels only).
    can_monitor: bool
    #: Whether new media of the source is added to your library automatically.
    monitoring: bool
    #: Number of media items of this source in your library.
    media_count: int
    #: Publication date of the newest media item of this source in your library.
    last_published_at: Any | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Source":
        return cls(
            id=data.get("id"),
            title=data.get("title"),
            type=data.get("type"),
            thumbnail=data.get("thumbnail"),
            language=data.get("language"),
            can_monitor=bool(data.get("can_monitor")),
            monitoring=bool(data.get("monitoring")),
            media_count=data.get("media_count") or 0,
            last_published_at=data.get("last_published_at"),
            raw=data,
        )


@dataclass
class SourceList:
    """A page of sources (``GET /source/list``)."""

    sources: list[Source]
    total: int
    pages: int
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SourceList":
        return cls(
            sources=[Source.from_dict(s) for s in data.get("sources") or []],
            total=data.get("total", 0),
            pages=data.get("pages", 0),
            raw=data,
        )

    def __iter__(self):
        return iter(self.sources)

    def __len__(self) -> int:
        return len(self.sources)


@dataclass
class SourceResult:
    """Result of adding a source (``POST /source``)."""

    source: Source
    #: The media item the source was added by, queued for transcription.
    media: TranscribeResult
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SourceResult":
        return cls(
            source=Source.from_dict(data.get("source") or {}),
            media=TranscribeResult.from_dict(data.get("media") or {}),
            raw=data,
        )


@dataclass
class SourceDownload:
    """A full download of a source (``POST /source/download``,
    ``GET /source/download``)."""

    source_id: str
    #: See the ``SOURCE_DOWNLOAD_STATE_*`` constants.
    state: str | None
    #: Media added to your library so far, as reported by the server.
    added_media: Any | None
    #: URLs that could not be downloaded, as reported by the server.
    failed_urls: Any | None
    created_at: Any | None
    started_at: Any | None
    finished_at: Any | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SourceDownload":
        return cls(
            source_id=data.get("source_id"),
            state=data.get("state"),
            added_media=data.get("added_media"),
            failed_urls=data.get("failed_urls"),
            created_at=data.get("created_at"),
            started_at=data.get("started_at"),
            finished_at=data.get("finished_at"),
            raw=data,
        )

    @property
    def is_failed(self) -> bool:
        """Whether the download as a whole failed."""
        return self.state == SOURCE_DOWNLOAD_STATE_ERROR

    @property
    def is_finished(self) -> bool:
        """Whether the download reached a final state (including a failure) and
        polling can stop."""
        return self.state == SOURCE_DOWNLOAD_STATE_FINISHED or self.is_failed


@dataclass
class AlertSource:
    """A source watched by an :class:`Alert`."""

    id: str
    title: str | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AlertSource":
        return cls(id=data.get("id"), title=data.get("title"), raw=data)


@dataclass
class Alert:
    """A saved query that notifies you about new matching content (``GET /alert``)."""

    id: int
    title: str | None
    query: str
    #: ``False`` while the alert is paused and sends no emails.
    enabled: bool
    #: Whether all sources are watched; :attr:`sources` is empty then.
    all_sources: bool
    sources: list[AlertSource]
    #: How often emails are sent, see :data:`ALERT_NOTIFICATIONS`.
    notification: str | None
    #: Where emails are sent; ``None`` means the email of your account.
    email: str | None
    created_at: Any | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Alert":
        return cls(
            id=data.get("id"),
            title=data.get("title"),
            query=data.get("query"),
            enabled=bool(data.get("enabled")),
            all_sources=bool(data.get("all_sources")),
            sources=[AlertSource.from_dict(s) for s in data.get("sources") or []],
            notification=data.get("notification"),
            email=data.get("email"),
            created_at=data.get("created_at"),
            raw=data,
        )


@dataclass
class AlertList:
    """A page of alerts (``GET /alert/list``)."""

    alerts: list[Alert]
    total: int
    pages: int
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AlertList":
        return cls(
            alerts=[Alert.from_dict(a) for a in data.get("alerts") or []],
            total=data.get("total", 0),
            pages=data.get("pages", 0),
            raw=data,
        )

    def __iter__(self):
        return iter(self.alerts)

    def __len__(self) -> int:
        return len(self.alerts)


@dataclass
class DigestCitation:
    """A citation inside a digest text, pointing at the transcript sentences
    that support a statement."""

    #: The marker as it appears in the text, e.g. ``[S12-S15]``.
    marker: str | None
    title: str | None
    sentence_ids: list[int]
    #: Start of the first cited sentence, in seconds.
    start: float | None
    #: End of the last cited sentence, in seconds.
    end: float | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DigestCitation":
        return cls(
            marker=data.get("marker"),
            title=data.get("title"),
            sentence_ids=data.get("sentence_ids") or [],
            start=data.get("start"),
            end=data.get("end"),
            raw=data,
        )


@dataclass
class DigestText:
    """An AI-generated text of a digest (its summary, or the answer to its
    question) with the citations it refers to."""

    #: The text; ``None`` when generating it failed (see :attr:`error`).
    text: str | None
    citations: list[DigestCitation]
    error: str | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DigestText":
        return cls(
            text=data.get("text"),
            citations=[DigestCitation.from_dict(c) for c in data.get("citations") or []],
            error=data.get("error"),
            raw=data,
        )


@dataclass
class Digest:
    """An AI digest of a media item (``POST /digest``, ``GET /digest``).

    ``POST /digest`` only returns the ids and states; the remaining fields are
    filled in by ``GET /digest``.
    """

    #: The public id of the media being digested.
    id: str | None
    #: State of the media (see the ``MEDIA_STATE_*`` constants).
    state: str | None
    digest_id: str | None
    #: State of the digest (see the ``DIGEST_STATE_*`` constants).
    digest_state: str | None
    #: ``brief`` or ``detailed``.
    detail: str | None = None
    #: The question asked about the media, if any.
    question: str | None = None
    #: Language of the summary and answer; set once the digest is ready.
    language: str | None = None
    #: Reported while the media is still being transcribed.
    transcription_progress: int | None = None
    #: Set once the digest is ready.
    summary: DigestText | None = None
    #: Set once the digest is ready, if a question was asked. If only the
    #: question failed, its ``text`` is ``None`` and its ``error`` is set.
    answer: DigestText | None = None
    #: Why the digest failed, when its state is ``error``.
    error: str | None = None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Digest":
        summary = data.get("summary")
        answer = data.get("answer")
        return cls(
            id=data.get("id"),
            state=data.get("state"),
            digest_id=data.get("digest_id"),
            digest_state=data.get("digest_state"),
            detail=data.get("detail"),
            question=data.get("question"),
            language=data.get("language"),
            transcription_progress=data.get("transcription_progress"),
            summary=DigestText.from_dict(summary) if isinstance(summary, dict) else None,
            answer=DigestText.from_dict(answer) if isinstance(answer, dict) else None,
            error=data.get("error"),
            raw=data,
        )

    @property
    def is_ready(self) -> bool:
        """Whether the summary is available. The answer may still have failed;
        check ``answer.error``."""
        return self.digest_state == DIGEST_STATE_READY

    @property
    def is_failed(self) -> bool:
        """Whether the digest failed (see :attr:`error`)."""
        return self.digest_state == DIGEST_STATE_ERROR

    @property
    def is_finished(self) -> bool:
        """Whether the digest reached a final state and polling can stop."""
        return self.is_ready or self.is_failed


@dataclass
class Directory:
    """A directory in the user's library."""

    id: int | None
    title: str | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Directory":
        return cls(id=data.get("id"), title=data.get("title"), raw=data)


@dataclass
class SearchResults:
    """Results of a sentence search (``GET /sentence/search``, ``GET /alert/matches``).

    Each entry in :attr:`results` is a dict with two keys: ``_sentence`` (the
    matched sentence and its ``media`` metadata) and ``_highlight`` (the matched
    fragments with ``<hlt>...</hlt>`` markers around the hit terms).
    """

    results: list[dict[str, Any]]
    total: int | None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SearchResults":
        results: list[dict[str, Any]] = []
        total: int | None = None
        if isinstance(data, dict):
            results = data.get("results") or []
            # ``total`` is an Elasticsearch total object: {"value": N, ...}.
            total_obj = data.get("total")
            if isinstance(total_obj, dict):
                total = total_obj.get("value")
            elif isinstance(total_obj, int):
                total = total_obj
        return cls(results=results, total=total, raw=data)

    def __iter__(self):
        return iter(self.results)

    def __len__(self) -> int:
        return len(self.results)