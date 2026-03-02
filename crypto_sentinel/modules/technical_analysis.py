"""Technical analysis module - RSI, MA, MACD, ATR, Fibonacci levels."""

import numpy as np


def compute_rsi(prices: list[float], period: int = 14) -> float | None:
    """Compute Relative Strength Index from a price series.

    Returns RSI value (0-100) or None if insufficient data.
    """
    if len(prices) < period + 1:
        return None

    deltas = np.diff(prices[-(period + 1):])
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)

    avg_gain = np.mean(gains)
    avg_loss = np.mean(losses)

    if avg_loss == 0:
        return 100.0

    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 2)


def compute_sma(prices: list[float], period: int) -> float | None:
    """Compute Simple Moving Average."""
    if len(prices) < period:
        return None
    return round(np.mean(prices[-period:]), 6)


def compute_ema(prices: list[float], period: int) -> float | None:
    """Compute Exponential Moving Average."""
    if len(prices) < period:
        return None
    arr = np.array(prices, dtype=float)
    multiplier = 2.0 / (period + 1)
    ema = arr[0]
    for price in arr[1:]:
        ema = (price - ema) * multiplier + ema
    return round(ema, 6)


def compute_macd(
    prices: list[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> dict | None:
    """Compute MACD line, signal line, and histogram.

    Returns dict with keys: macd, signal, histogram, trend ('bullish'/'bearish').
    """
    if len(prices) < slow + signal:
        return None

    ema_fast = _ema_series(prices, fast)
    ema_slow = _ema_series(prices, slow)

    # Align lengths
    min_len = min(len(ema_fast), len(ema_slow))
    macd_line = [f - s for f, s in zip(ema_fast[-min_len:], ema_slow[-min_len:])]

    if len(macd_line) < signal:
        return None

    signal_line = _ema_series(macd_line, signal)
    min_len2 = min(len(macd_line), len(signal_line))
    histogram = macd_line[-1] - signal_line[-1]

    trend = "bullish" if macd_line[-1] > signal_line[-1] else "bearish"

    return {
        "macd": round(macd_line[-1], 6),
        "signal": round(signal_line[-1], 6),
        "histogram": round(histogram, 6),
        "trend": trend,
    }


def compute_atr(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    period: int = 14,
) -> float | None:
    """Compute Average True Range over given period.

    Used for dynamic stop-loss / take-profit calculation.
    """
    if len(highs) < period + 1:
        return None

    true_ranges = []
    for i in range(1, len(highs)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
        true_ranges.append(tr)

    if len(true_ranges) < period:
        return None

    return round(np.mean(true_ranges[-period:]), 6)


def compute_fibonacci_levels(high: float, low: float) -> dict[str, float]:
    """Compute Fibonacci retracement and extension levels."""
    diff = high - low
    return {
        "fib_0.0": round(low, 6),
        "fib_0.236": round(low + diff * 0.236, 6),
        "fib_0.382": round(low + diff * 0.382, 6),
        "fib_0.5": round(low + diff * 0.5, 6),
        "fib_0.618": round(low + diff * 0.618, 6),
        "fib_0.786": round(low + diff * 0.786, 6),
        "fib_1.0": round(high, 6),
        "fib_1.272": round(low + diff * 1.272, 6),
        "fib_1.618": round(low + diff * 1.618, 6),
    }


def compute_support_resistance(prices: list[float]) -> dict:
    """Estimate support/resistance from recent price history."""
    if len(prices) < 5:
        return {"support": None, "resistance": None}

    recent = prices[-30:] if len(prices) >= 30 else prices
    return {
        "support": round(min(recent), 6),
        "resistance": round(max(recent), 6),
    }


def _ema_series(data: list[float], period: int) -> list[float]:
    """Return full EMA series."""
    if len(data) < period:
        return []
    multiplier = 2.0 / (period + 1)
    ema_vals = [np.mean(data[:period])]
    for val in data[period:]:
        ema_vals.append((val - ema_vals[-1]) * multiplier + ema_vals[-1])
    return ema_vals
