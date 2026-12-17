from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from math import exp, isfinite
from typing import Literal

CatalystDirection = Literal["BULLISH", "BEARISH", "NEUTRAL"]
Verification = Literal["VERIFIED", "CORROBORATED", "UNVERIFIED", "DISPUTED", "FALSE"]
CatalystBias = Literal["BULLISH", "BEARISH", "NEUTRAL", "CONFLICTED"]


@dataclass(frozen=True, slots=True)
class MarketCatalyst:
    """A timestamped, source-attributed market event; not a raw headline."""

    event_id: str
    event_key: str
    publisher: str
    source_url: str
    published_at: datetime
    observed_at: datetime
    direction: CatalystDirection
    severity: float
    btc_relevance: float
    source_reliability: float
    verification: Verification
    summary: str

    def validate(self) -> None:
        if not self.event_id.strip() or not self.event_key.strip():
            raise ValueError("Catalyst identity must not be empty")
        if not self.publisher.strip() or not self.source_url.strip():
            raise ValueError("Catalyst source attribution is required")
        if not self.summary.strip():
            raise ValueError("Catalyst summary must not be empty")
        if self.direction not in ("BULLISH", "BEARISH", "NEUTRAL"):
            raise ValueError("Catalyst direction is invalid")
        if self.verification not in (
            "VERIFIED",
            "CORROBORATED",
            "UNVERIFIED",
            "DISPUTED",
            "FALSE",
        ):
            raise ValueError("Catalyst verification status is invalid")
        if self.published_at.tzinfo is None or self.observed_at.tzinfo is None:
            raise ValueError("Catalyst timestamps must be timezone-aware")
        if self.observed_at < self.published_at:
            raise ValueError("Catalyst cannot be observed before publication")
        for name, value in (
            ("severity", self.severity),
            ("BTC relevance", self.btc_relevance),
            ("source reliability", self.source_reliability),
        ):
            if not isfinite(value) or not 0.0 <= value <= 1.0:
                raise ValueError(f"Catalyst {name} must be between zero and one")


@dataclass(frozen=True, slots=True)
class CatalystAssessment:
    as_of: datetime
    bias: CatalystBias
    impact_score: float
    confidence: float
    event_count: int
    independent_publishers: int
    rationale: tuple[str, ...]


def assess_catalysts(
    events: tuple[MarketCatalyst, ...],
    *,
    as_of: datetime,
    half_life_minutes: float = 360.0,
    minimum_absolute_score: float = 0.08,
    conflict_ratio: float = 0.55,
) -> CatalystAssessment:
    """Aggregate only information available by as_of, deduplicating reports.

    Repeated articles from one publisher count once per event. Independent
    publishers can corroborate the same event without treating it as multiple
    separate market catalysts. Scores prioritise evidence; they are not a
    return forecast and do not infer facts from raw headlines.
    """
    if as_of.tzinfo is None:
        raise ValueError("Assessment timestamp must be timezone-aware")
    if not isfinite(half_life_minutes) or half_life_minutes <= 0:
        raise ValueError("Catalyst half-life must be finite and positive")
    if not isfinite(minimum_absolute_score) or not 0 <= minimum_absolute_score <= 1:
        raise ValueError("Minimum score must be between zero and one")
    if not isfinite(conflict_ratio) or not 0 <= conflict_ratio <= 1:
        raise ValueError("Conflict ratio must be between zero and one")

    reports: dict[tuple[str, str], MarketCatalyst] = {}
    seen_ids: set[str] = set()
    for event in events:
        event.validate()
        if event.event_id in seen_ids:
            raise ValueError("Duplicate catalyst event_id")
        seen_ids.add(event.event_id)
        if event.published_at > as_of or event.observed_at > as_of:
            continue
        key = (event.event_key, event.publisher.casefold().strip())
        current = reports.get(key)
        if current is None or (
            event.source_reliability * event.severity * event.btc_relevance
            > current.source_reliability * current.severity * current.btc_relevance
        ):
            reports[key] = event

    weighted_direction = 0.0
    total_weight = 0.0
    bullish_weight = 0.0
    bearish_weight = 0.0
    publishers: set[str] = set()
    event_keys: set[str] = set()
    rationale: list[str] = []

    verification_weight: dict[Verification, float] = {
        "VERIFIED": 1.0,
        "CORROBORATED": 0.8,
        "UNVERIFIED": 0.25,
        "DISPUTED": 0.1,
        "FALSE": 0.0,
    }
    for event in reports.values():
        event_keys.add(event.event_key)
        age_minutes = max(0.0, (as_of - event.published_at).total_seconds() / 60.0)
        decay = exp(-0.6931471805599453 * age_minutes / half_life_minutes)
        weight = (
            event.severity
            * event.btc_relevance
            * event.source_reliability
            * verification_weight[event.verification]
            * decay
        )
        if event.direction == "BULLISH":
            direction = 1.0
            bullish_weight += weight
        elif event.direction == "BEARISH":
            direction = -1.0
            bearish_weight += weight
        else:
            direction = 0.0
        weighted_direction += direction * weight
        total_weight += weight
        if weight > 0:
            publishers.add(event.publisher.casefold().strip())
            rationale.append(
                f"{event.direction} catalyst ({event.verification.lower()}): {event.summary}"
            )

    score = weighted_direction / total_weight if total_weight else 0.0
    opposition = min(bullish_weight, bearish_weight)
    dominant = max(bullish_weight, bearish_weight)
    is_conflicted = dominant > 0 and opposition / dominant >= conflict_ratio
    if is_conflicted:
        bias: CatalystBias = "CONFLICTED"
    elif score >= minimum_absolute_score:
        bias = "BULLISH"
    elif score <= -minimum_absolute_score:
        bias = "BEARISH"
    else:
        bias = "NEUTRAL"

    evidence_strength = min(1.0, total_weight)
    corroboration = min(1.0, len(publishers) / 3.0)
    confidence = evidence_strength * (0.65 + 0.35 * corroboration)
    if bias == "CONFLICTED":
        confidence *= 0.5

    return CatalystAssessment(
        as_of=as_of,
        bias=bias,
        impact_score=max(-1.0, min(1.0, score)),
        confidence=max(0.0, min(1.0, confidence)),
        event_count=len(event_keys),
        independent_publishers=len(publishers),
        rationale=tuple(rationale),
    )
