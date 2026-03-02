# CryptoSentinel - Real-time Cryptocurrency Analysis System

An advanced autonomous cryptocurrency analysis agent that gathers live data, computes technical indicators, analyzes sentiment, and provides LONG/SHORT/NEUTRAL recommendations with dynamic risk management.

## Features

- **Live Market Data**: Real-time prices, volumes, and market caps via CoinGecko API (no API key required)
- **Technical Analysis**: RSI, MACD, SMA, EMA, ATR, Fibonacci levels, support/resistance
- **Sentiment Analysis**: Composite score from Fear & Greed Index, price momentum, and volume
- **Smart Recommendations**: Multi-factor LONG/SHORT/NEUTRAL signals with confidence scores
- **Dynamic Risk Management**: ATR-based Stop Loss and Take Profit levels, adjusted for volatility
- **Visual Dashboard**: Interactive HTML dashboard with charts and detailed analysis cards
- **Automated Scheduling**: Configurable recurring analysis (default: every 60 minutes)
- **History Tracking**: JSON-based analysis history for trend comparison

## Tracked Cryptocurrencies

BTC, ETH, SOL, BNB, XRP, ADA, DOGE, SHIB, AVAX, LINK

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run single analysis
python main.py

# Run with scheduler (every 60 minutes)
python main.py --schedule

# Analyze specific coins
python main.py --coins BTC,ETH,SOL

# Custom interval and save report
python main.py --schedule --interval 30 --output report.md

# Verbose logging
python main.py -v
```

## Architecture

```
CryptoPalace/
├── main.py                          # Entry point / CLI
├── requirements.txt                 # Python dependencies
├── crypto_sentinel/
│   ├── __init__.py
│   ├── config.py                    # Configuration & thresholds
│   ├── analyzer.py                  # Main orchestrator
│   ├── dashboard.py                 # HTML dashboard generator
│   ├── scheduler.py                 # Recurring analysis scheduler
│   ├── modules/
│   │   ├── data_fetcher.py          # CoinGecko API client
│   │   ├── technical_analysis.py    # RSI, MACD, ATR, Fibonacci
│   │   ├── sentiment.py             # Sentiment aggregation
│   │   ├── recommender.py           # LONG/SHORT/NEUTRAL engine
│   │   ├── risk_manager.py          # Dynamic SL/TP calculator
│   │   └── chart_generator.py       # Matplotlib charts
│   ├── data/                        # Analysis history (JSON)
│   └── output/                      # Dashboard HTML & charts
└── tests/
    └── test_technical_analysis.py   # Unit tests
```

## Recommendation Logic

| Signal   | LONG Criteria                    | SHORT Criteria                    |
|----------|----------------------------------|-----------------------------------|
| 24h %    | > +2%                            | < -2%                             |
| 7d %     | > +5%                            | < -5%                             |
| Sentiment| > 60/100                         | < 40/100                          |
| RSI      | < 70 (not overbought)            | > 70 (overbought)                 |
| MACD     | Bullish crossover                | Bearish crossover                 |

A minimum of 3 out of 5 aligned signals triggers a recommendation.

## Risk Management

- **Stop Loss (SL)**: Calculated using ATR(14) with volatility adjustments, refined against support/resistance levels
- **Take Profit (TP)**: ATR-based targets adjusted for Fibonacci extensions and resistance levels
- **Dynamic Updates**: SL/TP recalculated on each analysis run based on latest market conditions

## Data Sources

- [CoinGecko API](https://www.coingecko.com/) - Market data (free, no key required)
- [Alternative.me](https://alternative.me/crypto/fear-and-greed-index/) - Fear & Greed Index

## Disclaimer

**This is not investment advice - DYOR (Do Your Own Research).** CryptoSentinel provides data-driven analysis for educational purposes only. Always conduct your own research before making any investment decisions.
