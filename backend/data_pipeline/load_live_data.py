"""
Load live player data from FBref into database.
Replaces sample data with real, current season statistics.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from datetime import datetime
from typing import Dict, List
import pandas as pd
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models import Player, PlayerStats, Team, ScrapingMetadata, Base
from data_pipeline.scrapers.fbref_scraper import FBrefScraper
from data_pipeline.config.team_classifications import get_team_tier, is_big_club

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LiveDataLoader:
    """Load and update live player data from FBref."""

    # Position mapping from FBref notation to our codes
    POSITION_MAP = {
        "GK": "GK",
        "DF": "CB",  # Default defender to CB
        "DF,MF": "DM",
        "MF": "CM",  # Default midfielder to CM
        "MF,FW": "AM",
        "FW": "ST",  # Default forward to ST
        "FW,MF": "AM",
        "DF,FW": "FB"
    }

    def __init__(self, db: Session):
        """Initialize loader."""
        self.db = db
        self.scraper = FBrefScraper(delay_seconds=6)  # Increased to avoid rate limiting

    def infer_position(self, fbref_position: str, player_name: str) -> str:
        """
        Infer detailed position from FBref position notation.

        Args:
            fbref_position: Position string from FBref (e.g., "DF,MF")
            player_name: Player name for logging

        Returns:
            Position code (GK, CB, FB, DM, CM, AM, W, ST)
        """
        if not fbref_position or pd.isna(fbref_position):
            logger.warning(f"Missing position for {player_name}, defaulting to CM")
            return "CM"

        pos = str(fbref_position).strip().upper()

        # Direct mappings
        if pos in self.POSITION_MAP:
            return self.POSITION_MAP[pos]

        # More complex inference
        if "GK" in pos:
            return "GK"
        elif "DF" in pos and "FW" not in pos:
            # Pure defenders - need more logic for FB vs CB
            # For now, default to CB (can enhance with more data)
            return "CB"
        elif "FW" in pos and "DF" not in pos and "MF" not in pos:
            return "ST"
        elif "MF" in pos and "FW" not in pos and "DF" not in pos:
            return "CM"

        logger.warning(f"Could not map position '{pos}' for {player_name}, defaulting to CM")
        return "CM"

    def load_league(self, league: str, season: str = "2024-2025") -> int:
        """
        Load all players and stats for a league.

        Args:
            league: League name (must be in FBrefScraper.COMPETITIONS)
            season: Season string (default: "2024-2025")

        Returns:
            Number of players loaded
        """
        logger.info(f"Loading {league} data for season {season}...")

        try:
            # Scrape all stat tables
            stat_dfs = self.scraper.scrape_all_stats(
                league=league,
                season=season,
                stat_types=["stats", "shooting", "passing", "gca", "defense", "possession"]
            )

            if not stat_dfs:
                logger.error(f"No data scraped for {league}")
                return 0

            # Merge all stat tables
            logger.info("Merging stat tables...")
            merged_df = self.scraper.merge_stat_tables(stat_dfs)

            if merged_df.empty:
                logger.error("Merged dataframe is empty")
                return 0

            # Clean data
            logger.info("Cleaning data...")
            cleaned_df = self.scraper.clean_and_standardize(merged_df)

            # Load into database
            logger.info(f"Loading {len(cleaned_df)} players into database...")
            players_loaded = self._load_dataframe(cleaned_df, league, season)

            # Update scraping metadata
            self._update_metadata(league, players_loaded, "success")

            logger.info(f"Successfully loaded {players_loaded} players from {league}")
            return players_loaded

        except Exception as e:
            logger.error(f"Error loading {league}: {e}", exc_info=True)
            self._update_metadata(league, 0, "error", str(e))
            return 0

    def _load_dataframe(self, df: pd.DataFrame, league: str, season: str) -> int:
        """Load cleaned dataframe into database."""
        players_loaded = 0
        season_short = season.replace("-", "-")[:7]  # "2024-2025" -> "2024-25"

        for _, row in df.iterrows():
            try:
                # Extract player info
                player_name = row.get("player", "Unknown")
                team_name = row.get("squad", "Unknown")
                age_str = str(row.get("age", "25-0"))
                age = int(age_str.split("-")[0]) if "-" in age_str else 25

                position_raw = row.get("pos", "MF")
                position = self.infer_position(position_raw, player_name)

                nationality = row.get("nation", "")
                if nationality and len(nationality) > 3:
                    nationality = nationality.split(" ")[-1]  # Get last word (country code)

                # Check if player exists (by name + team + league)
                player = self.db.query(Player).filter(
                    Player.name == player_name,
                    Player.current_team == team_name,
                    Player.league == league
                ).first()

                if not player:
                    # Create new player
                    player = Player(
                        name=player_name,
                        age=age,
                        nationality=nationality,
                        position=position,
                        current_team=team_name,
                        league=league,
                        international_caps=0  # Will be updated by separate scraper later
                    )
                    self.db.add(player)
                    self.db.flush()  # Get player_id
                else:
                    # Update existing player
                    player.age = age
                    player.position = position
                    player.updated_at = datetime.utcnow()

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

                # Check if stats exist for this season
                stats = self.db.query(PlayerStats).filter(
                    PlayerStats.player_id == player.player_id,
                    PlayerStats.season == season_short,
                    PlayerStats.competition == league
                ).first()

                if not stats:
                    stats = PlayerStats(
                        player_id=player.player_id,
                        season=season_short,
                        competition=league,
                        team=team_name
                    )
                    self.db.add(stats)

                # Update stats (safely handle missing columns)
                stats.matches_played = int(row.get("matches", row.get("mp", 0)))
                stats.starts = int(row.get("starts", 0))
                stats.minutes = int(row.get("minutes", row.get("min", 0)))

                # Scoring
                stats.goals = int(row.get("goals", row.get("gls", 0)))
                stats.assists = int(row.get("assists", row.get("ast", 0)))
                stats.non_penalty_goals = int(row.get("non_penalty_goals", stats.goals))
                stats.xg = float(row.get("xg", 0))
                stats.non_penalty_xg = float(row.get("npxg", row.get("non_penalty_xg", stats.xg)))
                stats.xg_assist = float(row.get("xag", row.get("xa", row.get("xg_assist", 0))))

                # Shooting
                stats.shots_total = int(row.get("shots", row.get("sh", 0)))
                stats.shots_on_target = int(row.get("shots_on_target", row.get("sot", 0)))

                # Passing
                stats.passes_completed = int(row.get("passes_completed", row.get("cmp", 0)))
                stats.passes_attempted = int(row.get("passes_attempted", row.get("att", 0)))
                stats.pass_completion_pct = float(row.get("pass_completion_pct", row.get("cmp%", 0)))
                stats.progressive_passes = int(row.get("progressive_passes", row.get("prgp", 0)))
                stats.key_passes = int(row.get("key_passes", row.get("kp", 0)))
                stats.passes_into_final_third = int(row.get("passes_into_final_third", row.get("1/3", 0)))
                stats.passes_into_penalty_area = int(row.get("passes_into_penalty_area", row.get("ppa", 0)))

                # Progressive actions
                stats.progressive_carries = int(row.get("progressive_carries", row.get("prgc", 0)))

                # Creation
                stats.shot_creating_actions = int(row.get("shot_creating_actions", row.get("sca", 0)))
                stats.goal_creating_actions = int(row.get("goal_creating_actions", row.get("gca", 0)))

                # Defensive
                stats.tackles = int(row.get("tackles", row.get("tkl", 0)))
                stats.tackles_won = int(row.get("tackles_won", row.get("tklw", 0)))
                stats.interceptions = int(row.get("interceptions", row.get("int", 0)))
                stats.blocks = int(row.get("blocks", row.get("blocks", 0)))
                stats.clearances = int(row.get("clearances", row.get("clr", 0)))

                # Possession
                stats.touches = int(row.get("touches", row.get("touches", 0)))
                stats.dribbles_completed = int(row.get("dribbles_completed", row.get("succ", 0)))
                stats.dribbles_attempted = int(row.get("dribbles_attempted", row.get("att_dribbles", 0)))
                stats.carries = int(row.get("carries", row.get("carries", 0)))

                # Discipline
                stats.yellow_cards = int(row.get("yellow_cards", row.get("crdy", 0)))
                stats.red_cards = int(row.get("red_cards", row.get("crdr", 0)))

                players_loaded += 1

                # Commit every 50 players to avoid memory issues
                if players_loaded % 50 == 0:
                    self.db.commit()
                    logger.info(f"Loaded {players_loaded} players...")

            except Exception as e:
                logger.error(f"Error loading player {row.get('player', 'Unknown')}: {e}")
                continue

        # Final commit
        self.db.commit()
        return players_loaded

    def _update_metadata(self, league: str, players_count: int, status: str, errors: str = None):
        """Update scraping metadata."""
        metadata = self.db.query(ScrapingMetadata).filter(
            ScrapingMetadata.source == "fbref",
            ScrapingMetadata.league == league
        ).first()

        if not metadata:
            metadata = ScrapingMetadata(
                source="fbref",
                league=league
            )
            self.db.add(metadata)

        metadata.last_scraped = datetime.utcnow()
        metadata.status = status
        metadata.players_scraped = players_count
        metadata.errors = errors

        self.db.commit()

    def load_all_leagues(self, leagues: List[str] = None) -> Dict[str, int]:
        """
        Load all configured leagues.

        Args:
            leagues: List of league names (None = all top-5 leagues)

        Returns:
            Dictionary mapping league to players loaded
        """
        if leagues is None:
            leagues = [
                "Premier League",
                "La Liga",
                "Bundesliga",
                "Serie A",
                "Ligue 1"
            ]

        results = {}

        for league in leagues:
            logger.info(f"\n{'='*60}")
            logger.info(f"Loading {league}...")
            logger.info(f"{'='*60}")

            count = self.load_league(league)
            results[league] = count

            logger.info(f"✅ {league}: {count} players loaded\n")

        return results


def main():
    """Main function to load live data."""
    print("="*60)
    print("ScoutAI Live Data Loader")
    print("="*60)
    print("\nThis will scrape current season data from FBref")
    print("and load it into your database.")
    print("\n⚠️  WARNING: This will take 10-15 minutes due to rate limiting.")
    print("FBref is a free resource - we must be respectful with requests.\n")

    response = input("Continue? (y/n): ")
    if response.lower() != "y":
        print("Aborted.")
        return

    # Create tables if they don't exist
    print("\nInitializing database...")
    Base.metadata.create_all(bind=engine)

    # Start loading
    db = SessionLocal()
    loader = LiveDataLoader(db)

    # Load all top-5 leagues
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
    print("\n✅ Database is ready for production use!")

    db.close()


if __name__ == "__main__":
    main()
