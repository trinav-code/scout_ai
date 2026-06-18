"""
Load FBref data from Kaggle dataset.
Alternative to scraping when FBref blocks requests.

Dataset: https://www.kaggle.com/datasets/soulcelestia/fbref-data
Instructions: Download CSV files from Kaggle and place in data_pipeline/kaggle_data/
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import logging
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models import Player, PlayerStats, Team
from data_pipeline.config.team_classifications import get_team_tier, is_big_club

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KaggleDataLoader:
    """Load FBref data from Kaggle CSV files."""

    def __init__(self, db: Session):
        """Initialize loader."""
        self.db = db
        self.data_dir = Path(__file__).parent / "kaggle_data"

    def load_from_csv(self, csv_file: str, league: str, season: str = "2024-25") -> int:
        """
        Load player data from Kaggle CSV file.

        Args:
            csv_file: Path to CSV file
            league: League name
            season: Season string

        Returns:
            Number of players loaded
        """
        logger.info(f"Loading {league} data from {csv_file}...")

        try:
            df = pd.read_csv(csv_file)
            logger.info(f"Read {len(df)} rows from CSV")

            players_loaded = 0

            for _, row in df.iterrows():
                try:
                    # Extract player info
                    player_name = row.get("Player", row.get("player", "Unknown"))
                    team_name = row.get("Squad", row.get("team", "Unknown"))

                    # Parse age
                    age_str = str(row.get("Age", row.get("age", "25")))
                    age = int(age_str.split("-")[0]) if "-" in age_str else int(age_str)

                    # Parse position
                    position = row.get("Pos", row.get("position", "CM"))
                    if "," in position:
                        position = position.split(",")[0]  # Take first if multiple
                    position = self._normalize_position(position)

                    nationality = row.get("Nation", row.get("nationality", ""))
                    if nationality and len(nationality) > 3:
                        nationality = nationality.split(" ")[-1]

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

                    # Create stats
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

                    # Load stats from CSV (flexible column names)
                    stats.matches_played = int(row.get("MP", row.get("matches", 0)))
                    stats.starts = int(row.get("Starts", row.get("starts", 0)))
                    stats.minutes = int(row.get("Min", row.get("minutes", row.get("90s", 0))))

                    # If minutes given as "90s", convert
                    if stats.minutes < 100:  # Likely in 90s format
                        stats.minutes = int(stats.minutes * 90)

                    # Scoring
                    stats.goals = int(row.get("Gls", row.get("goals", 0)))
                    stats.assists = int(row.get("Ast", row.get("assists", 0)))
                    stats.xg = float(row.get("xG", row.get("xg", 0)))
                    stats.xg_assist = float(row.get("xAG", row.get("xa", row.get("xg_assist", 0))))

                    # Passing
                    stats.passes_completed = int(row.get("Cmp", row.get("passes_completed", 0)))
                    stats.passes_attempted = int(row.get("Att", row.get("passes_attempted", 0)))
                    stats.pass_completion_pct = float(row.get("Cmp%", row.get("pass_pct", 0)))
                    stats.progressive_passes = int(row.get("PrgP", row.get("progressive_passes", 0)))
                    stats.key_passes = int(row.get("KP", row.get("key_passes", 0)))

                    # Progressive actions
                    stats.progressive_carries = int(row.get("PrgC", row.get("progressive_carries", 0)))

                    # Creation
                    stats.shot_creating_actions = int(row.get("SCA", row.get("sca", 0)))
                    stats.goal_creating_actions = int(row.get("GCA", row.get("gca", 0)))

                    # Defensive
                    stats.tackles = int(row.get("Tkl", row.get("tackles", 0)))
                    stats.interceptions = int(row.get("Int", row.get("interceptions", 0)))
                    stats.blocks = int(row.get("Blocks", row.get("blocks", 0)))
                    stats.clearances = int(row.get("Clr", row.get("clearances", 0)))

                    # Possession
                    stats.touches = int(row.get("Touches", row.get("touches", 0)))
                    stats.dribbles_completed = int(row.get("Succ", row.get("successful_dribbles", 0)))
                    stats.carries = int(row.get("Carries", row.get("carries", 0)))

                    # Discipline
                    stats.yellow_cards = int(row.get("CrdY", row.get("yellow_cards", 0)))
                    stats.red_cards = int(row.get("CrdR", row.get("red_cards", 0)))

                    players_loaded += 1

                    if players_loaded % 50 == 0:
                        self.db.commit()
                        logger.info(f"Loaded {players_loaded} players...")

                except Exception as e:
                    logger.error(f"Error loading player {row.get('Player', 'Unknown')}: {e}")
                    continue

            self.db.commit()
            logger.info(f"✅ Successfully loaded {players_loaded} players from {league}")
            return players_loaded

        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            return 0

    def _normalize_position(self, position: str) -> str:
        """Normalize position code."""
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
        return pos_map.get(position.upper(), "CM")


def main():
    """Main function to load Kaggle data."""
    print("="*60)
    print("ScoutAI Kaggle Data Loader")
    print("="*60)
    print()
    print("This loads FBref data from Kaggle CSV files.")
    print()
    print("Setup:")
    print("1. Download data from: https://www.kaggle.com/datasets/soulcelestia/fbref-data")
    print("2. Place CSV files in: backend/data_pipeline/kaggle_data/")
    print("3. Run this script")
    print()

    data_dir = Path(__file__).parent / "kaggle_data"

    if not data_dir.exists():
        print(f"❌ Data directory not found: {data_dir}")
        print()
        print("Please create the directory and add CSV files:")
        print(f"  mkdir -p {data_dir}")
        print("  # Download CSVs from Kaggle and place them here")
        return

    csv_files = list(data_dir.glob("*.csv"))

    if not csv_files:
        print(f"❌ No CSV files found in {data_dir}")
        print()
        print("Please download CSV files from Kaggle and place them in:")
        print(f"  {data_dir}")
        return

    print(f"Found {len(csv_files)} CSV files:")
    for f in csv_files:
        print(f"  - {f.name}")
    print()

    response = input("Continue loading? (y/n): ")
    if response.lower() != "y":
        print("Aborted.")
        return

    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    loader = KaggleDataLoader(db)

    total = 0
    for csv_file in csv_files:
        # Try to infer league from filename
        filename = csv_file.stem.lower()
        if "premier" in filename or "epl" in filename:
            league = "Premier League"
        elif "la_liga" in filename or "laliga" in filename:
            league = "La Liga"
        elif "bundesliga" in filename:
            league = "Bundesliga"
        elif "serie" in filename:
            league = "Serie A"
        elif "ligue" in filename:
            league = "Ligue 1"
        else:
            print(f"\n⚠️  Could not infer league from {csv_file.name}")
            league = input("Enter league name (Premier League/La Liga/etc.): ")

        count = loader.load_from_csv(str(csv_file), league)
        total += count

    print()
    print("="*60)
    print("LOADING COMPLETE")
    print("="*60)
    print(f"Total players loaded: {total}")
    print()
    print("Next steps:")
    print("  1. Calculate percentiles: python data_pipeline/calculate_percentiles.py")
    print("  2. Start backend: cd app && python main.py")

    db.close()


if __name__ == "__main__":
    main()
