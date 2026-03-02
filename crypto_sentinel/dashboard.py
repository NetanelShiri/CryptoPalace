"""Dashboard generator - creates an HTML dashboard from analysis results."""

import logging
import os
from datetime import datetime, timezone
from string import Template

from crypto_sentinel.config import DASHBOARD_OUTPUT, CHART_OUTPUT

logger = logging.getLogger(__name__)

DASHBOARD_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CryptoSentinel Dashboard</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    color: #e0e0e0;
    min-height: 100vh;
    padding: 20px;
  }
  .header {
    text-align: center;
    padding: 30px 0;
    border-bottom: 2px solid #e94560;
    margin-bottom: 30px;
  }
  .header h1 {
    font-size: 2.5em;
    background: linear-gradient(90deg, #e94560, #0f3460);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .header .timestamp { color: #aaa; margin-top: 8px; }
  .header .fng {
    display: inline-block;
    margin-top: 10px;
    padding: 6px 16px;
    border-radius: 20px;
    font-weight: bold;
  }
  .fng-extreme-fear { background: #d32f2f; color: #fff; }
  .fng-fear { background: #f57c00; color: #fff; }
  .fng-neutral { background: #fdd835; color: #333; }
  .fng-greed { background: #7cb342; color: #fff; }
  .fng-extreme-greed { background: #2e7d32; color: #fff; }
  .alerts {
    background: rgba(233, 69, 96, 0.15);
    border: 1px solid #e94560;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 20px;
  }
  .alerts h3 { color: #e94560; margin-bottom: 8px; }
  .alerts li { margin-left: 20px; margin-bottom: 4px; }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 20px;
    margin-bottom: 30px;
  }
  .card {
    background: rgba(15, 52, 96, 0.6);
    border: 1px solid #1a1a2e;
    border-radius: 12px;
    padding: 20px;
    transition: transform 0.2s, box-shadow 0.2s;
  }
  .card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(233, 69, 96, 0.2);
  }
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 15px;
  }
  .card-header h2 { font-size: 1.3em; }
  .badge {
    padding: 4px 12px;
    border-radius: 12px;
    font-weight: bold;
    font-size: 0.85em;
  }
  .badge-long { background: #00c853; color: #fff; }
  .badge-short { background: #ff1744; color: #fff; }
  .badge-neutral { background: #ffd600; color: #333; }
  .price { font-size: 1.6em; font-weight: bold; color: #fff; }
  .changes { display: flex; gap: 12px; margin: 10px 0; flex-wrap: wrap; }
  .change-tag {
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 0.85em;
  }
  .positive { background: rgba(0, 200, 83, 0.2); color: #00c853; }
  .negative { background: rgba(255, 23, 68, 0.2); color: #ff1744; }
  .neutral-change { background: rgba(255, 214, 0, 0.2); color: #ffd600; }
  .metrics { margin: 10px 0; }
  .metrics div { margin: 4px 0; font-size: 0.9em; color: #bbb; }
  .metrics span { color: #fff; font-weight: bold; }
  .risk-levels {
    background: rgba(26, 26, 46, 0.5);
    border-radius: 8px;
    padding: 10px;
    margin-top: 10px;
  }
  .risk-levels .label { font-size: 0.8em; color: #aaa; }
  .risk-levels .value { font-weight: bold; }
  .sl { color: #ff1744; }
  .tp { color: #00c853; }
  .reasons { margin-top: 10px; font-size: 0.85em; color: #999; }
  .chart-section { text-align: center; margin: 30px 0; }
  .chart-section img {
    max-width: 100%;
    border-radius: 12px;
    border: 1px solid #1a1a2e;
  }
  .footer {
    text-align: center;
    padding: 20px;
    color: #666;
    border-top: 1px solid #333;
    margin-top: 30px;
  }
  .footer a { color: #e94560; text-decoration: none; }
  table.summary {
    width: 100%;
    border-collapse: collapse;
    margin: 20px 0;
  }
  table.summary th, table.summary td {
    padding: 10px 12px;
    text-align: left;
    border-bottom: 1px solid #333;
  }
  table.summary th { background: rgba(15, 52, 96, 0.8); color: #e94560; }
  table.summary tr:hover { background: rgba(233, 69, 96, 0.05); }
  @media (max-width: 600px) {
    .grid { grid-template-columns: 1fr; }
    .header h1 { font-size: 1.8em; }
  }
</style>
</head>
<body>
  <div class="header">
    <h1>CryptoSentinel Dashboard</h1>
    <div class="timestamp">Last updated: $timestamp</div>
    <div class="fng $fng_class">Fear &amp; Greed Index: $fng_value/100 ($fng_label)</div>
  </div>

  $alerts_html

  <div class="chart-section">
    <h2 style="color:#e94560; margin-bottom:15px;">Market Overview</h2>
    $chart_html
  </div>

  <h2 style="color:#e94560; margin:20px 0 10px;">Summary Table</h2>
  <div style="overflow-x:auto;">
  <table class="summary">
    <thead>
      <tr>
        <th>Coin</th><th>Price</th><th>24h</th><th>7d</th>
        <th>Sentiment</th><th>RSI</th><th>Rec</th><th>SL</th><th>TP</th>
      </tr>
    </thead>
    <tbody>
      $table_rows
    </tbody>
  </table>
  </div>

  <h2 style="color:#e94560; margin:30px 0 15px;">Detailed Cards</h2>
  <div class="grid">
    $cards_html
  </div>

  <div class="footer">
    <p>This is not investment advice &ndash; DYOR (Do Your Own Research).</p>
    <p>Data: <a href="https://www.coingecko.com/" target="_blank">CoinGecko</a> |
       <a href="https://alternative.me/crypto/fear-and-greed-index/" target="_blank">Fear &amp; Greed Index</a></p>
    <p>CryptoSentinel v1.0 &copy; $year</p>
  </div>
</body>
</html>""")


def generate_dashboard(results: list[dict], fear_greed: dict, alerts: list[str], timestamp: str) -> str:
    """Generate HTML dashboard and save to file. Returns file path."""

    fng_value = fear_greed.get("value", 50)
    fng_label = fear_greed.get("classification", "Neutral")
    fng_class = _fng_css_class(fng_value)

    # Alerts HTML
    alerts_html = ""
    if alerts:
        items = "".join(f"<li>{a}</li>" for a in alerts)
        alerts_html = f'<div class="alerts"><h3>Active Alerts</h3><ul>{items}</ul></div>'

    # Chart HTML
    chart_html = ""
    if os.path.exists(CHART_OUTPUT):
        chart_html = '<img src="market_chart.png" alt="Market Chart">'

    # Table rows
    table_rows = []
    for r in results:
        price = _fmt_price(r["current_price"])
        c24 = _fmt_change(r.get("change_24h"))
        c7d = _fmt_change(r.get("change_7d"))
        sent = f'{r["sentiment_score"]}/100'
        rsi = f'{r["rsi"]:.1f}' if r.get("rsi") else "N/A"
        rec_class = r["recommendation"].lower()
        rec = f'<span class="badge badge-{rec_class}">{r["recommendation"]}</span>'
        sl = _fmt_price(r.get("stop_loss")) if r.get("stop_loss") else "N/A"
        tp = _fmt_price(r.get("take_profit")) if r.get("take_profit") else "N/A"
        table_rows.append(
            f"<tr><td><strong>{r['symbol']}</strong></td><td>{price}</td>"
            f"<td>{c24}</td><td>{c7d}</td><td>{sent}</td><td>{rsi}</td>"
            f"<td>{rec}</td><td class='sl'>{sl}</td><td class='tp'>{tp}</td></tr>"
        )

    # Cards HTML
    cards = []
    for r in results:
        rec_class = r["recommendation"].lower()
        price = _fmt_price(r["current_price"])

        changes_html = ""
        for label, key in [("1h", "change_1h"), ("24h", "change_24h"), ("7d", "change_7d"), ("30d", "change_30d")]:
            val = r.get(key)
            if val is not None:
                css = "positive" if val >= 0 else "negative"
                changes_html += f'<span class="change-tag {css}">{label}: {val:+.1f}%</span>'

        rsi_str = f'{r["rsi"]:.1f}' if r.get("rsi") else "N/A"
        macd_str = f'{r["macd"]["trend"]}' if r.get("macd") else "N/A"

        risk_html = ""
        if r.get("stop_loss"):
            sl_p = _fmt_price(r["stop_loss"])
            tp_p = _fmt_price(r["take_profit"])
            risk_html = (
                '<div class="risk-levels">'
                f'<div><span class="label">Stop Loss:</span> <span class="value sl">{sl_p} (-{r["sl_pct"]:.1f}%)</span></div>'
                f'<div><span class="label">Take Profit:</span> <span class="value tp">{tp_p} (+{r["tp_pct"]:.1f}%)</span></div>'
                f'<div><span class="label">Method:</span> <span style="font-size:0.85em">{r.get("risk_method", "")}</span></div>'
                '</div>'
            )

        reasons_str = "; ".join(r.get("reasons", [])[:3])

        card = (
            '<div class="card">'
            '<div class="card-header">'
            f'<h2>{r["symbol"]} <span style="font-size:0.6em;color:#aaa">{r["name"]}</span></h2>'
            f'<span class="badge badge-{rec_class}">{r["recommendation"]}</span>'
            '</div>'
            f'<div class="price">{price}</div>'
            f'<div class="changes">{changes_html}</div>'
            '<div class="metrics">'
            f'<div>Sentiment: <span>{r["sentiment_score"]}/100 ({r["sentiment_label"]})</span></div>'
            f'<div>RSI(14): <span>{rsi_str}</span> | MACD: <span>{macd_str}</span></div>'
            f'<div>Volume 24h: <span>${r["volume_24h"]:,.0f}</span></div>'
            f'<div>Market Cap: <span>${r["market_cap"]:,.0f}</span></div>'
            '</div>'
            f'{risk_html}'
            f'<div class="reasons">{reasons_str}</div>'
            '</div>'
        )
        cards.append(card)

    html = DASHBOARD_TEMPLATE.substitute(
        timestamp=timestamp,
        fng_value=fng_value,
        fng_label=fng_label,
        fng_class=fng_class,
        alerts_html=alerts_html,
        chart_html=chart_html,
        table_rows="\n".join(table_rows),
        cards_html="\n".join(cards),
        year=datetime.now(timezone.utc).year,
    )

    os.makedirs(os.path.dirname(DASHBOARD_OUTPUT), exist_ok=True)
    with open(DASHBOARD_OUTPUT, "w") as f:
        f.write(html)

    logger.info("Dashboard saved to %s", DASHBOARD_OUTPUT)
    return DASHBOARD_OUTPUT


def _fng_css_class(value: int) -> str:
    if value <= 20:
        return "fng-extreme-fear"
    if value <= 40:
        return "fng-fear"
    if value <= 60:
        return "fng-neutral"
    if value <= 80:
        return "fng-greed"
    return "fng-extreme-greed"


def _fmt_price(price: float | None) -> str:
    if price is None:
        return "N/A"
    if price >= 1.0:
        return f"${price:,.2f}"
    return f"${price:.6f}"


def _fmt_change(val: float | None) -> str:
    if val is None:
        return "N/A"
    css = "positive" if val >= 0 else "negative"
    return f'<span class="{css}">{val:+.1f}%</span>'
