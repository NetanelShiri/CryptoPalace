#!/usr/bin/env python3
"""CryptoSentinel Demo - runs a full analysis cycle with sample data.

Use this when live API access is unavailable (e.g., offline, rate-limited).
Demonstrates all system capabilities: technical analysis, sentiment,
recommendations, risk management, charts, and dashboard generation.
"""

import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crypto_sentinel.analyzer import CryptoSentinelAnalyzer
from crypto_sentinel.config import COINS
from crypto_sentinel.dashboard import generate_dashboard
from crypto_sentinel.demo_data import SAMPLE_MARKET_DATA, generate_sample_ohlc
from crypto_sentinel.modules.chart_generator import generate_market_chart
from crypto_sentinel.modules.recommender import generate_recommendation
from crypto_sentinel.modules.risk_manager import calculate_sl_tp
from crypto_sentinel.modules.sentiment import (
    aggregate_sentiment,
    compute_price_momentum_sentiment,
    compute_volume_sentiment,
)
from crypto_sentinel.modules.technical_analysis import (
    compute_atr,
    compute_macd,
    compute_rsi,
    compute_sma,
    compute_support_resistance,
    compute_fibonacci_levels,
)

from datetime import datetime, timezone

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("demo")

# OHLC trend mapping per coin (positive = uptrend, negative = downtrend)
COIN_TRENDS = {
    "bitcoin": 0.003, "ethereum": -0.001, "solana": 0.005,
    "binancecoin": 0.001, "ripple": 0.004, "cardano": -0.003,
    "dogecoin": 0.006, "shiba-inu": -0.004, "avalanche-2": 0.002,
    "chainlink": 0.003,
}


def run_demo():
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    fear_greed_value = 58  # Demo value

    print("=" * 70)
    print("  CryptoSentinel v1.0 - DEMO MODE (sample data)")
    print(f"  Timestamp: {timestamp}")
    print(f"  Fear & Greed Index: {fear_greed_value}/100 (Neutral)")
    print("=" * 70)
    print()

    results = []
    alerts = []

    for coin_data in SAMPLE_MARKET_DATA:
        coin_id = coin_data["id"]
        symbol = coin_data["symbol"].upper()
        name = coin_data["name"]
        current_price = coin_data["current_price"]
        change_24h = coin_data.get("price_change_percentage_24h_in_currency", 0)
        change_7d = coin_data.get("price_change_percentage_7d_in_currency", 0)
        change_30d = coin_data.get("price_change_percentage_30d_in_currency", 0)
        change_1h = coin_data.get("price_change_percentage_1h_in_currency", 0)
        volume_24h = coin_data.get("total_volume", 0)
        market_cap = coin_data.get("market_cap", 0)
        high_24h = coin_data.get("high_24h", 0)
        low_24h = coin_data.get("low_24h", 0)

        logger.info("Analyzing %s (%s) @ $%s...", name, symbol, f"{current_price:,.2f}")

        # Generate synthetic OHLC for technical analysis
        trend = COIN_TRENDS.get(coin_id, 0.001)
        ohlc = generate_sample_ohlc(current_price, days=30, trend=trend)
        closes = [c[4] for c in ohlc]
        highs = [c[2] for c in ohlc]
        lows = [c[3] for c in ohlc]

        rsi = compute_rsi(closes)
        macd_data = compute_macd(closes)
        atr = compute_atr(highs, lows, closes)
        sr = compute_support_resistance(closes)
        support = sr["support"]
        resistance = sr["resistance"]
        fib_levels = {}
        if support is not None and resistance is not None:
            fib_levels = compute_fibonacci_levels(resistance, support)
        sma_50 = compute_sma(closes, min(50, len(closes)))
        sma_200 = compute_sma(closes, min(200, len(closes)))

        # Sentiment
        momentum_score = compute_price_momentum_sentiment(change_24h, change_7d)
        volume_label = compute_volume_sentiment(volume_24h, market_cap * 0.03 if market_cap else None)
        sentiment = aggregate_sentiment(
            fear_greed=fear_greed_value,
            price_momentum_score=momentum_score,
            volume_label=volume_label,
            macd_trend=macd_data["trend"] if macd_data else None,
            rsi=rsi,
        )

        # Recommendation
        rec = generate_recommendation(
            change_24h=change_24h,
            change_7d=change_7d,
            sentiment_score=sentiment["score"],
            rsi=rsi,
            macd_trend=macd_data["trend"] if macd_data else None,
            volume_label=volume_label,
        )

        # Risk management
        risk = calculate_sl_tp(
            current_price=current_price,
            recommendation=rec["recommendation"],
            atr=atr,
            support=support,
            resistance=resistance,
            volatility_24h=change_24h,
        )

        result = {
            "coin_id": coin_id, "symbol": symbol, "name": name,
            "current_price": current_price, "market_cap": market_cap,
            "volume_24h": volume_24h,
            "change_1h": change_1h, "change_24h": change_24h,
            "change_7d": change_7d, "change_30d": change_30d,
            "high_24h": high_24h, "low_24h": low_24h,
            "rsi": rsi, "macd": macd_data, "atr": atr,
            "sma_50": sma_50, "sma_200": sma_200,
            "support": support, "resistance": resistance,
            "fibonacci": fib_levels,
            "sentiment_score": sentiment["score"],
            "sentiment_label": sentiment["label"],
            "fear_greed": fear_greed_value,
            "recommendation": rec["recommendation"],
            "confidence": rec["confidence"],
            "reasons": rec["reasons"],
            "stop_loss": risk["stop_loss"], "take_profit": risk["take_profit"],
            "sl_pct": risk["sl_pct"], "tp_pct": risk["tp_pct"],
            "risk_method": risk["method"],
            "timestamp": timestamp,
        }
        results.append(result)

        # Alert check
        if abs(change_24h) >= 10:
            direction = "UP" if change_24h > 0 else "DOWN"
            alert = f"ALERT: {symbol} moved {direction} {abs(change_24h):.1f}% in 24h! Price: ${current_price:,.2f}"
            alerts.append(alert)

    # Generate chart
    try:
        chart_path = generate_market_chart(results)
        print(f"\nChart saved to: {chart_path}")
    except Exception as e:
        logger.warning("Chart generation failed: %s", e)

    # Generate dashboard
    try:
        fear_greed = {"value": fear_greed_value, "classification": "Neutral"}
        dash_path = generate_dashboard(results, fear_greed, alerts, timestamp)
        print(f"Dashboard saved to: {dash_path}")
    except Exception as e:
        logger.warning("Dashboard generation failed: %s", e)

    # Print compact summary
    print("\n" + "-" * 90)
    print(f"CryptoSentinel DEMO | {timestamp} | F&G: {fear_greed_value}/100")
    print("-" * 90)
    for r in results:
        price = f"${r['current_price']:>10,.2f}" if r['current_price'] >= 0.01 else f"${r['current_price']:>10.6f}"
        c24 = f"{r['change_24h']:>+6.1f}%"
        c7d = f"{r['change_7d']:>+6.1f}%"
        rec = f"{r['recommendation']:<7}"
        sent = f"S:{r['sentiment_score']:>3}"
        rsi_s = f"RSI:{r['rsi']:>5.1f}" if r['rsi'] else "RSI:  N/A"
        print(f"  {r['symbol']:<6} {price}  24h:{c24}  7d:{c7d}  {sent}  {rsi_s}  -> {rec}")
    print("-" * 90)

    # Full table
    print("\n" + "=" * 90)
    print("FULL ANALYSIS TABLE")
    print("=" * 90)
    header = f"{'Coin':<6} {'Price':>12} {'24h':>8} {'7d':>8} {'Sent':>5} {'RSI':>6} {'Rec':>8} {'SL':>14} {'TP':>14}"
    print(header)
    print("-" * len(header))
    for r in results:
        price = f"${r['current_price']:,.2f}" if r['current_price'] >= 0.01 else f"${r['current_price']:.6f}"
        c24 = f"{r['change_24h']:+.1f}%"
        c7d = f"{r['change_7d']:+.1f}%"
        sent = f"{r['sentiment_score']}"
        rsi_v = f"{r['rsi']:.1f}" if r['rsi'] else "N/A"
        sl = f"${r['stop_loss']:,.2f}" if r['stop_loss'] and r['stop_loss'] >= 0.01 else (f"${r['stop_loss']:.6f}" if r['stop_loss'] else "N/A")
        tp = f"${r['take_profit']:,.2f}" if r['take_profit'] and r['take_profit'] >= 0.01 else (f"${r['take_profit']:.6f}" if r['take_profit'] else "N/A")
        print(f"  {r['symbol']:<6} {price:>12} {c24:>8} {c7d:>8} {sent:>5} {rsi_v:>6} {r['recommendation']:>8} {sl:>14} {tp:>14}")

    print("\n" + "=" * 90)

    # Detailed reasons
    print("\nDETAILED REASONS:")
    for r in results:
        print(f"\n  {r['symbol']} ({r['recommendation']}, confidence: {r['confidence']}%):")
        for reason in r['reasons']:
            print(f"    - {reason}")
        if r['stop_loss']:
            print(f"    SL: ${r['stop_loss']:,.6f} (-{r['sl_pct']:.1f}%) | TP: ${r['take_profit']:,.6f} (+{r['tp_pct']:.1f}%)")
            print(f"    Method: {r['risk_method']}")

    if alerts:
        print("\n" + "!" * 60)
        for a in alerts:
            print(f"  {a}")
        print("!" * 60)

    print("\n* This is not investment advice - DYOR (Do Your Own Research) *")
    print(f"\nTotal coins analyzed: {len(results)}")
    longs = sum(1 for r in results if r['recommendation'] == 'LONG')
    shorts = sum(1 for r in results if r['recommendation'] == 'SHORT')
    neutrals = sum(1 for r in results if r['recommendation'] == 'NEUTRAL')
    print(f"LONG: {longs} | SHORT: {shorts} | NEUTRAL: {neutrals}")


if __name__ == "__main__":
    run_demo()
