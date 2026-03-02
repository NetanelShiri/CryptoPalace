#!/usr/bin/env python3
"""CryptoSentinel - Real-time Cryptocurrency Analysis System.

Usage:
    python main.py                  # Run single analysis
    python main.py --schedule       # Run with hourly scheduler
    python main.py --interval 30    # Run every 30 minutes
    python main.py --coins BTC,ETH  # Analyze specific coins only
    python main.py --output report  # Save markdown report to file
"""

import argparse
import logging
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crypto_sentinel.analyzer import CryptoSentinelAnalyzer
from crypto_sentinel.config import COINS
from crypto_sentinel.dashboard import generate_dashboard
from crypto_sentinel.scheduler import start_scheduler


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def resolve_coins(coin_filter: str | None) -> dict[str, str]:
    """Resolve coin filter string to coin dict."""
    if not coin_filter:
        return COINS

    symbols = {s.strip().upper() for s in coin_filter.split(",")}
    filtered = {cid: sym for cid, sym in COINS.items() if sym in symbols}

    if not filtered:
        print(f"Warning: No matching coins found for '{coin_filter}'.")
        print(f"Available: {', '.join(COINS.values())}")
        return COINS

    return filtered


def run_single_analysis(coins: dict, output_file: str | None = None):
    """Run a single analysis and print results."""
    analyzer = CryptoSentinelAnalyzer(coins=coins)
    results = analyzer.run_full_analysis()

    if not results:
        print("Analysis failed - no results. Check network connectivity.")
        return

    # Console output
    print("\n" + analyzer.format_compact_summary() + "\n")

    # Markdown report
    report = analyzer.format_markdown_table()

    if output_file:
        with open(output_file, "w") as f:
            f.write(report)
        print(f"\nMarkdown report saved to: {output_file}")

    # HTML dashboard
    dash_path = generate_dashboard(
        results=results,
        fear_greed=analyzer.fear_greed,
        alerts=analyzer.alerts,
        timestamp=analyzer.run_timestamp,
    )
    print(f"HTML dashboard saved to: {dash_path}")

    # Print full markdown to console
    print("\n" + report)


def main():
    parser = argparse.ArgumentParser(
        description="CryptoSentinel - Real-time Cryptocurrency Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--schedule", action="store_true",
        help="Run with recurring scheduler",
    )
    parser.add_argument(
        "--interval", type=int, default=60,
        help="Schedule interval in minutes (default: 60)",
    )
    parser.add_argument(
        "--coins", type=str, default=None,
        help="Comma-separated coin symbols to analyze (e.g., BTC,ETH,SOL)",
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="Save markdown report to file",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable verbose/debug logging",
    )

    args = parser.parse_args()
    setup_logging(args.verbose)

    coins = resolve_coins(args.coins)
    print(f"CryptoSentinel v1.0 - Analyzing {len(coins)} cryptocurrencies")
    print(f"Coins: {', '.join(coins.values())}")
    print()

    if args.schedule:
        start_scheduler(interval_minutes=args.interval)
    else:
        run_single_analysis(coins, output_file=args.output)


if __name__ == "__main__":
    main()
