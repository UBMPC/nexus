# BTC Signal Engine — Quantitative Research and Acceptance Specification

**Status:** Required engineering specification; not evidence that the current signal engine meets these standards.  
**Scope:** Initial BTC perpetual intelligence workflow only.  
**Primary venue:** Hyperliquid BTC perpetual (`BTC`).  
**Fallback:** Binance USDⓈ-M BTCUSDC perpetual only, activated under the existing source-manager rules. Never BTCUSDT, spot, or silently blended venue data.

## 1. Core principle

A signal is a falsifiable, time-stamped hypothesis with explicit entry, invalidation, exit logic, provenance and uncertainty. It is not a promise or a prediction presented as certainty. The system must prefer NO TRADE to manufacturing an opportunity.

The current implementation's `quality_score` is a heuristic score. It is **not** a win probability, calibrated confidence, expected return or proof of an edge. Do not label it as such in the UI, API, logs or documentation.

## 2. Separate the pipeline into independently testable stages

1. **Data eligibility:** venue identity, instrument identity, timestamps, candle completeness, gaps, duplicate/out-of-order events, feed freshness, book validity and source continuity.
2. **Feature calculation:** deterministic, causal features computed only from information available at decision time. Preserve feature timestamps and source provenance.
3. **Regime classification:** trend, range, transition and high-volatility/unstable states, with an explicit UNKNOWN/INSUFFICIENT_DATA outcome. Regime boundaries must be tested for stability, not selected only because they fit one sample.
4. **Setup detection:** independently defined long/short setup families. Each setup must state the market hypothesis, required evidence, invalidation, holding horizon and conditions under which it is disabled.
5. **Trade construction:** executable entry assumptions, stop placement, targets, risk/reward after estimated fees, slippage and funding. Reject geometrically invalid or uneconomic trades.
6. **Risk veto:** independent of the signal score. Missing account configuration, stale data, excessive exposure, invalid sizing, or violated risk limits must veto entry.
7. **Lifecycle and outcome attribution:** immutable signal snapshot, status transitions, venue, feature values, model/strategy version, decision timestamp, subsequent price path, costs and final outcome.
8. **Evaluation and monitoring:** rolling and regime-conditioned performance, calibration, drift and data-quality monitoring. Degradation must reduce eligibility or disable a setup; it must not silently retrain itself.

## 3. Feature families (avoid double-counting correlated evidence)

Candidate families to research, not an instruction to add every indicator:

- Price/trend: returns and slopes over multiple horizons, EMA separation normalized by ATR, trend persistence.
- Momentum: RSI and rate-of-change; treat related oscillators as correlated evidence rather than independent votes.
- Volatility: ATR, realized volatility, volatility expansion/contraction and shock detection.
- Market structure: confirmed swing points, break/reclaim, range location, distance to structure normalized by volatility.
- Volume/flow: relative volume, aggressor-side trade flow and cumulative delta only when source data is reliable.
- Liquidity: spread, depth, depth imbalance and short-horizon book changes; account for spoofable/cancelled liquidity and snapshot sampling.
- Derivatives: funding, open interest, mark/oracle basis and liquidation metrics only when the exact venue/instrument semantics and timestamps are verified.
- Context: news/catalysts and cross-market context with source, publication time, ingestion time, relevance and confidence. Do not let unverified headlines directly create an entry.

Each feature must document its formula, units, input source, lookback, warm-up, missing-data behavior, update cadence and whether it uses completed or forming candles. No feature may use future information.

## 4. Mathematical and statistical standards

- Use causally correct indicator definitions and explicitly document variants (for example, Wilder RSI versus simple-window RSI).
- Normalize price-distance features by ATR or another justified volatility scale where appropriate.
- Do not treat multiple correlated indicators as independent confirmation.
- Keep heuristic evidence score separate from calibrated probability and expected value.
- Calibrate probabilities only on chronologically held-out predictions; report reliability diagrams/Brier score or log loss, sample counts and uncertainty intervals.
- Estimate expected value net of realistic fees, spread, slippage and funding. Model costs conservatively and test sensitivity to worse-than-baseline execution.
- Include uncertainty intervals and sample size. Small samples must remain explicitly inconclusive.
- Use block/bootstrap or other dependence-aware methods where appropriate; trades and candles are not independent observations.
- Avoid selecting thresholds on the final test set. Record all strategy/parameter versions and experiment decisions.

## 5. Backtest and validation protocol

- Build an event-driven, chronological simulator using the same signal, risk and lifecycle code paths as paper trading wherever possible.
- Enforce decision-time availability: completed candles only unless a separately specified intrabar model is used. Never fill at a price that was unknowable at the decision timestamp.
- Model maker/taker fees according to the assumed execution type, bid/ask spread, slippage, funding timestamps/payments and latency sensitivity. State every assumption.
- Resolve stop/target collisions conservatively using intrabar data where available; otherwise use an explicitly conservative rule.
- Use chronological train/validation/test partitions, walk-forward evaluation and a final untouched holdout. Purge/embargo overlapping label horizons where required.
- Include bull, bear, sideways, high-volatility, low-liquidity and transition regimes; test both long and short independently.
- Compare against simple baselines and a no-trade baseline. Report trade count, coverage, expectancy, profit factor, win rate, average win/loss, maximum drawdown, exposure/time-in-market, turnover, Sharpe/Sortino with caveats, and per-regime/per-setup breakdowns.
- Test robustness to parameter perturbations, delayed data, missing events, wider costs and venue failover. Reject fragile parameter peaks.
- Preserve reproducible datasets, data checksums/version, code commit, configuration and report for every run.

## 6. Minimum evidence before any strategy is described as having an edge

A setup cannot be called profitable or production-ready from a single backtest or win rate. Acceptance requires:

- No known look-ahead, leakage, survivorship or execution-model defects.
- Adequate out-of-sample trade count and precision for the claimed conclusion; report uncertainty rather than inventing a universal minimum.
- Positive net expectancy after conservative costs across the untouched test and walk-forward windows, not only in-sample.
- Drawdown and tail loss within explicit owner-approved risk limits.
- Results not dependent on one narrow date range, one market regime or one parameter value.
- Paper-trading forward results that are consistent with the research assumptions, with discrepancies explained.
- Independent adversarial review of code, mathematics, data and test methodology; resolve material findings and rerun affected tests.

No finite test guarantees future profitability. If evidence is weak, the correct output is “unvalidated” or “NO TRADE”, not a stronger confidence label.

## 7. Signal record and user-facing explanation

Every emitted signal should retain:
- Unique signal ID, instrument, venue, source status and exact decision timestamp.
- Strategy/model version and feature snapshot with feature timestamps.
- Setup family, direction, entry assumptions, stop, targets, expiry and explicit invalidation.
- Evidence for and against the setup, missing/weak evidence and regime.
- Heuristic score clearly named as such until calibrated.
- Risk decision, sizing inputs, veto reasons and account configuration version.
- Lifecycle transitions and final outcome, including costs and the evaluation horizon.

Do not overwrite the original signal snapshot when later data changes the market view. Emit a new version/signal and link it to the prior one.

## 8. Required tests

- Unit tests for indicator formulas, warm-up, flat/monotonic series, zero volume, missing book, NaN/inf, timestamp boundaries and incomplete resampling buckets.
- Property/invariant tests: no future data use; no signal on stale/invalid input; long/short symmetry where mathematically expected; stop/target ordering; finite values; deterministic output.
- Synthetic market paths: trend, range, breakout, failed breakout, volatility shock, gap, illiquid book and conflicting timeframe conditions.
- Regression tests for every discovered bug and every strategy version.
- Integration tests proving venue provenance survives ingestion, persistence, API, signal, risk and paper-trade lifecycle without cross-venue candle mixing.

## 9. Release gates

1. **Research-ready:** data and feature correctness tests pass; no claim of profitability.
2. **Backtest-validated:** walk-forward and untouched holdout reports satisfy documented criteria; still not live-trading authorization.
3. **Paper-forward validated:** sustained live data and simulated execution show acceptable agreement with research assumptions.
4. **Owner review:** Claude and Gemini receive the actual code, reproducible test/report package and explicit review questions. Their findings are triaged; material fixes are implemented and retested.
5. **Operational acceptance:** monitoring, persistence, failover/failback, recovery and end-to-end checks pass.
6. **Trading authorization:** separate explicit owner authorization is required. This specification does not authorize live orders or production trading.

## 10. Current known gaps

The current engine uses EMA/RSI threshold conjunctions and an arbitrary additive 0–100 score. It has not demonstrated calibrated probabilities, net expectancy, walk-forward performance or out-of-sample profitability. The current signal path also needs dedicated signal-specific tests; existing indicator tests cover only a narrow NO_TRADE range-extreme case. Treat current signals as experimental and non-actionable for real trading until the gates above are met.


### Indicator implementation update — 2026-12-10
The indicator layer now uses Wilder-smoothed RSI and ATR over the full available history, replacing simple trailing-window averages. Regression tests cover hand-calculated examples and RSI edge cases. This improves formula consistency but does not establish a trading edge; signal scoring, causal strategy evaluation, execution-cost modelling, walk-forward and untouched-holdout validation remain outstanding.


### Higher-timeframe aggregation integrity — 2026-12-10
Higher-timeframe candles are now emitted only when every expected UTC-aligned one-minute timestamp is present in the bucket. A bucket with the correct row count but shifted/misaligned timestamps is rejected, and non-positive resampling intervals raise an explicit error. This closes a data-integrity hole where row-count-only aggregation could accept a misaligned set of candles. Regression tests cover both cases. This is a data correctness safeguard, not evidence of predictive performance.

 
### Signal input validation and score semantics — 2026-12-10
Signal generation now rejects non-finite or out-of-domain feature values, invalid ATR/volatility, timezone-naive decision timestamps and support/resistance levels that do not bracket the reference price. Dedicated unit tests exercise both LONG and SHORT stop/target ordering and malformed/missing feature conditions. The UI explicitly identifies the additive score as an uncalibrated heuristic, not a win probability. This is input-safety and semantic clarity only; it does not establish signal quality or profitability.


### Heuristic score scale correction — 2026-12-10
The additive score's previous maximum could reach 105 despite being displayed on a 0–100 scale. Its baseline was adjusted so the defined maximum is exactly 100, and a regression test asserts the maximum-case score is 100 and the range remains bounded. This remains an uncalibrated evidence heuristic, not a probability or edge estimate. Commit: `d317a8bd2aff112e2a037359fd22ba289e9f153a`; regression test: `e3a8afd6326403929f85ee967122a8425ba45851`.

### Low-relative-volume entry veto — 2026-12-10
Directional LONG and SHORT setups now require relative volume of at least 0.8 (80% of the recent 20-candle baseline). Below that threshold the engine emits NO_TRADE with an explicit withholding rationale rather than merely attaching a warning to an otherwise active signal. A regression test covers an otherwise-aligned setup at 0.79. This is a provisional rule requiring later out-of-sample validation, not a proven profitability filter. Commits: `c02eb1f79882480f6d4e57335bbd2cd1acdda4a7`; test `9efdcca7be0c27a63b018244d05350d1e0956331`.

### Final signal-input guard and test additions — 2026-12-10
The signal validator now also rejects zero/negative EMA values across the 1m, 5m and 15m inputs. Dedicated tests cover that guard. Together with the previous low-relative-volume veto, directional setups now require at least 80% of baseline volume; weak-volume conditions return NO_TRADE instead of an active setup with a warning only. These remain provisional research filters and must be evaluated without holdout leakage. Commits: EMA guard `5eac41d1dd34d85fbb86a6e00c7d58706ed9be67`; test `fb7cab4893612506fbbe77f8dd71a52d24bda08b`.

## 9. Implemented evaluator boundary

The first causal single-signal evaluator is in `backend/nexus/domain/backtesting.py`. It is an intentionally narrow foundation, not the complete validation framework specified above.

Current behavior:
- Uses the first eligible candle strictly after the signal decision candle and enters at that candle's open; it does not fill at the signal's already-observed close.
- Rejects non-chronological, duplicate-time, naive-time and invalid OHLC candles.
- Limits evaluation to the signal expiry window.
- Uses stop-first resolution when stop and target_1 are both touched in one candle.
- Models one full exit at stop or target_1; if neither is reached, marks the trade at the last eligible candle close.
- Applies explicit round-trip fee, spread and slippage assumptions in basis points, plus a caller-supplied total funding-cost assumption (positive means paid by a long; short receives the opposite sign).

Known limitations that must remain visible in every report: this is not a portfolio simulator; it does not model partial fills, queue position, maker/taker selection, variable exchange fee tiers, candle-level spread, market impact, latency, liquidation, margin, leverage, position sizing or timestamped funding payments. Funding is currently an explicit total assumption, not reconstructed from historical funding events. No profitability inference is permitted from this evaluator alone.

Next implementation work: historical data adapter and reproducible dataset manifest; chronological strategy replay using the production feature/signal/risk path; portfolio constraints and exposure accounting; timestamped venue fee/funding schedules; slippage sensitivity; walk-forward partitions and untouched holdout; performance statistics with uncertainty and regime attribution.

## 10. Initial sequential-trade summary

The evaluator now includes `summarize_sequential_trades`, reporting sample count, wins/losses/breakeven, win rate, mean net return (expectancy) in basis points, profit factor and peak-to-trough drawdown on a sequential cumulative-basis-point curve. It rejects overlapping trades rather than pretending that a sequential trade list is portfolio accounting. Profit factor is reported as undefined (`None`) when there are no losses, rather than emitting infinity.

These descriptive statistics do not include confidence intervals, annualization, risk-free rate, capital/margin, exposure, leverage, concurrent positions, daily equity marking or regime attribution. They must not be presented as Sharpe/Sortino, portfolio drawdown or a complete strategy report.


## 11. Chronological replay foundation

Added `replay_signal_series` to apply a caller-supplied signal factory over an ordered candle series. At each decision point, the factory receives only the prefix ending at that decision candle; it cannot access later candles through the replay API. The returned signal's `based_on_candle_at` must equal that prefix's final timestamp. The replay evaluator then uses only later candles within signal expiry. A single active trade is enforced: new signal evaluation is suppressed until the prior simulated trade exits.

The factory is deliberately injected rather than silently substituting a different strategy implementation. Integration with the production feature-generation, market snapshot, signal generation and risk approval path remains outstanding. The caller must enforce warm-up and risk policy. This is a causal replay harness, not yet the production strategy backtest.

If the next candle opens beyond the target, the trade is skipped as a missed entry rather than recording an impossible fill. If the next open has already crossed either the stop or target, the setup is skipped as invalidated or missed before entry; no impossible opening fill is fabricated. Tests cover prefix-only history, decision timestamp matching, duplicate timestamps, missed target gaps and single-position lockout.


### Historical path continuity guard — 2026-12-10

The single-signal evaluator now fails closed when the eligible post-decision one-minute path is incomplete: the first eligible candle must immediately follow the decision candle, and each subsequent eligible candle must be exactly one minute later. A missing bar is not interpolated and cannot be silently treated as continuous exposure. Added regression tests for a missing first candle and an internal history gap. This is a data-integrity safeguard, not evidence of strategy performance. The replay still requires a production-path integration and historical venue-specific data with provenance; historical order-book imbalance is not reconstructed from OHLCV and must not be fabricated.


### Production-path replay and censoring rules — 2026-12-10
A new production replay runner composes the existing Wilder/EMA feature calculation, current signal generator and configured risk evaluator. It requires actual timestamped historical order-book observations from the same declared venue as the candle dataset. The runner selects the most recent book observation whose timestamp is not later than the completed decision candle and rejects observations older than the configured freshness ceiling. Cross-venue observations are rejected; no synthetic historical book imbalance is allowed. The result separates data coverage, NO_TRADE, risk rejection, risk approval, censored signals and completed trades.

Signal expiry is aligned to the one-minute decision-candle boundary. If neither stop nor target is reached before expiry, the simulation exits at the open of the expiry-boundary candle. If that candle is absent, the outcome is censored rather than falsely recorded as an expiry exit. Intrabar stop/target exit timestamps use the candle's close boundary as a conservative upper bound. These mechanics improve causal integrity but do not model tick-level fills, queue position, latency, partial fills, historical funding events, margin or market impact.


### Production replay accounting correction — 2026-12-11
Production replay now distinguishes actual strategy evaluations from candles suppressed while an earlier simulated position remains open. `decisions` counts only evaluations for which the signal engine is invoked; `suppressed_while_open` separately counts skipped decision opportunities during an open position. `entry_skipped` counts risk-approved signals that fail to produce a valid entry (for example, a gap through the stop/target before next-open entry). This prevents the decision denominator and execution funnel from obscuring skipped opportunities. Censored end-of-dataset signals remain separately counted. Regression coverage exercises risk-approved directional signals, sequential position suppression, stop-first exits and end-of-sample censoring.


### Historical book timestamp provenance — 2026-12-11
The production replay now carries each selected historical order-book observation's original local receipt timestamp into `MarketSnapshot.book_received_at`. The replay decision timestamp remains the completed-candle decision boundary. `MarketSnapshot.validate` therefore verifies the book observation was not received after the decision, and freshness is measured against the actual recorded observation time. Regression coverage checks a book observed two seconds before the decision boundary and confirms that this timestamp is preserved rather than replaced with the decision timestamp. The current replay still assumes decision at the candle boundary and next-candle-open execution; live processing latency and quote-level fills remain limitations to model before treating results as execution-realistic.


### Signal-generation latency guard — 2026-12-11
The single-signal evaluator now uses the signal's actual `generated_at` timestamp when selecting an executable candle. If analysis finishes after the next one-minute candle has already opened, that partially elapsed candle is excluded from entry and from stop/target evaluation; entry waits for the first candle whose open timestamp is at or after signal generation. `generated_at` must be timezone-aware and cannot precede the completed decision-candle boundary. Regression tests cover delayed generation, ignored pre-entry intrabar extremes, absence of a later executable candle, naive timestamps and generation before the decision boundary. The production historical replay still intentionally stamps decisions at the completed-candle boundary, so this change fixes the evaluator's causal contract but does not yet reconstruct real historical processing latency. Quote-level fills, spread dynamics and market impact remain outstanding.



## 12. Current portfolio replay status and execution-realism work remaining — 2026-12-13

The production-path replay now includes sequential portfolio accounting. Each completed trade is sized using current simulated equity, the actual candle-evaluator fill, the signal stop distance, the configured risk fraction and maximum-notional fraction. Realised net PnL is applied before the next risk approval. The API reports per-trade quantity, notional, risk amount, equity before/after and PnL, plus final equity, return, wins/losses and closed-trade peak-to-trough drawdown. The drawdown is explicitly **realised closed-trade drawdown only**; intratrade unrealised equity, margin, leverage and liquidation remain excluded.

The current execution-cost model still applies fixed caller-supplied per-side fees, round-trip spread, per-side slippage and a flat total funding assumption. It is useful for transparent sensitivity analysis, but it is not a reconstruction of historical venue costs. Do not describe current results as execution-realistic or exchange-account performance.

### Timestamped funding data requirements

Funding must be reconstructed from the exact instrument and venue history, not inferred from the current funding rate or a constant rate. The official venue interfaces currently documented for this system are:

- Hyperliquid: POST https://api.hyperliquid.xyz/info with type=fundingHistory, coin=BTC, and inclusive startTime/endTime millisecond bounds. Preserve each returned event timestamp and funding rate (and premium where supplied). Reference: https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals.
- Binance USDⓈ-M BTCUSDC perpetual: GET https://fapi.binance.com/fapi/v1/fundingRate with symbol=BTCUSDC, inclusive millisecond bounds and pagination respecting the endpoint's maximum page size. Preserve fundingTime, fundingRate, markPrice and rateType. Query /fapi/v1/fundingInfo as well; do not assume a fixed funding interval where the venue reports adjusted intervals. Reference: https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-m-futures/api/rest-api/market-data.

Store funding events with venue, canonical instrument, event timestamp, rate, the venue-correct reference price where available, raw-source provenance and retrieval timestamp. Reject duplicates, out-of-order records, non-finite values, mismatched venue/instrument and incomplete interval coverage. Funding applies only when the simulated position is open at the venue's funding event; define and test exact entry/exit boundary semantics. Use venue-specific payment bases:
- **Hyperliquid BTC perpetual:** the funding-history endpoint returns `coin`, `fundingRate`, `premium` and `time`, but does not return the event oracle price. Hyperliquid's funding documentation defines payment using position size × **oracle price** × funding rate; do not substitute mark price. The current `metaAndAssetCtxs` response includes `oraclePx`, but a current value is not a historical event price. Exact historical simulation therefore requires a separately verified, timestamp-matched historical oracle-price series with complete coverage, or an actual account funding ledger for that specific account; otherwise mark the event cashflow unavailable and do not claim exact funding-adjusted PnL.
- **Binance USDⓈ-M BTCUSDC perpetual:** `/fapi/v1/fundingRate` returns `fundingTime`, `fundingRate`, `markPrice` (the mark price associated with the funding charge) and `rateType`. For linear BTCUSDC, use the event mark price supplied with that record. Check `/fapi/v1/fundingInfo` for adjusted funding intervals/caps/floors; do not assume an invariant interval across history.
For both venues, with absolute base-asset quantity q, rate r, reference price P and side sign s (+1 long, -1 short), signed amount **paid by the position** is s × q × P × r; positive means payment, negative means receipt. Convert to return basis points against entry notional only after calculating the currency amount. Preserve negative funding correctly. Missing event rates, reference prices or schedule coverage must remain explicit data-quality failures; never silently substitute zero or the other venue's price basis.

Official references: [Hyperliquid perpetual info endpoint](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals), [Hyperliquid funding mechanics](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding), [Hyperliquid contract specifications](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications), [Binance USDⓈ-M funding history and funding info](https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-m-futures/api/rest-api/market-data).

### Quote-level execution requirements

The repository currently persists timestamped best bid/ask and top-five depth observations, but the replay still uses candle next-open fills and fixed spread/slippage assumptions. Before claiming quote-level execution realism:

1. Verify the actual quote persistence cadence and coverage by venue and time range; polling snapshots are not tick-level order-book history.
2. At entry and exit, select only same-venue observations available at or before the simulated order-arrival time, with a documented maximum age. Never use a future quote.
3. Apply side-correct executable prices (long entry at ask / long exit at bid; short entry at bid / short exit at ask), while distinguishing market, stop-trigger and target-limit assumptions.
4. If quote coverage is stale or absent, fail closed, censor the fill, or explicitly fall back to a conservative documented model; do not fabricate a quote.
5. Model processing/network latency, order arrival, spread widening, depth-based partial fills and market impact only when the underlying historical data supports them. Do not imply that top-five snapshot depth guarantees execution.
6. Keep venue datasets and funding/fee schedules isolated. Hyperliquid remains primary; Binance BTCUSDC perpetual remains fallback-only.

### Validation gates

- Add source-manifested funding-history fixtures and adapter tests for both venues, including pagination, inclusive bounds, duplicate events, missing coverage, negative rates and venue/instrument mismatch.
- Verify venue-specific funding cash-flow calculations for long and short positions, including exact funding-time entry/exit boundaries; Hyperliquid must use historical oracle price (not mark price), while Binance USDⓈ-M uses the event mark price returned with the funding record.
- Measure persisted quote cadence and stale-gap distributions before choosing any executable quote freshness threshold.
- Add deterministic quote-selection and side-correct fill tests, followed by sensitivity analysis for latency, depth and impact.
- Keep realised closed-trade drawdown distinct from intratrade mark-to-market drawdown, maintenance-margin breach and liquidation.
- Only after the above data and execution assumptions are validated, proceed to walk-forward and untouched holdout evaluation with a reproducible dataset manifest. No profitability claim before those gates.


### Causal quote execution primitive — 2026-12-13

Implemented `backend/nexus/domain/quote_execution.py` as a standalone, tested foundation:
- Select the latest same-venue quote timestamped at or before order arrival.
- Reject future-only, stale, cross-venue, naive-time and non-monotonic observations.
- Apply side-correct marketable top-of-book prices: LONG entry ask / exit bid; SHORT entry bid / exit ask.
- Tests cover causal selection, data-quality rejection and all four side/action combinations.

**Integration status (2026-12-18):** A separate `replay_production_quote_signal_series()` path now reuses actual indicator calculation, signal generation, risk approval, open-position suppression and sequential portfolio accounting while using causal same-venue quote execution. The original `replay_production_signal_series()` remains candle-next-open based as a comparison baseline. The new path is a sampled top-of-book research approximation, not exchange-execution realism: it does not establish queue position, fill capacity, partial fills, market impact, target-limit priority or liquidation. Latest CI must pass before this integration is considered verified. Actual quote cadence and stale-gap coverage still need measurement before defaults are operationally calibrated.


### Event-driven quote-path evaluator foundation — 2026-12-13
A standalone evaluator now exists in `backend/nexus/domain/quote_replay.py`. It uses simulated order-arrival latency, a causal same-venue entry quote, and subsequent quote observations to trigger stop/target exits from the executable side of the book. LONG entry/exit uses ask/bid; SHORT entry/exit uses bid/ask. If no trigger occurs, it marks at the latest fresh causal quote at expiry. Observed bid/ask already includes spread, so the evaluator rejects a separate non-zero spread cost; fees and adverse slippage remain explicit. Missing/stale/future/cross-venue data fails closed.

This evaluator is a standalone research component and is **not yet integrated** into `replay_production_signal_series` or the API. Existing production replay remains candle-based. It does not model queue position, partial fills, depth impact, maker/taker selection, liquidation or exact timestamped venue funding. CI verification is pending; do not describe this as a verified quote-level production backtest until all checks pass and integration is complete.

The configured latency is applied to both entry and exit. Stop/target trigger detection occurs on an observed quote; the exit fill uses the latest causal quote available at trigger time plus latency. An expiry exit is submitted at expiry and uses the latest quote available at expiry plus latency. This is a sampled top-of-book approximation, not queue-position or depth-guaranteed execution.

Historical quote retrieval is available through `MarketRepository.historical_execution_quotes()`. It loads one venue only, uses explicit `book_received_at`, applies timezone-aware start / exclusive-end bounds and a hard limit, validates chronological observations, and excludes legacy rows without explicit book timestamps. Stored bid/ask depth remains aggregate depth; it is not a guaranteed fill-size measure. This repository layer is not yet wired into production replay, which remains candle-based.

### Integrated quote-driven BTC replay path — 2026-12-18

`backend/nexus/domain/quote_production_replay.py` provides `replay_production_quote_signal_series()`, a separate research replay that:
- Builds signal snapshots from the latest fresh, causal quote at or before the completed one-minute decision boundary.
- Reuses production indicator calculation, signal generation, risk approval and open-position suppression.
- Evaluates risk-approved signals using causal same-venue quote fills, configured order latency, side-correct bid/ask, fees and adverse slippage.
- Accounts for sequential portfolio sizing and equity from actual simulated quote fills; missing/stale post-entry quote coverage is censored, not filled with synthetic prices.
- Rejects non-zero static funding-bps assumptions. Exact funding requires event-specific venue records and the correct timestamped price basis; Hyperliquid funding history without historical oracle price cannot be converted into exact cashflow.
- Leaves the original candle-based replay unchanged for side-by-side comparison.

This path is not a live-order path and is not yet a production execution claim. Quote observations are sampled snapshots, not full order-book event streams. Queue position, limit-order priority, partial fills, market impact, liquidation and intratrade mark-to-market drawdown remain outside the model. CI verification and quote-coverage measurement are still required before drawing strategy conclusions.


## 13. Timestamped news and market catalyst intelligence — 2026-12-18

Nexus BTC signals must incorporate more than chart and derivatives data. Relevant event classes include protocol/security developments, exchange and custody incidents, regulation, institutional flows, macroeconomic releases, central-bank policy, geopolitics and major technology breakthroughs. A catalyst may alter market expectations before the price chart fully reflects the event.

The first domain foundation is `backend/nexus/domain/catalysts.py`:
- Each structured event carries an event key, publisher and source URL, publication timestamp, first-observed timestamp, directional assessment, severity, BTC relevance, source reliability, verification status and summary.
- `assess_catalysts(..., as_of=...)` enforces point-in-time availability: no event published or observed after the decision timestamp can influence the assessment.
- Reports are deduplicated per event/publisher, while independent publishers corroborate one event. Verification state and source reliability affect weight; false reports contribute zero directional weight. A configurable exponential half-life reduces stale-event influence.
- Opposing material event evidence produces `CONFLICTED` rather than a forced long/short bias. The score and confidence are transparent heuristics only; they are not expected returns, calibrated probabilities or proof of causality.

### Required next stages

1. Add no-cost public-source adapters for primary announcements, official regulatory/macro calendars and reputable news/RSS sources. Persist original URL, publisher, publication time, first-seen time, retrieval time, raw evidence hash and normalized event identity. Monitor polling lag, failures, rate limits and source health.
2. Separate claims from facts. Verify important claims against primary sources and independent reporting; preserve corrections, retractions and disputed status. Never infer that an AI/cryptography headline means Bitcoin signatures have actually been broken without technical evidence.
3. Classify asset relevance, catalyst category, direction, severity, expected time horizon and uncertainty. Keep source reliability separate from claim verification and estimated market impact.
4. Backtest with point-in-time event availability, not today's corrected article text or hindsight labels. Measure event-to-market reaction windows, volatility, liquidity, derivatives and cross-market confirmation; account for duplicate syndication and delayed publication.
5. Only then fuse catalyst evidence with technical, order-book, derivatives, liquidity and macro features. A catalyst may raise risk, suspend entries or strengthen/oppose a setup, but must not bypass configured risk controls. If evidence is stale, unverified or conflicting, the system should lower confidence or return NO TRADE.

**Current status:** The domain assessment primitive and deterministic tests exist. News ingestion, extraction/verification, persistence, monitoring, historical event replay and integration into the production signal path remain unimplemented. This foundation alone must not be described as news-aware live signals. No paid provider or new service is authorized.


## 14. Public news feed ingestion boundary — 2026-12-18

Added a network-independent RSS 2.0 / Atom 1.0 parser at `backend/nexus/infrastructure/news/feed_parser.py`. It preserves publisher identity, article GUID/Atom ID (or URL fallback), title, HTTP(S) URL, publication timestamp and caller-supplied first-observed timestamp. It returns malformed/future/duplicate entry counts rather than inventing data. Payload size and entry count are bounded; DTD/entity declarations, malformed XML, unsafe URL schemes, credential-bearing URLs, missing publication times and timezone-naive timestamps are rejected or skipped as appropriate.

The parser intentionally does not fetch URLs. A future fetcher must use an explicit source allowlist, validate every redirect and final destination, enforce connect/read timeouts and response-size limits, apply rate limits and retry/backoff, record retrieval/first-seen times, and expose feed health/polling lag. Do not build a general arbitrary-URL fetch endpoint. Persist raw article provenance and corrections/retractions before deriving normalized catalysts. News classification and signal fusion remain separate, later stages; this parser alone does not make the BTC signal engine news-aware.
