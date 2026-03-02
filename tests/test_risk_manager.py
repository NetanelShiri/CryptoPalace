"""Unit tests for risk manager module."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crypto_sentinel.modules.risk_manager import calculate_sl_tp


def test_long_with_atr():
    result = calculate_sl_tp(
        current_price=50000.0,
        recommendation="LONG",
        atr=1500.0,
        support=48000.0,
        resistance=55000.0,
        volatility_24h=3.0,
    )
    assert result["stop_loss"] is not None
    assert result["take_profit"] is not None
    assert result["stop_loss"] < 50000.0
    assert result["take_profit"] > 50000.0


def test_short_with_atr():
    result = calculate_sl_tp(
        current_price=50000.0,
        recommendation="SHORT",
        atr=1500.0,
        support=45000.0,
        resistance=52000.0,
        volatility_24h=-4.0,
    )
    assert result["stop_loss"] > 50000.0
    assert result["take_profit"] < 50000.0


def test_neutral_returns_none():
    result = calculate_sl_tp(
        current_price=50000.0,
        recommendation="NEUTRAL",
    )
    assert result["stop_loss"] is None
    assert result["take_profit"] is None


def test_percentage_fallback():
    result = calculate_sl_tp(
        current_price=100.0,
        recommendation="LONG",
        atr=None,
        volatility_24h=2.0,
    )
    assert result["stop_loss"] is not None
    assert result["stop_loss"] < 100.0
    assert "Percentage-based" in result["method"]


def test_high_volatility_widens_stops():
    narrow = calculate_sl_tp(
        current_price=100.0,
        recommendation="LONG",
        atr=5.0,
        volatility_24h=1.0,
    )
    wide = calculate_sl_tp(
        current_price=100.0,
        recommendation="LONG",
        atr=5.0,
        volatility_24h=15.0,
    )
    # Higher volatility should result in wider stop loss distance
    narrow_dist = 100.0 - narrow["stop_loss"]
    wide_dist = 100.0 - wide["stop_loss"]
    assert wide_dist >= narrow_dist


if __name__ == "__main__":
    tests = [
        test_long_with_atr,
        test_short_with_atr,
        test_neutral_returns_none,
        test_percentage_fallback,
        test_high_volatility_widens_stops,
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
