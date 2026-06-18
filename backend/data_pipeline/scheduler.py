"""
Data refresh scheduler for keeping player statistics up-to-date.
Run this periodically (e.g., weekly) to keep data fresh during the season.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from datetime import datetime, timedelta
from typing import Dict
import schedule
import time

from app.database import SessionLocal
from data_pipeline.load_live_data import LiveDataLoader
from data_pipeline.calculate_percentiles import PercentileCalculator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataRefreshScheduler:
    """Scheduler for automated data refresh."""

    def __init__(self):
        """Initialize scheduler."""
        self.leagues = [
            "Premier League",
            "La Liga",
            "Bundesliga",
            "Serie A",
            "Ligue 1"
        ]

    def should_refresh(self, last_update: datetime) -> bool:
        """
        Check if data should be refreshed.

        During season: Refresh weekly
        Off-season: Refresh monthly

        Args:
            last_update: Last update timestamp

        Returns:
            True if refresh needed
        """
        now = datetime.utcnow()
        days_since_update = (now - last_update).days

        # Determine if we're in season (Aug-May roughly)
        current_month = now.month
        is_season = current_month >= 8 or current_month <= 5

        if is_season:
            # During season: refresh weekly
            return days_since_update >= 7
        else:
            # Off-season: refresh monthly
            return days_since_update >= 30

    def refresh_data(self):
        """Execute full data refresh."""
        logger.info("="*60)
        logger.info("Starting scheduled data refresh...")
        logger.info("="*60)

        db = SessionLocal()

        try:
            # Step 1: Load latest player data
            logger.info("\n[1/2] Loading latest player statistics...")
            loader = LiveDataLoader(db)
            load_results = loader.load_all_leagues(self.leagues)

            total_loaded = sum(load_results.values())
            logger.info(f"✅ Loaded {total_loaded} players across {len(self.leagues)} leagues")

            # Step 2: Recalculate percentiles
            logger.info("\n[2/2] Recalculating percentile rankings...")
            calculator = PercentileCalculator(db)
            percentile_results = calculator.calculate_all_positions()

            total_percentiles = sum(percentile_results.values())
            logger.info(f"✅ Updated percentiles for {total_percentiles} players")

            logger.info("\n" + "="*60)
            logger.info("DATA REFRESH COMPLETE")
            logger.info("="*60)
            logger.info(f"Timestamp: {datetime.utcnow().isoformat()}")
            logger.info(f"Players updated: {total_loaded}")
            logger.info(f"Percentiles updated: {total_percentiles}")

        except Exception as e:
            logger.error(f"Error during data refresh: {e}", exc_info=True)
        finally:
            db.close()

    def run_once(self):
        """Run data refresh once."""
        self.refresh_data()

    def run_scheduled(self):
        """Run scheduler continuously (for production)."""
        logger.info("Starting data refresh scheduler...")
        logger.info("Schedule: Weekly refresh during season, monthly off-season")

        # Schedule weekly refresh (every Sunday at 2 AM)
        schedule.every().sunday.at("02:00").do(self.refresh_data)

        logger.info("Scheduler running. Press Ctrl+C to stop.")

        try:
            while True:
                schedule.run_pending()
                time.sleep(3600)  # Check every hour
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user.")


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(description="ScoutAI Data Refresh Scheduler")
    parser.add_argument(
        "--mode",
        choices=["once", "scheduled"],
        default="once",
        help="Run mode: 'once' for single refresh, 'scheduled' for continuous"
    )

    args = parser.parse_args()

    scheduler = DataRefreshScheduler()

    if args.mode == "once":
        print("="*60)
        print("ScoutAI Data Refresh")
        print("="*60)
        print("\nThis will refresh all player data from FBref")
        print("and recalculate percentile rankings.")
        print("\n⚠️  WARNING: This will take 10-15 minutes.\n")

        response = input("Continue? (y/n): ")
        if response.lower() != "y":
            print("Aborted.")
            return

        scheduler.run_once()

    else:
        scheduler.run_scheduled()


if __name__ == "__main__":
    main()
