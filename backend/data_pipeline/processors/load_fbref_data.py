"""
Load FBref scraped data into PostgreSQL database.
Maps FBref columns to our database schema.
"""

import pandas as pd
import logging
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import text

import sys
sys.path.append("../..")

from app.database import SessionLocal, engine
from app.models import Player, PlayerStats, Team, ScrapingMetadata

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FBrefDataLoader:
    """Load FBref data into database."""

    # Position mapping from FBref to our standardized codes
    POSITION_MAP = {
        "GK": "GK",
        "DF": "CB",  # Default defender to CB
        "DF,MF": "DM",  # Defender/Midfielder hybrid = DM
        "DF,FW": "FB",  # Attacking defender = Fullback
        "MF": "CM",  # Default midfielder to CM
        "MF,DF": "DM",  # Defensive midfielder
        "MF,FW": "AM",  # Attacking midfielder
        "FW": "ST",  # Default forward to Striker
        "FW,MF": "W",  # Forward/Midfielder = Winger
        "FW,DF": "W",  # Rare but happens
    }

    def __init__(self, db: Session):
        """
        Initialize loader with database session.

        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def map_position(self, fbref_position: str) -> str:
        """
        Map FBref position to our standardized codes.

        Args:
            fbref_position: Position string from FBref

        Returns:
            Standardized position code
        """
        if not fbref_position or pd.isna(fbref_position):
            return "CM"  # Default

        # Clean position string
        pos = str(fbref_position).strip().upper()

        # Direct mapping
        if pos in self.POSITION_MAP:
            return self.POSITION_MAP[pos]

        # Fuzzy matching
        if "GK" in pos:
            return "GK"
        elif "FW" in pos and "MF" not in pos:
            return "ST"
        elif "MF" in pos and "FW" in pos:
            return "AM"
        elif "DF" in pos and "MF" in pos:
            return "DM"
        elif "DF" in pos:
            return "CB"
        elif "MF" in pos:
            return "CM"
        else:
            return "CM"  # Default fallback

    def parse_age(self, age_str: str) -> Optional[int]:
        """
        Parse age from FBref format (e.g., "23-145" means 23 years, 145 days).

        Args:
            age_str: Age string from FBref

        Returns:
            Integer age in years
        """
        if not age_str or pd.isna(age_str):
            return None

        try:
            # Split on dash and take first part
            age_parts = str(age_str).split("-")
            return int(age_parts[0])
        except (ValueError, IndexError):
            return None

    def load_players_and_stats(self, csv_file: str, league: str = "Premier League") -> dict:
        """
        Load players and their stats from CSV into database.

        Args:
            csv_file: Path to CSV file with scraped data
            league: League name

        Returns:
            Dictionary with loading statistics
        """
        logger.info(f"Loading data from {csv_file}...")

        # Read CSV
        df = pd.read_csv(csv_file)
        logger.info(f"Loaded {len(df)} rows from CSV")

        stats = {
            "players_added": 0,
            "players_updated": 0,
            "stats_added": 0,
            "errors": []
        }

        # Process each player
        for idx, row in df.iterrows():
            try:
                # Extract player info
                player_name = row.get("player", row.get("Player", "Unknown"))
                if player_name == "Unknown" or pd.isna(player_name):
                    continue

                team_name = row.get("squad", row.get("Squad", "Unknown"))
                position_raw = row.get("pos", row.get("Pos", "MF"))
                age_raw = row.get("age", row.get("Age"))
                nationality = row.get("nation", row.get("Nation", "Unknown"))

                # Clean nationality (remove country codes like "ENG ")
                if isinstance(nationality, str) and len(nationality) > 3:
                    nationality = nationality[4:].strip() if " " in nationality else nationality

                # Parse age
                age = self.parse_age(age_raw)

                # Map position
                position = self.map_position(position_raw)

                # Check if player exists
                existing_player = self.db.query(Player).filter(
                    Player.name == player_name,
                    Player.current_team == team_name
                ).first()

                if existing_player:
                    # Update existing player
                    existing_player.age = age
                    existing_player.position = position
                    existing_player.league = league
                    existing_player.nationality = nationality
                    existing_player.updated_at = datetime.utcnow()
                    player = existing_player
                    stats["players_updated"] += 1
                else:
                    # Create new player
                    player = Player(
                        name=player_name,
                        current_team=team_name,
                        league=league,
                        position=position,
                        age=age,
                        nationality=nationality,
                    )
                    self.db.add(player)
                    self.db.flush()  # Get player_id
                    stats["players_added"] += 1

                # Extract stats (map FBref columns to our schema)
                player_stat = PlayerStats(
                    player_id=player.player_id,
                    season="2024-25",
                    competition=league,
                    team=team_name,

                    # Playing time
                    matches_played=int(row.get("matches_played", row.get("games", row.get("mp", 0)))),
                    starts=int(row.get("starts", row.get("starts_playing_time", 0))),
                    minutes=int(row.get("minutes", row.get("min", 0))),

                    # Scoring
                    goals=int(row.get("goals", row.get("gls", 0))),
                    assists=int(row.get("assists", row.get("ast", 0))),
                    non_penalty_goals=int(row.get("non_penalty_goals", row.get("npg", 0))),
                    penalty_kicks_made=int(row.get("penalty_kicks_made", row.get("pk", 0))),
                    xg=float(row.get("xg", row.get("xg_expected", 0))),
                    non_penalty_xg=float(row.get("non_penalty_xg", row.get("npxg", 0))),
                    xg_assist=float(row.get("xg_assist", row.get("xag", row.get("xa", 0)))),

                    # Shooting
                    shots_total=int(row.get("shots_total", row.get("sh", 0))),
                    shots_on_target=int(row.get("shots_on_target", row.get("sot", 0))),
                    shots_on_target_pct=float(row.get("shots_on_target_pct", row.get("sot%", 0))),

                    # Passing
                    passes_completed=int(row.get("passes_completed", row.get("cmp", 0))),
                    passes_attempted=int(row.get("passes_attempted", row.get("att_passes", row.get("att", 0)))),
                    pass_completion_pct=float(row.get("pass_completion_pct", row.get("cmp%", 0))),
                    progressive_passes=int(row.get("progressive_passes", row.get("prgp", 0))),
                    key_passes=int(row.get("key_passes", row.get("kp", 0))),
                    passes_into_final_third=int(row.get("passes_into_final_third", row.get("1/3", 0))),
                    passes_into_penalty_area=int(row.get("passes_into_penalty_area", row.get("ppa", 0))),
                    crosses=int(row.get("crosses", row.get("crs", 0))),

                    # Progressive
                    progressive_carries=int(row.get("progressive_carries", row.get("prgc", 0))),
                    progressive_passes_received=int(row.get("progressive_passes_received", row.get("prgr", 0))),

                    # Creation
                    shot_creating_actions=int(row.get("shot_creating_actions", row.get("sca", 0))),
                    goal_creating_actions=int(row.get("goal_creating_actions", row.get("gca", 0))),

                    # Defensive
                    tackles=int(row.get("tackles", row.get("tkl", 0))),
                    tackles_won=int(row.get("tackles_won", row.get("tklw", 0))),
                    interceptions=int(row.get("interceptions", row.get("int", 0))),
                    blocks=int(row.get("blocks", row.get("blocks_blocks", 0))),
                    clearances=int(row.get("clearances", row.get("clr", 0))),
                    aerials_won=int(row.get("aerials_won", row.get("won_aerials", 0))),
                    aerials_lost=int(row.get("aerials_lost", row.get("lost_aerials", 0))),

                    # Possession
                    touches=int(row.get("touches", row.get("touches_touches", 0))),
                    touches_att_3rd=int(row.get("touches_att_3rd", row.get("att_3rd_touches", 0))),
                    touches_att_pen_area=int(row.get("touches_att_pen_area", row.get("att_pen_touches", 0))),
                    dribbles_completed=int(row.get("dribbles_completed", row.get("succ_dribbles", 0))),
                    dribbles_attempted=int(row.get("dribbles_attempted", row.get("att_dribbles", 0))),
                    carries=int(row.get("carries", row.get("carries_carries", 0))),
                    carry_distance=int(row.get("carry_distance", row.get("totdist_carries", 0))),
                    carry_progressive_distance=int(row.get("carry_progressive_distance", row.get("prgdist_carries", 0))),

                    # Discipline
                    yellow_cards=int(row.get("yellow_cards", row.get("crdy", 0))),
                    red_cards=int(row.get("red_cards", row.get("crdr", 0))),
                    fouls_committed=int(row.get("fouls_committed", row.get("fls", 0))),
                )

                # Check if stats already exist for this player/season/competition
                existing_stats = self.db.query(PlayerStats).filter(
                    PlayerStats.player_id == player.player_id,
                    PlayerStats.season == "2024-25",
                    PlayerStats.competition == league
                ).first()

                if existing_stats:
                    # Update existing stats
                    for key, value in player_stat.__dict__.items():
                        if key not in ["_sa_instance_state", "stat_id", "created_at"]:
                            setattr(existing_stats, key, value)
                else:
                    # Add new stats
                    self.db.add(player_stat)
                    stats["stats_added"] += 1

            except Exception as e:
                logger.error(f"Error processing row {idx} ({player_name}): {e}")
                stats["errors"].append(f"Row {idx}: {str(e)}")
                continue

        # Commit all changes
        try:
            self.db.commit()
            logger.info(f"Successfully committed {stats['players_added']} new players and {stats['stats_added']} stat records")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error committing to database: {e}")
            stats["errors"].append(f"Commit error: {str(e)}")

        # Update scraping metadata
        metadata = ScrapingMetadata(
            source="fbref",
            league=league,
            last_scraped=datetime.utcnow(),
            status="success" if not stats["errors"] else "partial",
            players_scraped=stats["players_added"] + stats["players_updated"],
            errors="; ".join(stats["errors"][:5]) if stats["errors"] else None
        )
        self.db.merge(metadata)
        self.db.commit()

        return stats


def main():
    """Main function to load data."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python load_fbref_data.py <csv_file> [league_name]")
        sys.exit(1)

    csv_file = sys.argv[1]
    league = sys.argv[2] if len(sys.argv) > 2 else "Premier League"

    # Create database session
    db = SessionLocal()

    try:
        loader = FBrefDataLoader(db)
        stats = loader.load_players_and_stats(csv_file, league)

        print(f"\n{'='*60}")
        print(f"Data Loading Complete!")
        print(f"{'='*60}")
        print(f"Players added: {stats['players_added']}")
        print(f"Players updated: {stats['players_updated']}")
        print(f"Stats added: {stats['stats_added']}")
        print(f"Errors: {len(stats['errors'])}")

        if stats['errors']:
            print(f"\nFirst few errors:")
            for error in stats['errors'][:5]:
                print(f"  - {error}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
