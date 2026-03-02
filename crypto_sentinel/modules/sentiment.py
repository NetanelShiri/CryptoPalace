"""Sentiment analysis module - aggregates market sentiment from multiple sources."""

import logging
import requests

logger = logging.getLogger(__name__)


def fetch_fear_greed_index() -> dict:
    """Fetch the Crypto Fear & Greed Index (alternative.me).

    Returns dict: {value: int 0-100, classification: str, timestamp: str}
    """
    try:
        resp = requests.get(
            "https://api.alternative.me/fng/?limit=1", timeout=15
        )
        resp.raise_for_status()
        data = resp.json().get("data", [{}])[0]
        return {
            "value": int(data.get("value", 50)),
            "classification": data.get("value_classification", "Neutral"),
            "timestamp": data.get("timestamp", ""),
        }
    except Exception as e:
        logger.warning("Fear & Greed Index unavailable: %s", e)
        return {"value": 50, "classification": "Neutral", "timestamp": ""}


def compute_volume_sentiment(
    volume_24h: float, avg_volume: float | None
) -> str:
    """Classify volume relative to average: high / normal / low."""
    if avg_volume is None or avg_volume == 0:
        return "unknown"
    ratio = volume_24h / avg_volume
    if ratio > 1.5:
        return "high"
    if ratio < 0.5:
        return "low"
    return "normal"


def compute_price_momentum_sentiment(
    change_24h: float, change_7d: float
) -> int:
    """Derive a sentiment score (0-100) from price momentum.

    Combines 24h and 7d changes into a normalized score.
    """
    # Weight: 40% from 24h, 60% from 7d
    raw = change_24h * 0.4 + change_7d * 0.6
    # Map roughly: -20% -> 0, 0% -> 50, +20% -> 100
    score = 50 + raw * 2.5
    return max(0, min(100, int(round(score))))


def aggregate_sentiment(
    fear_greed: int,
    price_momentum_score: int,
    volume_label: str,
    macd_trend: str | None = None,
    rsi: float | None = None,
) -> dict:
    """Produce a composite sentiment score and label.

    Weights:
        - Fear & Greed Index: 30%
        - Price momentum: 35%
        - Volume signal: 15%
        - Technical trend (MACD + RSI): 20%

    Returns dict: {score: int, label: str}
    """
    volume_score = {"high": 70, "normal": 50, "low": 30, "unknown": 50}.get(
        volume_label, 50
    )

    tech_score = 50
    if macd_trend == "bullish":
        tech_score += 15
    elif macd_trend == "bearish":
        tech_score -= 15
    if rsi is not None:
        if rsi < 30:
            tech_score += 10  # oversold -> bullish signal
        elif rsi > 70:
            tech_score -= 10  # overbought -> bearish signal

    composite = (
        fear_greed * 0.30
        + price_momentum_score * 0.35
        + volume_score * 0.15
        + tech_score * 0.20
    )
    score = max(0, min(100, int(round(composite))))

    if score >= 70:
        label = "Very Positive"
    elif score >= 60:
        label = "Positive"
    elif score >= 40:
        label = "Neutral"
    elif score >= 25:
        label = "Negative"
    else:
        label = "Very Negative"

    return {"score": score, "label": label}
