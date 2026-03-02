"""Scheduler module - runs analysis on a configurable interval."""

import logging
import time

import schedule

from crypto_sentinel.analyzer import CryptoSentinelAnalyzer
from crypto_sentinel.config import RUN_INTERVAL_MINUTES
from crypto_sentinel.dashboard import generate_dashboard

logger = logging.getLogger(__name__)


def run_scheduled_analysis():
    """Execute one full analysis cycle and generate dashboard."""
    try:
        analyzer = CryptoSentinelAnalyzer()
        results = analyzer.run_full_analysis()

        if results:
            # Print compact summary to console
            print("\n" + analyzer.format_compact_summary() + "\n")

            # Generate HTML dashboard
            generate_dashboard(
                results=results,
                fear_greed=analyzer.fear_greed,
                alerts=analyzer.alerts,
                timestamp=analyzer.run_timestamp,
            )

            # Print alerts prominently
            if analyzer.alerts:
                print("\n" + "=" * 60)
                for alert in analyzer.alerts:
                    print(f"  !! {alert}")
                print("=" * 60 + "\n")

        return results
    except Exception as e:
        logger.error("Scheduled analysis failed: %s", e, exc_info=True)
        return None


def start_scheduler(interval_minutes: int | None = None):
    """Start the recurring analysis scheduler.

    Runs immediately on start, then every `interval_minutes`.
    """
    interval = interval_minutes or RUN_INTERVAL_MINUTES

    logger.info("Starting CryptoSentinel scheduler (every %d minutes)...", interval)

    # Run immediately
    run_scheduled_analysis()

    # Schedule recurring runs
    schedule.every(interval).minutes.do(run_scheduled_analysis)

    logger.info("Scheduler active. Press Ctrl+C to stop.")
    try:
        while True:
            schedule.run_pending()
            time.sleep(30)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user.")
