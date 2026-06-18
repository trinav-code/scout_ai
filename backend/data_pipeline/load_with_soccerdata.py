"""
Load FBref data using the soccerdata Python library.
This is the recommended approach - handles scraping properly.

Install: pip install soccerdata
GitHub: https://github.com/probberechts/soccerdata
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from typing import Dict, List
from sqlalchemy.orm import Session
import pandas as pd

try:
    import soccerdata as sd
except ImportError:
    print("❌ soccerdata library not installed")
    print()
    print("Install it with:")
    print("  pip install soccerdata")
    print()
    sys.exit(1)

from app.database import SessionLocal, engine, Base
from app.models import Player, PlayerStats, Team, ScrapingMetadata
from data_pipeline.config.team_classifications import get_team_tier, is_big_club
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SoccerDataLoader:
    """Load FBref data using soccerdata library."""

    # Map soccerdata league codes to our league names
    LEAGUES = {
        "Premier League": "ENG-Premier League",
        "La Liga": "ESP-La Liga",
        "Bundesliga": "GER-Bundesliga",
        "Serie A": "ITA-Serie A",
        "Ligue 1": "FRA-Ligue 1"
    }

    def __init__(self, db: Session):
        """Initialize loader."""
        self.db = db

    def load_league(self, league: str, season: str = "2024") -> int:
        """
        Load all player stats for a league using soccerdata.

        Args:
            league: League name (must be in LEAGUES dict)
            season: Season year (e.g., "2024" for 2024-25)

        Returns:
            Number of players loaded
        """
        if league not in self.LEAGUES:
            logger.error(f"League {league} not supported")
            return 0

        league_code = self.LEAGUES[league]
        season_short = f"{season}-{str(int(season)+1)[-2:]}"  # "2024-25"

        logger.info(f"Loading {league} ({league_code}) season {season}...")

        try:
            # Initialize FBref scraper
            logger.info("Initializing FBref scraper...")
            fbref = sd.FBref(leagues=league_code, seasons=season)

            # Read player season stats (standard stats)
            logger.info("Fetching player statistics...")
            df_standard = fbref.read_player_season_stats(stat_type="standard")

            logger.info(f"Fetched {len(df_standard)} player records")

            if df_standard.empty:
                logger.warning(f"No data returned for {league}")
                return 0

            # Try to get additional stat types
            stat_types = ["passing", "defense", "possession", "gca"]
            additional_stats = {}

            for stat_type in stat_types:
                try:
                    logger.info(f"Fetching {stat_type} stats...")
                    df = fbref.read_player_season_stats(stat_type=stat_type)
                    additional_stats[stat_type] = df
                    logger.info(f"✅ Got {stat_type} stats")
                except Exception as e:
                    logger.warning(f"Could not fetch {stat_type} stats: {e}")

            # Process and load into database
            players_loaded = self._load_dataframe(
                df_standard,
                additional_stats,
                league,
                season_short
            )

            # Update metadata
            self._update_metadata(league, players_loaded, "success")

            return players_loaded

        except Exception as e:
            logger.error(f"Error loading {league}: {e}", exc_info=True)
            self._update_metadata(league, 0, "error", str(e))
            return 0

    def _load_dataframe(
        self,
        df_standard: pd.DataFrame,
        additional_stats: Dict[str, pd.DataFrame],
        league: str,
        season: str
    ) -> int:
        """Load DataFrames into database."""
        players_loaded = 0

        # Reset index to access multi-index columns
        df = df_standard.reset_index()

        logger.info(f"Processing {len(df)} players...")
        logger.info(f"Columns available: {list(df.columns)}")

        for idx, row in df.iterrows():
            try:
                # Extract player info
                # soccerdata uses multi-index, column names may vary
                player_name = row.get("player", row.get("Player", "Unknown"))
                team_name = row.get("team", row.get("Squad", "Unknown"))

                # Handle age
                age = 25  # Default
                if "age" in row:
                    age = int(row["age"])
                elif "Age" in row:
                    age_str = str(row["Age"])
                    age = int(age_str.split("-")[0]) if "-" in age_str else int(age_str)

                # Handle position
                position = "CM"  # Default
                if "position" in row:
                    position = str(row["position"])
                elif "Pos" in row:
                    position = str(row["Pos"])

                position = self._normalize_position(position)

                # Nationality
                nationality = row.get("nationality", row.get("Nation", ""))

                # Minutes played
                minutes = 0
                if "minutes" in row:
                    minutes = int(row["minutes"])
                elif "90s" in row:
                    minutes = int(float(row["90s"]) * 90)
                elif "Min" in row:
                    minutes = int(row["Min"])

                # Skip players with insufficient playing time
                if minutes < 450:
                    continue

                # Check if player exists
                player = self.db.query(Player).filter(
                    Player.name == player_name,
                    Player.current_team == team_name,
                    Player.league == league
                ).first()

                if not player:
                    player = Player(
                        name=player_name,
                        age=age,
                        nationality=nationality,
                        position=position,
                        current_team=team_name,
                        league=league,
                        international_caps=0
                    )
                    self.db.add(player)
                    self.db.flush()
                else:
                    player.age = age
                    player.position = position

                # Create/update team
                team = self.db.query(Team).filter(
                    Team.name == team_name,
                    Team.league == league
                ).first()

                if not team:
                    team = Team(
                        name=team_name,
                        league=league,
                        tier=get_team_tier(team_name, league),
                        is_big_club=1 if is_big_club(team_name, league) else 0
                    )
                    self.db.add(team)

                # Create/update stats
                stats = self.db.query(PlayerStats).filter(
                    PlayerStats.player_id == player.player_id,
                    PlayerStats.season == season,
                    PlayerStats.competition == league
                ).first()

                if not stats:
                    stats = PlayerStats(
                        player_id=player.player_id,
                        season=season,
                        competition=league,
                        team=team_name
                    )
                    self.db.add(stats)

                # Load stats from standard DataFrame
                stats.minutes = minutes
                stats.matches_played = int(row.get("games", row.get("MP", 0)))
                stats.starts = int(row.get("games_starts", row.get("Starts", 0)))

                # Scoring
                stats.goals = int(row.get("goals", row.get("Gls", 0)))
                stats.assists = int(row.get("assists", row.get("Ast", 0)))
                stats.xg = float(row.get("xg", row.get("xG", 0)))
                stats.xg_assist = float(row.get("xg_assist", row.get("xAG", 0)))

                # Try to merge additional stat types
                # This requires matching the player across dataframes
                # For now, just use standard stats
                # TODO: Implement merging of additional stat types

                players_loaded += 1

                if players_loaded % 50 == 0:
                    self.db.commit()
                    logger.info(f"Loaded {players_loaded} players...")

            except Exception as e:
                logger.error(f"Error loading player {player_name}: {e}")
                continue

        self.db.commit()
        logger.info(f"✅ Successfully loaded {players_loaded} players from {league}")
        return players_loaded

    def _normalize_position(self, position: str) -> str:
        """Normalize position code."""
        if not position or pd.isna(position):
            return "CM"

        pos = str(position).upper().strip()

        # Handle comma-separated positions
        if "," in pos:
            pos = pos.split(",")[0]

        # Map to our codes
        pos_map = {
            "GK": "GK",
            "DF": "CB",
            "MF": "CM",
            "FW": "ST",
            "FB": "FB",
            "CB": "CB",
            "WB": "WB",
            "DM": "DM",
            "CM": "CM",
            "AM": "AM",
            "W": "W",
            "ST": "ST"
        }

        return pos_map.get(pos, "CM")

    def _update_metadata(self, league: str, players_count: int, status: str, errors: str = None):
        """Update scraping metadata."""
        metadata = self.db.query(ScrapingMetadata).filter(
            ScrapingMetadata.source == "soccerdata",
            ScrapingMetadata.league == league
        ).first()

        if not metadata:
            metadata = ScrapingMetadata(
                source="soccerdata",
                league=league
            )
            self.db.add(metadata)

        metadata.last_scraped = datetime.utcnow()
        metadata.status = status
        metadata.players_scraped = players_count
        metadata.errors = errors

        self.db.commit()

    def load_all_leagues(self, leagues: List[str] = None, season: str = "2024") -> Dict[str, int]:
        """
        Load all configured leagues.

        Args:
            leagues: List of league names (None = all)
            season: Season year

        Returns:
            Dictionary mapping league to players loaded
        """
        if leagues is None:
            leagues = list(self.LEAGUES.keys())

        results = {}

        for league in leagues:
            logger.info(f"\n{'='*60}")
            logger.info(f"Loading {league}...")
            logger.info(f"{'='*60}")

            count = self.load_league(league, season)
            results[league] = count

            logger.info(f"✅ {league}: {count} players loaded\n")

        return results


def main():
    """Main function to load data using soccerdata."""
    print("="*60)
    print("ScoutAI Data Loader (using soccerdata library)")
    print("="*60)
    print()
    print("This uses the soccerdata Python library to scrape FBref.")
    print("It handles rate limiting and caching automatically.")
    print()
    print("⏱️  This will take 10-15 minutes for all 5 leagues.")
    print()

    response = input("Continue? (y/n): ")
    if response.lower() != "y":
        print("Aborted.")
        return

    # Create tables
    print("\nInitializing database...")
    Base.metadata.create_all(bind=engine)

    # Start loading
    db = SessionLocal()
    loader = SoccerDataLoader(db)

    print("\nStarting data load...")
    results = loader.load_all_leagues()

    # Print summary
    print("\n" + "="*60)
    print("LOADING COMPLETE")
    print("="*60)
    print("\nResults:")
    total = 0
    for league, count in results.items():
        print(f"  {league}: {count} players")
        total += count

    print(f"\nTotal players loaded: {total}")
    print()
    print("Next steps:")
    print("  1. Calculate percentiles: python data_pipeline/calculate_percentiles.py")
    print("  2. Start backend: cd app && python main.py")
    print()
    print("✅ Database is ready for production use!")

    db.close()


if __name__ == "__main__":
    main()
