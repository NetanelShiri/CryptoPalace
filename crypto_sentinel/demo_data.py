"""Demo/sample data for testing when live APIs are unavailable."""

from datetime import datetime, timezone

SAMPLE_MARKET_DATA = [
    {
        "id": "bitcoin", "symbol": "btc", "name": "Bitcoin",
        "current_price": 84367.42, "market_cap": 1673200000000,
        "total_volume": 38500000000,
        "price_change_percentage_1h_in_currency": 0.32,
        "price_change_percentage_24h": 2.85,
        "price_change_percentage_24h_in_currency": 2.85,
        "price_change_percentage_7d_in_currency": 5.67,
        "price_change_percentage_30d_in_currency": 8.12,
        "high_24h": 85200.00, "low_24h": 81500.00,
    },
    {
        "id": "ethereum", "symbol": "eth", "name": "Ethereum",
        "current_price": 2245.18, "market_cap": 270400000000,
        "total_volume": 15800000000,
        "price_change_percentage_1h_in_currency": -0.15,
        "price_change_percentage_24h": -1.42,
        "price_change_percentage_24h_in_currency": -1.42,
        "price_change_percentage_7d_in_currency": -3.21,
        "price_change_percentage_30d_in_currency": -5.80,
        "high_24h": 2310.00, "low_24h": 2210.00,
    },
    {
        "id": "solana", "symbol": "sol", "name": "Solana",
        "current_price": 140.55, "market_cap": 68200000000,
        "total_volume": 4200000000,
        "price_change_percentage_1h_in_currency": 1.05,
        "price_change_percentage_24h": 4.32,
        "price_change_percentage_24h_in_currency": 4.32,
        "price_change_percentage_7d_in_currency": 12.45,
        "price_change_percentage_30d_in_currency": 18.90,
        "high_24h": 143.20, "low_24h": 133.80,
    },
    {
        "id": "binancecoin", "symbol": "bnb", "name": "BNB",
        "current_price": 638.75, "market_cap": 93500000000,
        "total_volume": 1850000000,
        "price_change_percentage_1h_in_currency": 0.08,
        "price_change_percentage_24h": 0.65,
        "price_change_percentage_24h_in_currency": 0.65,
        "price_change_percentage_7d_in_currency": 1.80,
        "price_change_percentage_30d_in_currency": 3.20,
        "high_24h": 642.00, "low_24h": 630.00,
    },
    {
        "id": "ripple", "symbol": "xrp", "name": "XRP",
        "current_price": 2.38, "market_cap": 137800000000,
        "total_volume": 5600000000,
        "price_change_percentage_1h_in_currency": 0.55,
        "price_change_percentage_24h": 3.12,
        "price_change_percentage_24h_in_currency": 3.12,
        "price_change_percentage_7d_in_currency": 8.45,
        "price_change_percentage_30d_in_currency": 15.30,
        "high_24h": 2.42, "low_24h": 2.28,
    },
    {
        "id": "cardano", "symbol": "ada", "name": "Cardano",
        "current_price": 0.742, "market_cap": 26300000000,
        "total_volume": 890000000,
        "price_change_percentage_1h_in_currency": -0.42,
        "price_change_percentage_24h": -2.85,
        "price_change_percentage_24h_in_currency": -2.85,
        "price_change_percentage_7d_in_currency": -6.12,
        "price_change_percentage_30d_in_currency": -10.50,
        "high_24h": 0.775, "low_24h": 0.728,
    },
    {
        "id": "dogecoin", "symbol": "doge", "name": "Dogecoin",
        "current_price": 0.2085, "market_cap": 30800000000,
        "total_volume": 2100000000,
        "price_change_percentage_1h_in_currency": 0.78,
        "price_change_percentage_24h": 5.45,
        "price_change_percentage_24h_in_currency": 5.45,
        "price_change_percentage_7d_in_currency": 15.20,
        "price_change_percentage_30d_in_currency": 22.80,
        "high_24h": 0.2120, "low_24h": 0.1950,
    },
    {
        "id": "shiba-inu", "symbol": "shib", "name": "Shiba Inu",
        "current_price": 0.00001432, "market_cap": 8440000000,
        "total_volume": 620000000,
        "price_change_percentage_1h_in_currency": -0.65,
        "price_change_percentage_24h": -3.80,
        "price_change_percentage_24h_in_currency": -3.80,
        "price_change_percentage_7d_in_currency": -8.50,
        "price_change_percentage_30d_in_currency": -12.30,
        "high_24h": 0.00001510, "low_24h": 0.00001400,
    },
    {
        "id": "avalanche-2", "symbol": "avax", "name": "Avalanche",
        "current_price": 22.45, "market_cap": 9200000000,
        "total_volume": 485000000,
        "price_change_percentage_1h_in_currency": 0.18,
        "price_change_percentage_24h": 1.20,
        "price_change_percentage_24h_in_currency": 1.20,
        "price_change_percentage_7d_in_currency": 3.50,
        "price_change_percentage_30d_in_currency": 6.80,
        "high_24h": 22.90, "low_24h": 21.80,
    },
    {
        "id": "chainlink", "symbol": "link", "name": "Chainlink",
        "current_price": 15.82, "market_cap": 10100000000,
        "total_volume": 720000000,
        "price_change_percentage_1h_in_currency": 0.42,
        "price_change_percentage_24h": 2.65,
        "price_change_percentage_24h_in_currency": 2.65,
        "price_change_percentage_7d_in_currency": 7.30,
        "price_change_percentage_30d_in_currency": 11.20,
        "high_24h": 16.10, "low_24h": 15.20,
    },
]


def generate_sample_ohlc(base_price: float, days: int = 30, trend: float = 0.002) -> list[list]:
    """Generate synthetic OHLC data for technical analysis demos."""
    import random
    import time

    random.seed(42)
    candles = []
    price = base_price * 0.9
    now = time.time() * 1000

    for i in range(days):
        ts = now - (days - i) * 86400000
        open_p = price
        change = price * (trend + random.uniform(-0.03, 0.03))
        close_p = price + change
        high_p = max(open_p, close_p) * (1 + random.uniform(0, 0.02))
        low_p = min(open_p, close_p) * (1 - random.uniform(0, 0.02))
        candles.append([ts, round(open_p, 6), round(high_p, 6), round(low_p, 6), round(close_p, 6)])
        price = close_p

    return candles
