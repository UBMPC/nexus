from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from math import isfinite
from urllib.parse import urlsplit
from xml.etree import ElementTree

MAX_FEED_BYTES = 1_000_000
MAX_FEED_ENTRIES = 200
MAX_TITLE_LENGTH = 500
MAX_SUMMARY_LENGTH = 4_000


@dataclass(frozen=True, slots=True)
class NewsArticle:
    article_id: str
    publisher: str
    title: str
    url: str
    published_at: datetime
    observed_at: datetime
    summary: str


@dataclass(frozen=True, slots=True)
class ParsedNewsFeed:
    publisher: str
    observed_at: datetime
    articles: tuple[NewsArticle, ...]
    skipped_entries: int


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].casefold()


def _child_text(element: ElementTree.Element, name: str) -> str:
    for child in element:
        if _local_name(child.tag) == name:
            return "".join(child.itertext()).strip()
    return ""


def _atom_link(element: ElementTree.Element) -> str:
    links = [child for child in element if _local_name(child.tag) == "link"]
    for link in links:
        rel = link.attrib.get("rel", "alternate")
        href = link.attrib.get("href", "").strip()
        if rel == "alternate" and href:
            return href
    return links[0].attrib.get("href", "").strip() if links else ""


def _parse_timestamp(value: str) -> datetime:
    candidate = value.strip()
    if not candidate:
        raise ValueError("Feed entry has no publication timestamp")
    try:
        parsed = datetime.fromisoformat(candidate.replace("Z", "+00:00"))
    except ValueError:
        parsed = parsedate_to_datetime(candidate)
    if parsed.tzinfo is None:
        raise ValueError("Feed publication timestamp must include a timezone")
    return parsed


def _validate_http_url(value: str) -> str:
    parts = urlsplit(value.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("Feed article URL must be an absolute HTTP(S) URL")
    if parts.username is not None or parts.password is not None:
        raise ValueError("Feed article URL must not contain credentials")
    return value.strip()


def parse_news_feed(
    payload: bytes,
    *,
    publisher: str,
    observed_at: datetime,
    max_bytes: int = MAX_FEED_BYTES,
    max_entries: int = MAX_FEED_ENTRIES,
) -> ParsedNewsFeed:
    """Parse RSS 2.0 or Atom 1.0 bytes without performing network access.

    Callers must supply the first-seen timestamp and publisher identity. The
    parser rejects oversized/entity-declaring documents and skips malformed
    or future-dated individual entries rather than inventing timestamps.
    """
    if not publisher.strip():
        raise ValueError("Feed publisher must not be empty")
    if observed_at.tzinfo is None:
        raise ValueError("Feed observation timestamp must be timezone-aware")
    if not isinstance(payload, bytes) or not payload:
        raise ValueError("Feed payload must be non-empty bytes")
    if not 0 < max_bytes <= MAX_FEED_BYTES or len(payload) > max_bytes:
        raise ValueError("Feed payload exceeds the configured size limit")
    if not 0 < max_entries <= MAX_FEED_ENTRIES:
        raise ValueError("Feed entry limit is outside the permitted range")
    prefix = payload[:4096].upper()
    if b"<!DOCTYPE" in prefix or b"<!ENTITY" in prefix:
        raise ValueError("Feed documents with DTD or entity declarations are rejected")

    try:
        root = ElementTree.fromstring(payload)
    except ElementTree.ParseError as exc:
        raise ValueError("Feed payload is not valid XML") from exc

    root_name = _local_name(root.tag)
    if root_name == "rss":
        container = next(
            (child for child in root if _local_name(child.tag) == "channel"),
            None,
        )
        if container is None:
            raise ValueError("RSS feed has no channel")
        entries = [child for child in container if _local_name(child.tag) == "item"]
        atom = False
    elif root_name == "feed":
        container = root
        entries = [child for child in root if _local_name(child.tag) == "entry"]
        atom = True
    else:
        raise ValueError("Only RSS 2.0 and Atom feeds are supported")

    articles: list[NewsArticle] = []
    skipped = max(0, len(entries) - max_entries)
    seen_ids: set[str] = set()
    for entry in entries[:max_entries]:
        try:
            title = _child_text(entry, "title")
            summary = _child_text(entry, "description" if not atom else "summary")
            article_url = _atom_link(entry) if atom else _child_text(entry, "link")
            article_id = _child_text(entry, "guid") if not atom else _child_text(entry, "id")
            article_url = _validate_http_url(article_url)
            article_id = article_id or article_url
            published_text = (
                _child_text(entry, "published") or _child_text(entry, "updated")
                if atom
                else _child_text(entry, "pubdate")
            )
            published_at = _parse_timestamp(published_text)
            if not title or len(title) > MAX_TITLE_LENGTH:
                raise ValueError("Feed title is missing or too long")
            if published_at > observed_at:
                raise ValueError("Feed entry is dated after its observation time")
            if article_id in seen_ids:
                raise ValueError("Duplicate article identity")
            seen_ids.add(article_id)
            articles.append(
                NewsArticle(
                    article_id=article_id,
                    publisher=publisher.strip(),
                    title=title,
                    url=article_url,
                    published_at=published_at,
                    observed_at=observed_at,
                    summary=summary[:MAX_SUMMARY_LENGTH],
                )
            )
        except (ValueError, TypeError, OverflowError):
            skipped += 1

    return ParsedNewsFeed(
        publisher=publisher.strip(),
        observed_at=observed_at,
        articles=tuple(articles),
        skipped_entries=skipped,
    )
