"""Risk management module - dynamic Stop Loss and Take Profit calculations."""

from crypto_sentinel.config import RISK_DEFAULTS


def calculate_sl_tp(
    current_price: float,
    recommendation: str,
    atr: float | None = None,
    support: float | None = None,
    resistance: float | None = None,
    volatility_24h: float | None = None,
) -> dict:
    """Calculate dynamic Stop Loss and Take Profit levels.

    Args:
        current_price: Current coin price.
        recommendation: 'LONG', 'SHORT', or 'NEUTRAL'.
        atr: Average True Range (14-period) for volatility-based levels.
        support: Estimated support price level.
        resistance: Estimated resistance price level.
        volatility_24h: 24h price change % (absolute) as volatility proxy.

    Returns:
        dict with keys: stop_loss, take_profit, sl_pct, tp_pct, method.
    """
    if recommendation == "NEUTRAL":
        return {
            "stop_loss": None,
            "take_profit": None,
            "sl_pct": None,
            "tp_pct": None,
            "method": "N/A (NEUTRAL)",
        }

    # Adjust SL/TP percentages based on volatility
    vol_factor = 1.0
    if volatility_24h is not None:
        # Higher volatility -> wider stops
        vol_factor = max(0.5, min(2.0, abs(volatility_24h) / 5.0 + 0.5))

    if recommendation == "LONG":
        base_sl_pct = RISK_DEFAULTS["sl_pct_long"]
        base_tp_pct = RISK_DEFAULTS["tp_pct_long"]

        if atr is not None and atr > 0:
            # ATR-based stop loss
            sl_distance = atr * RISK_DEFAULTS["atr_multiplier_sl"] * vol_factor
            tp_distance = atr * RISK_DEFAULTS["atr_multiplier_tp"] * vol_factor
            stop_loss = current_price - sl_distance
            take_profit = current_price + tp_distance
            method = f"ATR-based (ATR={atr:.2f}, vol_factor={vol_factor:.2f})"
        else:
            # Percentage-based fallback
            sl_pct = base_sl_pct * vol_factor
            tp_pct = base_tp_pct * vol_factor
            stop_loss = current_price * (1 - sl_pct / 100)
            take_profit = current_price * (1 + tp_pct / 100)
            method = f"Percentage-based (SL={sl_pct:.1f}%, TP={tp_pct:.1f}%)"

        # Refine: SL should not be above support if support is close
        if support is not None and stop_loss > support and support < current_price:
            stop_loss = support * 0.98  # 2% below support
            method += " + support-adjusted"

        # Refine: TP can target resistance if it's reasonable
        if resistance is not None and resistance > current_price:
            # Use resistance as TP if it gives at least 5% profit
            if (resistance - current_price) / current_price >= 0.05:
                take_profit = resistance
                method += " + resistance-targeted"

    else:  # SHORT
        base_sl_pct = RISK_DEFAULTS["sl_pct_short"]
        base_tp_pct = RISK_DEFAULTS["tp_pct_short"]

        if atr is not None and atr > 0:
            sl_distance = atr * RISK_DEFAULTS["atr_multiplier_sl"] * vol_factor
            tp_distance = atr * RISK_DEFAULTS["atr_multiplier_tp"] * vol_factor
            stop_loss = current_price + sl_distance
            take_profit = current_price - tp_distance
            method = f"ATR-based (ATR={atr:.2f}, vol_factor={vol_factor:.2f})"
        else:
            sl_pct = base_sl_pct * vol_factor
            tp_pct = base_tp_pct * vol_factor
            stop_loss = current_price * (1 + sl_pct / 100)
            take_profit = current_price * (1 - tp_pct / 100)
            method = f"Percentage-based (SL={sl_pct:.1f}%, TP={tp_pct:.1f}%)"

        # Refine: SL should not be below resistance if resistance is close
        if resistance is not None and stop_loss < resistance and resistance > current_price:
            stop_loss = resistance * 1.02  # 2% above resistance
            method += " + resistance-adjusted"

        # Refine: TP can target support
        if support is not None and support < current_price:
            if (current_price - support) / current_price >= 0.05:
                take_profit = support
                method += " + support-targeted"

    sl_pct_actual = abs(stop_loss - current_price) / current_price * 100
    tp_pct_actual = abs(take_profit - current_price) / current_price * 100

    return {
        "stop_loss": round(stop_loss, 6),
        "take_profit": round(take_profit, 6),
        "sl_pct": round(sl_pct_actual, 2),
        "tp_pct": round(tp_pct_actual, 2),
        "method": method,
    }
