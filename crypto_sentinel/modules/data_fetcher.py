"""Data fetching module - retrieves live crypto market data from CoinGecko."""

import time
import logging
import requests

from crypto_sentinel.config import COINGECKO_BASE_URL, CURRENCY

logger = logging.getLogger(__name__)

SESSION = requests.Session()
SESSION.headers.update({"Accept": "application/json"})

# Simple rate-limit: minimum seconds between requests
_last_request_time = 0.0
_MIN_INTERVAL = 1.5


def _rate_limited_get(url: str, params: dict | None = None) -> dict | list:
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < _MIN_INTERVAL:
        time.sleep(_MIN_INTERVAL - elapsed)

    resp = SESSION.get(url, params=params, timeout=30)
    _last_request_time = time.time()
    resp.raise_for_status()
    return resp.json()


def fetch_market_data(coin_ids: list[str]) -> list[dict]:
    """Fetch current market data for a list of CoinGecko coin IDs.

    Returns list of dicts with keys:
        id, symbol, name, current_price, market_cap, total_volume,
        price_change_percentage_24h, price_change_percentage_7d_in_currency,
        high_24h, low_24h, ath, atl, ...
    """
    ids_str = ",".join(coin_ids)
    url = f"{COINGECKO_BASE_URL}/coins/markets"
    params = {
        "vs_currency": CURRENCY,
        "ids": ids_str,
        "order": "market_cap_desc",
        "per_page": 50,
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "1h,24h,7d,30d",
    }
    logger.info("Fetching market data for %d coins...", len(coin_ids))
    data = _rate_limited_get(url, params)
    logger.info("Received market data for %d coins.", len(data))
    return data


def fetch_price_history(coin_id: str, days: int = 30) -> dict:
    """Fetch OHLC-like price history for technical analysis.

    Returns dict with 'prices' list of [timestamp_ms, price] pairs.
    """
    url = f"{COINGECKO_BASE_URL}/coins/{coin_id}/market_chart"
    params = {"vs_currency": CURRENCY, "days": days, "interval": "daily"}
    logger.info("Fetching %d-day price history for %s...", days, coin_id)
    return _rate_limited_get(url, params)


def fetch_ohlc(coin_id: str, days: int = 30) -> list[list]:
    """Fetch OHLC candle data. Returns list of [time, open, high, low, close]."""
    url = f"{COINGECKO_BASE_URL}/coins/{coin_id}/ohlc"
    params = {"vs_currency": CURRENCY, "days": days}
    logger.info("Fetching OHLC data for %s (%d days)...", coin_id, days)
    return _rate_limited_get(url, params)


def fetch_trending() -> list[dict]:
    """Fetch trending coins on CoinGecko."""
    url = f"{COINGECKO_BASE_URL}/search/trending"
    data = _rate_limited_get(url)
    return data.get("coins", [])


def fetch_global_data() -> dict:
    """Fetch global crypto market data (total market cap, volume, dominance)."""
    url = f"{COINGECKO_BASE_URL}/global"
    data = _rate_limited_get(url)
    return data.get("data", {})


def fetch_oil_price() -> dict | None:
    """Attempt to fetch crude oil price for energy-market correlation.

    Uses a free proxy. Returns None on failure.
    """
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": "crude-oil", "vs_currencies": "usd"}
        data = _rate_limited_get(url, params)
        if data:
            return data
    except Exception:
        logger.debug("Oil price fetch unavailable via CoinGecko; skipping.")
    return None
