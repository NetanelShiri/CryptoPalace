"""Chart generation module - creates market overview charts."""

import logging

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

from crypto_sentinel.config import CHART_OUTPUT

logger = logging.getLogger(__name__)


def generate_market_chart(analysis_results: list[dict], output_path: str | None = None) -> str:
    """Generate a bar chart showing 24h changes and recommendations.

    Args:
        analysis_results: List of analysis dicts from the main analyzer.
        output_path: Optional override for output file path.

    Returns:
        Path to saved chart image.
    """
    path = output_path or CHART_OUTPUT

    coins = [r["symbol"] for r in analysis_results]
    changes_24h = [r.get("change_24h", 0) or 0 for r in analysis_results]
    changes_7d = [r.get("change_7d", 0) or 0 for r in analysis_results]
    recommendations = [r.get("recommendation", "NEUTRAL") for r in analysis_results]

    colors_24h = ["#00c853" if c >= 0 else "#ff1744" for c in changes_24h]
    colors_7d = ["#00e676" if c >= 0 else "#ff5252" for c in changes_7d]

    fig, axes = plt.subplots(2, 1, figsize=(14, 10), facecolor="#1a1a2e")

    # --- Top chart: 24h & 7d changes ---
    ax1 = axes[0]
    ax1.set_facecolor("#16213e")
    x = np.arange(len(coins))
    width = 0.35

    bars1 = ax1.bar(x - width / 2, changes_24h, width, color=colors_24h, label="24h Change %", edgecolor="#0f3460")
    bars2 = ax1.bar(x + width / 2, changes_7d, width, color=colors_7d, label="7d Change %", edgecolor="#0f3460", alpha=0.7)

    ax1.set_ylabel("Change %", color="white", fontsize=12)
    ax1.set_title("CryptoSentinel - Market Overview", color="white", fontsize=16, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(coins, color="white", fontsize=11)
    ax1.tick_params(axis="y", colors="white")
    ax1.legend(facecolor="#16213e", edgecolor="#0f3460", labelcolor="white")
    ax1.axhline(y=0, color="#e94560", linewidth=0.8, linestyle="--")
    ax1.grid(axis="y", alpha=0.2, color="white")

    # Add value labels on bars
    for bar_group in [bars1, bars2]:
        for bar in bar_group:
            height = bar.get_height()
            va = "bottom" if height >= 0 else "top"
            ax1.text(
                bar.get_x() + bar.get_width() / 2.0,
                height,
                f"{height:+.1f}%",
                ha="center", va=va, color="white", fontsize=8,
            )

    # --- Bottom chart: Recommendation badges ---
    ax2 = axes[1]
    ax2.set_facecolor("#16213e")

    rec_colors = {
        "LONG": "#00c853",
        "SHORT": "#ff1744",
        "NEUTRAL": "#ffd600",
    }

    sentiments = [r.get("sentiment_score", 50) for r in analysis_results]
    bar_colors = [rec_colors.get(rec, "#ffd600") for rec in recommendations]
    bars3 = ax2.bar(x, sentiments, 0.6, color=bar_colors, edgecolor="#0f3460")

    ax2.set_ylabel("Sentiment Score", color="white", fontsize=12)
    ax2.set_title("Sentiment & Recommendations", color="white", fontsize=14, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(coins, color="white", fontsize=11)
    ax2.tick_params(axis="y", colors="white")
    ax2.set_ylim(0, 110)
    ax2.axhline(y=60, color="#00c853", linewidth=0.8, linestyle="--", alpha=0.5)
    ax2.axhline(y=40, color="#ff1744", linewidth=0.8, linestyle="--", alpha=0.5)
    ax2.grid(axis="y", alpha=0.2, color="white")

    for i, (bar, rec) in enumerate(zip(bars3, recommendations)):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 2,
            rec,
            ha="center", va="bottom", color="white",
            fontsize=9, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", facecolor=rec_colors.get(rec, "#ffd600"), alpha=0.8),
        )

    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    logger.info("Chart saved to %s", path)
    return path
