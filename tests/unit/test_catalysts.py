from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.catalysts import MarketCatalyst, assess_catalysts


def catalyst(
    *,
    event_id: str = "report-1",
    event_key: str = "bitcoin-security-warning",
    publisher: str = "publisher-a",
    published_at: datetime | None = None,
    observed_at: datetime | None = None,
    direction: str = "BEARISH",
    severity: float = 0.9,
    btc_relevance: float = 1.0,
    source_reliability: float = 0.9,
    verification: str = "VERIFIED",
) -> MarketCatalyst:
    published = published_at or datetime(2026, 12, 1, tzinfo=UTC)
    return MarketCatalyst(
        event_id=event_id,
        event_key=event_key,
        publisher=publisher,
        source_url=f"https://example.test/{event_id}",
        published_at=published,
        observed_at=observed_at or published + timedelta(minutes=1),
        direction=direction,  # type: ignore[arg-type]
        severity=severity,
        btc_relevance=btc_relevance,
        source_reliability=source_reliability,
        verification=verification,  # type: ignore[arg-type]
        summary="A material security development affecting Bitcoin.",
    )


def test_verified_material_bearish_catalyst_produces_bearish_bias() -> None:
    as_of = datetime(2026, 12, 1, 1, tzinfo=UTC)
    result = assess_catalysts((catalyst(),), as_of=as_of)

    assert result.bias == "BEARISH"
    assert result.impact_score < 0
    assert result.confidence > 0
    assert result.event_count == 1


def test_future_information_is_excluded_until_published_and_observed() -> None:
    as_of = datetime(2026, 12, 1, tzinfo=UTC)
    future = catalyst(
        published_at=as_of + timedelta(seconds=1),
        observed_at=as_of + timedelta(minutes=1),
    )

    result = assess_catalysts((future,), as_of=as_of)

    assert result.bias == "NEUTRAL"
    assert result.event_count == 0
    assert result.confidence == 0


def test_repeated_reports_from_same_publisher_do_not_inflate_event_count() -> None:
    as_of = datetime(2026, 12, 1, 1, tzinfo=UTC)
    first = catalyst()
    repeat = catalyst(
        event_id="report-2",
        published_at=first.published_at + timedelta(minutes=2),
        publisher="PUBLISHER-A",
    )

    result = assess_catalysts((first, repeat), as_of=as_of)

    assert result.event_count == 1
    assert result.independent_publishers == 1


def test_independent_publishers_corroborate_one_event() -> None:
    as_of = datetime(2026, 12, 1, 1, tzinfo=UTC)
    first = catalyst()
    second = catalyst(event_id="report-2", publisher="publisher-b")

    result = assess_catalysts((first, second), as_of=as_of)

    assert result.event_count == 1
    assert result.independent_publishers == 2
    assert result.bias == "BEARISH"


def test_conflicting_material_catalysts_are_not_collapsed_into_one_direction() -> None:
    as_of = datetime(2026, 12, 1, 1, tzinfo=UTC)
    bearish = catalyst()
    bullish = catalyst(
        event_id="report-2",
        event_key="bitcoin-security-upgrade",
        publisher="publisher-b",
        direction="BULLISH",
    )

    result = assess_catalysts((bearish, bullish), as_of=as_of)

    assert result.bias == "CONFLICTED"
    assert result.confidence < 1


def test_unverified_and_false_reports_are_discounted() -> None:
    as_of = datetime(2026, 12, 1, 1, tzinfo=UTC)
    unverified = catalyst(verification="UNVERIFIED")
    false_report = catalyst(
        event_id="report-2",
        event_key="false-claim",
        verification="FALSE",
    )

    result = assess_catalysts((unverified, false_report), as_of=as_of)

    assert result.bias == "BEARISH"
    assert result.event_count == 2
    assert len(result.rationale) == 1


def test_invalid_timestamps_and_non_finite_scores_fail_closed() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        catalyst(published_at=datetime(2026, 12, 1)).validate()
    with pytest.raises(ValueError, match="between zero and one"):
        catalyst(severity=float("nan")).validate()
    with pytest.raises(ValueError, match="observed before publication"):
        catalyst(
            published_at=datetime(2026, 12, 1, tzinfo=UTC),
            observed_at=datetime(2026, 11, 30, tzinfo=UTC),
        ).validate()


def test_duplicate_event_ids_and_naive_assessment_time_are_rejected() -> None:
    event = catalyst()
    as_of = datetime(2026, 12, 1, 1, tzinfo=UTC)

    with pytest.raises(ValueError, match="Duplicate catalyst event_id"):
        assess_catalysts((event, event), as_of=as_of)
    with pytest.raises(ValueError, match="timezone-aware"):
        assess_catalysts((), as_of=datetime(2026, 12, 1))
