"""Unit tests for technical analysis module."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crypto_sentinel.modules.technical_analysis import (
    compute_atr,
    compute_ema,
    compute_fibonacci_levels,
    compute_macd,
    compute_rsi,
    compute_sma,
    compute_support_resistance,
)


def test_rsi_overbought():
    # Steadily rising prices -> high RSI
    prices = [100 + i * 2 for i in range(20)]
    rsi = compute_rsi(prices)
    assert rsi is not None
    assert rsi > 70, f"Expected overbought RSI, got {rsi}"


def test_rsi_oversold():
    # Steadily falling prices -> low RSI
    prices = [200 - i * 2 for i in range(20)]
    rsi = compute_rsi(prices)
    assert rsi is not None
    assert rsi < 30, f"Expected oversold RSI, got {rsi}"


def test_rsi_insufficient_data():
    prices = [100, 101, 102]
    assert compute_rsi(prices) is None


def test_sma():
    prices = [10, 20, 30, 40, 50]
    sma = compute_sma(prices, 3)
    assert sma is not None
    assert abs(sma - 40.0) < 0.01  # avg of last 3: (30+40+50)/3


def test_sma_insufficient():
    assert compute_sma([1, 2], 5) is None


def test_ema():
    prices = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    ema = compute_ema(prices, 5)
    assert ema is not None
    assert ema > 50  # EMA should be weighted toward recent higher prices


def test_macd():
    # Generate enough data for MACD (needs 26 + 9 = 35 points minimum)
    prices = [100 + i * 0.5 + (i % 5) for i in range(50)]
    macd = compute_macd(prices)
    assert macd is not None
    assert "macd" in macd
    assert "signal" in macd
    assert macd["trend"] in ("bullish", "bearish")


def test_macd_insufficient():
    assert compute_macd([1, 2, 3]) is None


def test_atr():
    highs = [110, 115, 112, 118, 120, 116, 122, 119, 125, 121,
             118, 124, 126, 120, 128, 130]
    lows = [100, 105, 102, 108, 110, 106, 112, 109, 115, 111,
            108, 114, 116, 110, 118, 120]
    closes = [105, 110, 107, 113, 115, 111, 117, 114, 120, 116,
              113, 119, 121, 115, 123, 125]
    atr = compute_atr(highs, lows, closes)
    assert atr is not None
    assert atr > 0


def test_atr_insufficient():
    assert compute_atr([100], [90], [95]) is None


def test_fibonacci():
    fib = compute_fibonacci_levels(high=100, low=50)
    assert fib["fib_0.0"] == 50.0
    assert fib["fib_1.0"] == 100.0
    assert abs(fib["fib_0.5"] - 75.0) < 0.01
    assert fib["fib_0.618"] > 75.0
    assert fib["fib_1.618"] > 100.0


def test_support_resistance():
    prices = [100, 95, 110, 88, 105, 92, 108, 90, 103, 97]
    sr = compute_support_resistance(prices)
    assert sr["support"] == 88
    assert sr["resistance"] == 110


def test_support_resistance_insufficient():
    sr = compute_support_resistance([100])
    assert sr["support"] is None


if __name__ == "__main__":
    tests = [
        test_rsi_overbought,
        test_rsi_oversold,
        test_rsi_insufficient_data,
        test_sma,
        test_sma_insufficient,
        test_ema,
        test_macd,
        test_macd_insufficient,
        test_atr,
        test_atr_insufficient,
        test_fibonacci,
        test_support_resistance,
        test_support_resistance_insufficient,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"  PASS: {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL: {test.__name__} - {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed out of {len(tests)}")
