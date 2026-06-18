"""
FBref scraper for Premier League player statistics.
Scrapes current season (2024-25) data for all players with significant playing time.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging
from typing import Dict, List, Optional
from datetime import datetime
import re
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FBrefScraper:
    """Scraper for FBref.com soccer statistics."""

    # FBref competition IDs
    COMPETITIONS = {
        "Premier League": {"id": "9", "country": "England"},
        "La Liga": {"id": "12", "country": "Spain"},
        "Bundesliga": {"id": "20", "country": "Germany"},
        "Serie A": {"id": "11", "country": "Italy"},
        "Ligue 1": {"id": "13", "country": "France"},
    }

    # Stat table types available on FBref
    STAT_TABLES = [
        "stats",  # Standard stats
        "shooting",  # Shooting stats
        "passing",  # Passing stats
        "passing_types",  # Pass types
        "gca",  # Goal and shot creation
        "defense",  # Defensive actions
        "possession",  # Possession stats
        "playing_time",  # Playing time
        "misc",  # Miscellaneous stats
    ]

    def __init__(self, delay_seconds: int = 5):
        """
        Initialize scraper with advanced anti-detection.

        Args:
            delay_seconds: Delay between requests to respect rate limits
        """
        self.delay = delay_seconds
        self.session = requests.Session()

        # Rotate user agents to appear more human
        self.user_agents = [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",
        ]

        self._update_headers()

    def _update_headers(self, referer=None):
        """Update session headers with random user agent."""
        user_agent = random.choice(self.user_agents)

        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Referer": referer or "https://www.google.com/",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none" if not referer else "same-origin",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0"
        })

    def establish_session(self):
        """Establish session by visiting homepage first (helps with anti-bot measures)."""
        try:
            # Visit homepage to establish cookies
            logger.info("Establishing session with FBref...")

            # Random delay to appear more human
            time.sleep(random.uniform(2, 4))

            response = self.session.get("https://fbref.com/en/", timeout=15)

            if response.status_code == 403:
                logger.error("❌ FBref is blocking requests (403 Forbidden)")
                logger.error("")
                logger.error("This usually means:")
                logger.error("  - Your IP has been temporarily blocked for too many requests")
                logger.error("  - FBref's anti-bot detection flagged the request")
                logger.error("")
                logger.error("Solutions:")
                logger.error("  1. Wait 15-30 minutes and try again")
                logger.error("  2. Try from a different network (mobile hotspot, VPN)")
                logger.error("  3. Reduce scraping frequency (increase delay)")
                logger.error("  4. Check if fbref.com is accessible in your browser")
                return False

            if response.status_code != 200:
                logger.error(f"Unexpected status code: {response.status_code}")
                return False

            # Random delay before next request
            time.sleep(random.uniform(3, 5))
            logger.info("✅ Session established successfully")
            return True

        except Exception as e:
            logger.error(f"Could not establish session: {e}")
            return False

    def scrape_league_stats(
        self,
        league: str = "Premier League",
        season: str = "2024-2025",
        stat_type: str = "stats"
    ) -> pd.DataFrame:
        """
        Scrape player statistics for a league.

        Args:
            league: League name (must be in COMPETITIONS dict)
            season: Season string (e.g., "2024-2025")
            stat_type: Type of stats to scrape (must be in STAT_TABLES)

        Returns:
            DataFrame with player statistics
        """
        if league not in self.COMPETITIONS:
            raise ValueError(f"League {league} not supported. Choose from: {list(self.COMPETITIONS.keys())}")

        if stat_type not in self.STAT_TABLES:
            raise ValueError(f"Stat type {stat_type} not supported. Choose from: {self.STAT_TABLES}")

        comp_id = self.COMPETITIONS[league]["id"]
        country = self.COMPETITIONS[league]["country"]

        # Construct URL
        url = f"https://fbref.com/en/comps/{comp_id}/{season}/{stat_type}/{season}-{league.replace(' ', '-')}-Stats"

        logger.info(f"Scraping {league} {stat_type} stats from: {url}")

        try:
            # Establish session on first request
            if not hasattr(self, '_session_established'):
                if not self.establish_session():
                    logger.error("Failed to establish session - aborting scrape")
                    return pd.DataFrame()
                self._session_established = True

            # Update headers with referer for this specific page
            self._update_headers(referer="https://fbref.com/en/")

            # Random delay to appear more human
            delay = random.uniform(self.delay, self.delay + 3)
            logger.info(f"Waiting {delay:.1f} seconds before request...")
            time.sleep(delay)

            # Fetch page with extended timeout
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)

            # Check for blocks
            if response.status_code == 403:
                logger.error(f"❌ Got 403 Forbidden for {url}")
                logger.error("Your IP may be temporarily blocked. Wait 15-30 minutes.")
                return pd.DataFrame()

            response.raise_for_status()

            # Parse tables using pandas (FBref uses standard HTML tables)
            tables = pd.read_html(response.text)

            if not tables:
                logger.warning(f"No tables found for {league} {stat_type}")
                return pd.DataFrame()

            # The main stats table is usually the first one
            df = tables[0]

            # Clean column names (FBref has multi-level columns)
            if isinstance(df.columns, pd.MultiIndex):
                # Flatten multi-level columns
                df.columns = ['_'.join(col).strip() if col[1] else col[0] for col in df.columns.values]

            # Clean player names (remove numbers, ranks, etc.)
            if 'Player' in df.columns:
                df['Player'] = df['Player'].str.replace(r'^\d+\s*', '', regex=True)  # Remove leading numbers
            elif any('Player' in str(col) for col in df.columns):
                # Find the player column (sometimes it's nested)
                player_col = [col for col in df.columns if 'Player' in str(col)][0]
                df['Player'] = df[player_col].str.replace(r'^\d+\s*', '', regex=True)
                df = df.rename(columns={player_col: 'Player'})

            # Add metadata
            df['league'] = league
            df['country'] = country
            df['season'] = season
            df['stat_type'] = stat_type
            df['scraped_at'] = datetime.utcnow()

            logger.info(f"✅ Successfully scraped {len(df)} players from {league} {stat_type}")

            # Random delay with rate limiting
            delay = random.uniform(self.delay, self.delay + 2)
            time.sleep(delay)

            return df

        except Exception as e:
            logger.error(f"❌ Error scraping {league} {stat_type}: {e}")
            return pd.DataFrame()

    def scrape_all_stats(
        self,
        league: str = "Premier League",
        season: str = "2024-2025",
        stat_types: Optional[List[str]] = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Scrape multiple stat types for a league.

        Args:
            league: League name
            season: Season string
            stat_types: List of stat types to scrape (None = all)

        Returns:
            Dictionary mapping stat_type to DataFrame
        """
        if stat_types is None:
            stat_types = self.STAT_TABLES

        results = {}

        for stat_type in stat_types:
            logger.info(f"Scraping {stat_type}...")
            df = self.scrape_league_stats(league, season, stat_type)

            if not df.empty:
                results[stat_type] = df
            else:
                logger.warning(f"No data for {stat_type}")

            # Delay between tables
            time.sleep(self.delay)

        return results

    def merge_stat_tables(self, stat_dfs: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Merge multiple stat tables into one comprehensive DataFrame.

        Args:
            stat_dfs: Dictionary of stat type to DataFrame

        Returns:
            Merged DataFrame with all stats
        """
        if not stat_dfs:
            return pd.DataFrame()

        # Start with standard stats (has player info)
        if "stats" not in stat_dfs:
            logger.error("Standard stats table required for merging")
            return pd.DataFrame()

        merged = stat_dfs["stats"].copy()

        # Merge other tables on Player and Squad (team)
        merge_keys = ["Player", "Squad"] if "Squad" in merged.columns else ["Player"]

        for stat_type, df in stat_dfs.items():
            if stat_type == "stats":
                continue  # Already have this

            # Find common columns to merge on
            common_cols = [col for col in merge_keys if col in df.columns]

            if common_cols:
                # Drop duplicate metadata columns
                cols_to_drop = [col for col in df.columns if col in ["league", "country", "season", "stat_type", "scraped_at"]]
                df_to_merge = df.drop(columns=cols_to_drop, errors="ignore")

                # Merge
                merged = merged.merge(
                    df_to_merge,
                    on=common_cols,
                    how="left",
                    suffixes=("", f"_{stat_type}")
                )

                logger.info(f"Merged {stat_type} stats")

        return merged

    def clean_and_standardize(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize column names and data types.

        Args:
            df: Raw DataFrame from FBref

        Returns:
            Cleaned DataFrame
        """
        # Make a copy
        df = df.copy()

        # Standardize column names (lowercase, replace spaces with underscores)
        df.columns = [col.lower().replace(" ", "_").replace("-", "_") for col in df.columns]

        # Remove duplicate/unnamed columns
        df = df.loc[:, ~df.columns.duplicated()]
        df = df.loc[:, ~df.columns.str.contains("^unnamed", case=False, na=False)]

        # Convert numeric columns
        numeric_patterns = [
            "goals", "assists", "shots", "passes", "tackles", "interceptions",
            "minutes", "matches", "starts", "xg", "xa", "pct", "per", "90"
        ]

        for col in df.columns:
            if any(pattern in col for pattern in numeric_patterns):
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Fill NaN with 0 for numeric columns
        numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)

        # Filter out rows with minimal playing time (less than 5 games worth)
        if "minutes" in df.columns:
            df = df[df["minutes"] >= 450]
            logger.info(f"Filtered to {len(df)} players with 450+ minutes")

        return df

    def extract_player_id(self, player_url: str) -> Optional[str]:
        """
        Extract FBref player ID from player URL.

        Args:
            player_url: URL to player page

        Returns:
            Player ID string
        """
        # FBref URLs look like: /en/players/abcd1234/Player-Name
        match = re.search(r"/players/([a-f0-9]+)/", player_url)
        if match:
            return match.group(1)
        return None


def main():
    """
    Main function to run scraper as standalone script.
    """
    scraper = FBrefScraper(delay_seconds=3)

    # Scrape Premier League
    logger.info("Starting Premier League scrape...")

    # Get all stat types
    stat_dfs = scraper.scrape_all_stats(
        league="Premier League",
        season="2024-2025",
        stat_types=["stats", "shooting", "passing", "gca", "defense", "possession"]
    )

    if stat_dfs:
        # Merge all tables
        logger.info("Merging stat tables...")
        merged_df = scraper.merge_stat_tables(stat_dfs)

        # Clean and standardize
        logger.info("Cleaning data...")
        cleaned_df = scraper.clean_and_standardize(merged_df)

        # Save to CSV
        output_file = "premier_league_stats_2024_25.csv"
        cleaned_df.to_csv(output_file, index=False)
        logger.info(f"Saved {len(cleaned_df)} players to {output_file}")

        # Print summary
        print(f"\n{'='*60}")
        print(f"Scraping Complete!")
        print(f"{'='*60}")
        print(f"Players scraped: {len(cleaned_df)}")
        print(f"Columns: {len(cleaned_df.columns)}")
        print(f"Output file: {output_file}")
        print(f"\nSample columns:")
        print(cleaned_df.columns.tolist()[:20])
    else:
        logger.error("No data scraped")


if __name__ == "__main__":
    main()
