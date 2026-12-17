from datetime import UTC, datetime

import pytest

from nexus.infrastructure.news.feed_parser import parse_news_feed


OBSERVED = datetime(2026, 12, 1, 12, tzinfo=UTC)


def test_parses_rss_and_preserves_published_and_first_seen_timestamps() -> None:
    payload = b"""<?xml version="1.0"?>
    <rss version="2.0"><channel>
      <item>
        <title>Bitcoin protocol announcement</title>
        <link>https://example.test/article</link>
        <guid>article-1</guid>
        <pubDate>Tue, 01 Dec 2026 10:00:00 +0000</pubDate>
        <description>Official announcement.</description>
      </item>
    </channel></rss>"""

    result = parse_news_feed(
        payload,
        publisher="Example News",
        observed_at=OBSERVED,
    )

    assert result.publisher == "Example News"
    assert len(result.articles) == 1
    article = result.articles[0]
    assert article.article_id == "article-1"
    assert article.published_at == datetime(2026, 12, 1, 10, tzinfo=UTC)
    assert article.observed_at == OBSERVED
    assert article.url == "https://example.test/article"


def test_parses_atom_namespaces_and_alternate_link() -> None:
    payload = b"""<?xml version="1.0"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>tag:example.test,2026:article-2</id>
        <title>Exchange update</title>
        <link rel="self" href="https://example.test/api/2"/>
        <link rel="alternate" href="https://example.test/article-2"/>
        <updated>2026-12-01T11:00:00Z</updated>
        <summary>Exchange announcement.</summary>
      </entry>
    </feed>"""

    result = parse_news_feed(
        payload,
        publisher="Example Atom",
        observed_at=OBSERVED,
    )

    assert len(result.articles) == 1
    assert result.articles[0].url == "https://example.test/article-2"
    assert result.articles[0].published_at == datetime(2026, 12, 1, 11, tzinfo=UTC)


def test_future_dated_and_malformed_entries_are_skipped() -> None:
    payload = b"""<rss><channel>
      <item><title>Future</title><link>https://example.test/future</link>
        <pubDate>Wed, 02 Dec 2026 10:00:00 +0000</pubDate></item>
      <item><title>No date</title><link>https://example.test/no-date</link></item>
    </channel></rss>"""

    result = parse_news_feed(payload, publisher="Example", observed_at=OBSERVED)

    assert result.articles == ()
    assert result.skipped_entries == 2


def test_rejects_unsafe_urls_and_duplicate_article_ids() -> None:
    unsafe = b"""<rss><channel><item>
      <title>Unsafe</title><link>file:///etc/passwd</link>
      <guid>unsafe</guid><pubDate>Tue, 01 Dec 2026 10:00:00 +0000</pubDate>
    </item></channel></rss>"""
    duplicate = b"""<rss><channel>
      <item><title>One</title><link>https://example.test/1</link>
        <guid>same</guid><pubDate>Tue, 01 Dec 2026 10:00:00 +0000</pubDate></item>
      <item><title>Two</title><link>https://example.test/2</link>
        <guid>same</guid><pubDate>Tue, 01 Dec 2026 10:00:00 +0000</pubDate></item>
    </channel></rss>"""

    unsafe_result = parse_news_feed(unsafe, publisher="Example", observed_at=OBSERVED)
    duplicate_result = parse_news_feed(
        duplicate,
        publisher="Example",
        observed_at=OBSERVED,
    )

    assert unsafe_result.articles == ()
    assert unsafe_result.skipped_entries == 1
    assert len(duplicate_result.articles) == 1
    assert duplicate_result.skipped_entries == 1


def test_rejects_oversized_entity_and_invalid_feed_documents() -> None:
    with pytest.raises(ValueError, match="size limit"):
        parse_news_feed(
            b"<rss/>",
            publisher="Example",
            observed_at=OBSERVED,
            max_bytes=4,
        )
    with pytest.raises(ValueError, match="DTD or entity"):
        parse_news_feed(
            b"<!DOCTYPE rss [<!ENTITY x 'boom'>]><rss/>",
            publisher="Example",
            observed_at=OBSERVED,
        )
    with pytest.raises(ValueError, match="valid XML"):
        parse_news_feed(b"<rss>", publisher="Example", observed_at=OBSERVED)


def test_requires_timezone_aware_observation_time_and_bounded_limits() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        parse_news_feed(
            b"<rss/>",
            publisher="Example",
            observed_at=datetime(2026, 12, 1),
        )
    with pytest.raises(ValueError, match="entry limit"):
        parse_news_feed(
            b"<rss/>",
            publisher="Example",
            observed_at=OBSERVED,
            max_entries=201,
        )
