"""Recommendation engine - combines all signals into LONG/SHORT/NEUTRAL."""

from crypto_sentinel.config import LONG_THRESHOLDS, SHORT_THRESHOLDS


def generate_recommendation(
    change_24h: float | None,
    change_7d: float | None,
    sentiment_score: int,
    rsi: float | None,
    macd_trend: str | None,
    volume_label: str,
) -> dict:
    """Generate a trading recommendation based on multi-factor analysis.

    Returns dict: {recommendation: str, confidence: int, reasons: list[str]}
    """
    long_signals = 0
    short_signals = 0
    reasons = []
    total_factors = 5

    # Factor 1: 24h price change
    if change_24h is not None:
        if change_24h >= LONG_THRESHOLDS["change_24h_min"]:
            long_signals += 1
            reasons.append(f"24h change +{change_24h:.1f}% (bullish)")
        elif change_24h <= SHORT_THRESHOLDS["change_24h_max"]:
            short_signals += 1
            reasons.append(f"24h change {change_24h:.1f}% (bearish)")
        else:
            reasons.append(f"24h change {change_24h:+.1f}% (mixed)")

    # Factor 2: 7d price change
    if change_7d is not None:
        if change_7d >= LONG_THRESHOLDS["change_7d_min"]:
            long_signals += 1
            reasons.append(f"7d change +{change_7d:.1f}% (bullish)")
        elif change_7d <= SHORT_THRESHOLDS["change_7d_max"]:
            short_signals += 1
            reasons.append(f"7d change {change_7d:.1f}% (bearish)")
        else:
            reasons.append(f"7d change {change_7d:+.1f}% (mixed)")

    # Factor 3: Sentiment
    if sentiment_score >= LONG_THRESHOLDS["sentiment_min"]:
        long_signals += 1
        reasons.append(f"Sentiment {sentiment_score}/100 (positive)")
    elif sentiment_score <= SHORT_THRESHOLDS["sentiment_max"]:
        short_signals += 1
        reasons.append(f"Sentiment {sentiment_score}/100 (negative)")
    else:
        reasons.append(f"Sentiment {sentiment_score}/100 (neutral)")

    # Factor 4: RSI
    if rsi is not None:
        if rsi < LONG_THRESHOLDS["rsi_max"] and rsi > 30:
            long_signals += 1
            reasons.append(f"RSI {rsi:.1f} (healthy range)")
        elif rsi >= SHORT_THRESHOLDS["rsi_min"]:
            short_signals += 1
            reasons.append(f"RSI {rsi:.1f} (overbought)")
        elif rsi <= 30:
            long_signals += 1
            reasons.append(f"RSI {rsi:.1f} (oversold - potential reversal)")
        else:
            reasons.append(f"RSI {rsi:.1f}")

    # Factor 5: MACD trend
    if macd_trend == "bullish":
        long_signals += 1
        reasons.append("MACD bullish crossover")
    elif macd_trend == "bearish":
        short_signals += 1
        reasons.append("MACD bearish crossover")
    else:
        reasons.append("MACD data insufficient")

    # Volume as a confirming factor (adds weight but not a signal by itself)
    if volume_label == "high":
        reasons.append("High volume confirms trend")
        if long_signals > short_signals:
            long_signals += 0.5
        elif short_signals > long_signals:
            short_signals += 0.5

    # Decision
    if long_signals >= 3 and long_signals > short_signals:
        recommendation = "LONG"
        confidence = min(95, int(long_signals / total_factors * 100))
    elif short_signals >= 3 and short_signals > long_signals:
        recommendation = "SHORT"
        confidence = min(95, int(short_signals / total_factors * 100))
    else:
        recommendation = "NEUTRAL"
        confidence = 50
        if long_signals == short_signals and long_signals > 0:
            reasons.append("Mixed signals - consolidation likely")
        elif long_signals > short_signals:
            reasons.append("Slight bullish lean but insufficient for LONG")
        elif short_signals > long_signals:
            reasons.append("Slight bearish lean but insufficient for SHORT")

    return {
        "recommendation": recommendation,
        "confidence": confidence,
        "reasons": reasons,
    }
