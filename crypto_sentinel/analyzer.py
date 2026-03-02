"""Main CryptoSentinel analyzer - orchestrates all modules."""

import json
import logging
import os
from datetime import datetime, timezone

from crypto_sentinel.config import (
    ALERT_CHANGE_THRESHOLD,
    COINS,
    HISTORY_FILE,
)
from crypto_sentinel.modules.chart_generator import generate_market_chart
from crypto_sentinel.modules.data_fetcher import (
    fetch_global_data,
    fetch_market_data,
    fetch_ohlc,
)
from crypto_sentinel.modules.recommender import generate_recommendation
from crypto_sentinel.modules.risk_manager import calculate_sl_tp
from crypto_sentinel.modules.sentiment import (
    aggregate_sentiment,
    compute_price_momentum_sentiment,
    compute_volume_sentiment,
    fetch_fear_greed_index,
)
from crypto_sentinel.modules.technical_analysis import (
    compute_atr,
    compute_fibonacci_levels,
    compute_macd,
    compute_rsi,
    compute_sma,
    compute_support_resistance,
)

logger = logging.getLogger(__name__)


class CryptoSentinelAnalyzer:
    """Core analyzer that coordinates data collection, analysis, and output."""

    def __init__(self, coins: dict[str, str] | None = None):
        self.coins = coins or COINS
        self.results: list[dict] = []
        self.alerts: list[str] = []
        self.global_data: dict = {}
        self.fear_greed: dict = {}
        self.run_timestamp: str = ""

    def run_full_analysis(self) -> list[dict]:
        """Execute the complete analysis pipeline."""
        self.run_timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        logger.info("=" * 60)
        logger.info("CryptoSentinel Analysis - %s", self.run_timestamp)
        logger.info("=" * 60)

        # Step 1: Collect global data and Fear & Greed Index
        self._collect_global_data()

        # Step 2: Fetch market data for all coins
        market_data = self._collect_market_data()
        if not market_data:
            logger.error("Failed to fetch market data. Aborting.")
            return []

        # Step 3: Analyze each coin
        self.results = []
        self.alerts = []
        for coin_data in market_data:
            result = self._analyze_coin(coin_data)
            self.results.append(result)
            self._check_alerts(result)

        # Step 4: Generate chart
        try:
            chart_path = generate_market_chart(self.results)
            logger.info("Market chart generated: %s", chart_path)
        except Exception as e:
            logger.warning("Chart generation failed: %s", e)

        # Step 5: Save to history
        self._save_history()

        return self.results

    def _collect_global_data(self):
        """Fetch global market data and Fear & Greed Index."""
        try:
            self.global_data = fetch_global_data()
            logger.info(
                "Global market cap: $%s",
                f"{self.global_data.get('total_market_cap', {}).get('usd', 0):,.0f}",
            )
        except Exception as e:
            logger.warning("Global data unavailable: %s", e)
            self.global_data = {}

        try:
            self.fear_greed = fetch_fear_greed_index()
            logger.info(
                "Fear & Greed Index: %d (%s)",
                self.fear_greed.get("value", 50),
                self.fear_greed.get("classification", "N/A"),
            )
        except Exception as e:
            logger.warning("Fear & Greed unavailable: %s", e)
            self.fear_greed = {"value": 50, "classification": "Neutral"}

    def _collect_market_data(self) -> list[dict]:
        """Fetch market data for tracked coins."""
        try:
            return fetch_market_data(list(self.coins.keys()))
        except Exception as e:
            logger.error("Market data fetch failed: %s", e)
            return []

    def _analyze_coin(self, coin_data: dict) -> dict:
        """Perform full analysis on a single coin."""
        coin_id = coin_data["id"]
        symbol = coin_data.get("symbol", "").upper()
        name = coin_data.get("name", coin_id)
        current_price = coin_data.get("current_price", 0)
        change_24h = coin_data.get("price_change_percentage_24h_in_currency") or coin_data.get("price_change_percentage_24h")
        change_7d = coin_data.get("price_change_percentage_7d_in_currency")
        change_30d = coin_data.get("price_change_percentage_30d_in_currency")
        change_1h = coin_data.get("price_change_percentage_1h_in_currency")
        volume_24h = coin_data.get("total_volume", 0)
        market_cap = coin_data.get("market_cap", 0)
        high_24h = coin_data.get("high_24h", 0)
        low_24h = coin_data.get("low_24h", 0)

        logger.info("Analyzing %s (%s) @ $%s...", name, symbol, f"{current_price:,.2f}")

        # Technical analysis from OHLC data
        rsi = None
        macd_data = None
        atr = None
        support = None
        resistance = None
        fib_levels = {}
        sma_50 = None
        sma_200 = None

        try:
            ohlc = fetch_ohlc(coin_id, days=30)
            if ohlc and len(ohlc) > 15:
                closes = [c[4] for c in ohlc]
                highs = [c[2] for c in ohlc]
                lows = [c[3] for c in ohlc]

                rsi = compute_rsi(closes)
                macd_data = compute_macd(closes)
                atr = compute_atr(highs, lows, closes)
                sr = compute_support_resistance(closes)
                support = sr["support"]
                resistance = sr["resistance"]

                if support is not None and resistance is not None:
                    fib_levels = compute_fibonacci_levels(resistance, support)

                sma_50 = compute_sma(closes, min(50, len(closes)))
                sma_200 = compute_sma(closes, min(200, len(closes)))
        except Exception as e:
            logger.warning("Technical analysis failed for %s: %s", symbol, e)

        # Sentiment analysis
        fear_greed_value = self.fear_greed.get("value", 50)
        momentum_score = compute_price_momentum_sentiment(
            change_24h or 0, change_7d or 0
        )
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

        # Risk management (SL / TP)
        risk = calculate_sl_tp(
            current_price=current_price,
            recommendation=rec["recommendation"],
            atr=atr,
            support=support,
            resistance=resistance,
            volatility_24h=change_24h,
        )

        return {
            "coin_id": coin_id,
            "symbol": symbol,
            "name": name,
            "current_price": current_price,
            "market_cap": market_cap,
            "volume_24h": volume_24h,
            "change_1h": change_1h,
            "change_24h": change_24h,
            "change_7d": change_7d,
            "change_30d": change_30d,
            "high_24h": high_24h,
            "low_24h": low_24h,
            "rsi": rsi,
            "macd": macd_data,
            "atr": atr,
            "sma_50": sma_50,
            "sma_200": sma_200,
            "support": support,
            "resistance": resistance,
            "fibonacci": fib_levels,
            "sentiment_score": sentiment["score"],
            "sentiment_label": sentiment["label"],
            "fear_greed": fear_greed_value,
            "recommendation": rec["recommendation"],
            "confidence": rec["confidence"],
            "reasons": rec["reasons"],
            "stop_loss": risk["stop_loss"],
            "take_profit": risk["take_profit"],
            "sl_pct": risk["sl_pct"],
            "tp_pct": risk["tp_pct"],
            "risk_method": risk["method"],
            "timestamp": self.run_timestamp,
        }

    def _check_alerts(self, result: dict):
        """Check if any alerts should be raised."""
        change = result.get("change_24h")
        if change is not None and abs(change) >= ALERT_CHANGE_THRESHOLD:
            direction = "UP" if change > 0 else "DOWN"
            alert = (
                f"ALERT: {result['symbol']} moved {direction} {abs(change):.1f}% "
                f"in 24h! Price: ${result['current_price']:,.2f}"
            )
            self.alerts.append(alert)
            logger.warning(alert)

    def _save_history(self):
        """Append current analysis to history file."""
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)

        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE) as f:
                    history = json.load(f)
            except (json.JSONDecodeError, IOError):
                history = []

        entry = {
            "timestamp": self.run_timestamp,
            "fear_greed": self.fear_greed,
            "results": self.results,
            "alerts": self.alerts,
        }
        history.append(entry)

        # Keep last 168 entries (1 week of hourly runs)
        history = history[-168:]

        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2, default=str)
        logger.info("History saved (%d entries).", len(history))

    def format_markdown_table(self) -> str:
        """Format results as a Markdown table."""
        if not self.results:
            return "No results available."

        lines = []
        lines.append(f"# CryptoSentinel Analysis Report")
        lines.append(f"**Timestamp:** {self.run_timestamp}")
        lines.append(f"**Fear & Greed Index:** {self.fear_greed.get('value', 'N/A')} ({self.fear_greed.get('classification', 'N/A')})")
        lines.append("")

        # Alerts section
        if self.alerts:
            lines.append("## Alerts")
            for alert in self.alerts:
                lines.append(f"- {alert}")
            lines.append("")

        # Main table
        lines.append("## Market Analysis")
        lines.append("")
        lines.append("| Coin | Price (USD) | 24h % | 7d % | Sentiment | RSI | Rec | SL | TP | Key Reason |")
        lines.append("|------|------------|-------|------|-----------|-----|-----|----|----|------------|")

        for r in self.results:
            price_str = f"${r['current_price']:,.2f}" if r['current_price'] >= 0.01 else f"${r['current_price']:.6f}"
            c24 = f"{r['change_24h']:+.1f}%" if r['change_24h'] is not None else "N/A"
            c7d = f"{r['change_7d']:+.1f}%" if r['change_7d'] is not None else "N/A"
            sent = f"{r['sentiment_score']}/100 ({r['sentiment_label']})"
            rsi_str = f"{r['rsi']:.1f}" if r['rsi'] is not None else "N/A"

            rec_emoji = {"LONG": "LONG", "SHORT": "SHORT", "NEUTRAL": "NEUTRAL"}
            rec_str = rec_emoji.get(r['recommendation'], r['recommendation'])

            if r['stop_loss'] is not None:
                sl_str = f"${r['stop_loss']:,.2f}" if r['stop_loss'] >= 0.01 else f"${r['stop_loss']:.6f}"
                sl_str += f" (-{r['sl_pct']:.1f}%)"
            else:
                sl_str = "N/A"

            if r['take_profit'] is not None:
                tp_str = f"${r['take_profit']:,.2f}" if r['take_profit'] >= 0.01 else f"${r['take_profit']:.6f}"
                tp_str += f" (+{r['tp_pct']:.1f}%)"
            else:
                tp_str = "N/A"

            reason = r['reasons'][0] if r['reasons'] else "N/A"

            lines.append(
                f"| **{r['symbol']}** | {price_str} | {c24} | {c7d} | {sent} | {rsi_str} | **{rec_str}** | {sl_str} | {tp_str} | {reason} |"
            )

        lines.append("")
        lines.append("## Detailed Analysis")
        lines.append("")
        for r in self.results:
            lines.append(f"### {r['symbol']} ({r['name']})")
            lines.append(f"- **Price:** ${r['current_price']:,.6f}")
            lines.append(f"- **Market Cap:** ${r['market_cap']:,.0f}")
            lines.append(f"- **24h Volume:** ${r['volume_24h']:,.0f}")
            lines.append(f"- **Changes:** 1h: {r['change_1h']:+.2f}% | 24h: {(r['change_24h'] or 0):+.2f}% | 7d: {(r['change_7d'] or 0):+.2f}% | 30d: {(r['change_30d'] or 0):+.2f}%")
            lines.append(f"- **RSI(14):** {r['rsi']:.1f}" if r['rsi'] else "- **RSI:** N/A")
            if r['macd']:
                lines.append(f"- **MACD:** {r['macd']['macd']:.6f} | Signal: {r['macd']['signal']:.6f} | Trend: {r['macd']['trend']}")
            if r['atr']:
                lines.append(f"- **ATR(14):** {r['atr']:.6f}")
            if r['sma_50']:
                lines.append(f"- **SMA:** 50-period: ${r['sma_50']:,.6f}" + (f" | 200-period: ${r['sma_200']:,.6f}" if r['sma_200'] else ""))
            lines.append(f"- **Support/Resistance:** ${r['support']:,.6f} / ${r['resistance']:,.6f}" if r['support'] else "")
            lines.append(f"- **Sentiment:** {r['sentiment_score']}/100 ({r['sentiment_label']})")
            lines.append(f"- **Recommendation:** **{r['recommendation']}** (confidence: {r['confidence']}%)")
            if r['stop_loss']:
                lines.append(f"- **Stop Loss:** ${r['stop_loss']:,.6f} (-{r['sl_pct']:.1f}%) | **Take Profit:** ${r['take_profit']:,.6f} (+{r['tp_pct']:.1f}%)")
                lines.append(f"- **Risk Method:** {r['risk_method']}")
            lines.append(f"- **All Reasons:** {'; '.join(r['reasons'])}")
            lines.append("")

        lines.append("---")
        lines.append("*This is not investment advice - DYOR (Do Your Own Research).*")
        lines.append(f"*Sources: CoinGecko API, Alternative.me Fear & Greed Index*")

        return "\n".join(lines)

    def format_compact_summary(self) -> str:
        """Format a compact one-line-per-coin summary for console output."""
        if not self.results:
            return "No results."

        lines = [
            f"CryptoSentinel | {self.run_timestamp} | F&G: {self.fear_greed.get('value', '?')}/100",
            "-" * 90,
        ]
        for r in self.results:
            price = f"${r['current_price']:>10,.2f}" if r['current_price'] >= 0.01 else f"${r['current_price']:>10.6f}"
            c24 = f"{(r['change_24h'] or 0):>+6.1f}%"
            c7d = f"{(r['change_7d'] or 0):>+6.1f}%"
            rec = f"{r['recommendation']:<7}"
            sent = f"S:{r['sentiment_score']:>3}"
            rsi_s = f"RSI:{r['rsi']:>5.1f}" if r['rsi'] else "RSI:  N/A"
            lines.append(f"  {r['symbol']:<6} {price}  24h:{c24}  7d:{c7d}  {sent}  {rsi_s}  -> {rec}")

        if self.alerts:
            lines.append("-" * 90)
            for a in self.alerts:
                lines.append(f"  !! {a}")

        lines.append("-" * 90)
        lines.append("  * Not investment advice - DYOR *")
        return "\n".join(lines)
