"""Configuration for CryptoSentinel analyzer."""

# Tracked cryptocurrencies: CoinGecko ID -> ticker symbol
COINS = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "binancecoin": "BNB",
    "ripple": "XRP",
    "cardano": "ADA",
    "dogecoin": "DOGE",
    "shiba-inu": "SHIB",
    "avalanche-2": "AVAX",
    "chainlink": "LINK",
}

# CoinGecko public API (no key required, rate-limited)
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"

# Recommendation thresholds
LONG_THRESHOLDS = {
    "change_24h_min": 2.0,       # % minimum 24h gain
    "change_7d_min": 5.0,        # % minimum 7d gain
    "sentiment_min": 60,          # minimum positive sentiment score (0-100)
    "rsi_max": 70,                # RSI must be below this (not overbought)
}

SHORT_THRESHOLDS = {
    "change_24h_max": -2.0,      # % maximum 24h loss
    "change_7d_max": -5.0,       # % maximum 7d loss
    "sentiment_max": 40,          # sentiment must be below this
    "rsi_min": 70,                # RSI must be above this (overbought)
}

# Risk management defaults
RISK_DEFAULTS = {
    "sl_pct_long": 7.0,          # default stop loss % below entry for LONG
    "sl_pct_short": 7.0,         # default stop loss % above entry for SHORT
    "tp_pct_long": 15.0,         # default take profit % above entry for LONG
    "tp_pct_short": 15.0,        # default take profit % below entry for SHORT
    "atr_multiplier_sl": 2.0,    # ATR multiplier for stop loss
    "atr_multiplier_tp": 3.0,    # ATR multiplier for take profit
}

# Automation
RUN_INTERVAL_MINUTES = 60
HISTORY_FILE = "crypto_sentinel/data/analysis_history.json"
DASHBOARD_OUTPUT = "crypto_sentinel/output/dashboard.html"
CHART_OUTPUT = "crypto_sentinel/output/market_chart.png"

# Alert threshold
ALERT_CHANGE_THRESHOLD = 10.0    # % change triggers alert

CURRENCY = "usd"
