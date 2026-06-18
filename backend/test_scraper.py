"""
Quick test of FBref scraper to verify it works.
"""

import sys
sys.path.append(".")

from data_pipeline.scrapers.fbref_scraper import FBrefScraper
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_scraper():
    """Test scraping a single stat table."""
    logger.info("Testing FBref scraper...")

    scraper = FBrefScraper(delay_seconds=3)

    # Test with just standard stats (fastest)
    logger.info("Scraping Premier League standard stats...")
    df = scraper.scrape_league_stats(
        league="Premier League",
        season="2024-2025",
        stat_type="stats"
    )

    if df.empty:
        logger.error("❌ Scraping failed - no data returned")
        return False

    logger.info(f"✅ Successfully scraped {len(df)} players")

    # Show sample
    logger.info("\nSample columns:")
    print(df.columns.tolist()[:15])

    logger.info("\nSample data (first 3 players):")
    if 'Player' in df.columns:
        print(df[['Player', 'Squad', 'Pos', 'Age', 'MP', 'Gls', 'Ast']].head(3))
    else:
        print(df.head(3))

    # Clean and filter
    logger.info("\nCleaning data...")
    cleaned_df = scraper.clean_and_standardize(df)
    logger.info(f"After filtering (450+ minutes): {len(cleaned_df)} players")

    logger.info("\n✅ Scraper test passed!")
    return True


if __name__ == "__main__":
    success = test_scraper()
    sys.exit(0 if success else 1)
