"""Unit tests for recommendation engine."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crypto_sentinel.modules.recommender import generate_recommendation


def test_strong_long_signal():
    rec = generate_recommendation(
        change_24h=5.0,
        change_7d=10.0,
        sentiment_score=75,
        rsi=55.0,
        macd_trend="bullish",
        volume_label="high",
    )
    assert rec["recommendation"] == "LONG"
    assert rec["confidence"] > 50


def test_strong_short_signal():
    rec = generate_recommendation(
        change_24h=-5.0,
        change_7d=-10.0,
        sentiment_score=25,
        rsi=80.0,
        macd_trend="bearish",
        volume_label="high",
    )
    assert rec["recommendation"] == "SHORT"
    assert rec["confidence"] > 50


def test_neutral_mixed_signals():
    rec = generate_recommendation(
        change_24h=1.0,
        change_7d=-1.0,
        sentiment_score=50,
        rsi=50.0,
        macd_trend=None,
        volume_label="normal",
    )
    assert rec["recommendation"] == "NEUTRAL"


def test_reasons_provided():
    rec = generate_recommendation(
        change_24h=3.0,
        change_7d=6.0,
        sentiment_score=65,
        rsi=45.0,
        macd_trend="bullish",
        volume_label="normal",
    )
    assert len(rec["reasons"]) > 0


def test_oversold_rsi_gives_long_signal():
    rec = generate_recommendation(
        change_24h=3.0,
        change_7d=6.0,
        sentiment_score=65,
        rsi=25.0,
        macd_trend="bullish",
        volume_label="normal",
    )
    assert rec["recommendation"] == "LONG"
    assert any("oversold" in r.lower() for r in rec["reasons"])


if __name__ == "__main__":
    tests = [
        test_strong_long_signal,
        test_strong_short_signal,
        test_neutral_mixed_signals,
        test_reasons_provided,
        test_oversold_rsi_gives_long_signal,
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
