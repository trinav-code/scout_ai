"""
Calculate and cache percentile rankings for all players.
This enables comparative analysis and helps identify outliers.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from typing import Dict, List
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import SessionLocal
from app.models import Player, PlayerStats

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PercentileCalculator:
    """Calculate percentile rankings for player statistics."""

    def __init__(self, db: Session):
        """Initialize calculator."""
        self.db = db

    def calculate_percentile(self, value: float, all_values: List[float]) -> float:
        """
        Calculate percentile rank for a value within a distribution.

        Args:
            value: The value to rank
            all_values: All values in the distribution

        Returns:
            Percentile (0-100)
        """
        if not all_values or value is None:
            return 0.0

        # Remove None values and convert to numpy array
        valid_values = [v for v in all_values if v is not None]

        if not valid_values:
            return 0.0

        # Calculate percentile using numpy
        percentile = (np.sum(np.array(valid_values) < value) / len(valid_values)) * 100

        return round(percentile, 1)

    def calculate_for_position(
        self,
        position: str,
        season: str = "2024-25",
        min_minutes: int = 900
    ) -> int:
        """
        Calculate percentiles for all players in a position.

        Args:
            position: Position code (CB, FB, DM, CM, AM, W, ST)
            season: Season to calculate for
            min_minutes: Minimum minutes played to include

        Returns:
            Number of players updated
        """
        logger.info(f"Calculating percentiles for {position} players...")

        # Get all players in position with sufficient playing time
        players_stats = (
            self.db.query(Player, PlayerStats)
            .join(PlayerStats, Player.player_id == PlayerStats.player_id)
            .filter(
                Player.position == position,
                PlayerStats.season == season,
                PlayerStats.minutes >= min_minutes
            )
            .all()
        )

        if not players_stats:
            logger.warning(f"No players found for {position}")
            return 0

        logger.info(f"Found {len(players_stats)} {position} players")

        # Extract per-90 statistics for all players
        all_stats = {
            "progressive_passes": [],
            "tackles_interceptions": [],
            "progressive_carries": [],
            "shot_creating_actions": [],
            "pass_completion": [],
            "goals_assists": []
        }

        for player, stats in players_stats:
            minutes = max(stats.minutes, 1)

            all_stats["progressive_passes"].append(
                (stats.progressive_passes / minutes) * 90
            )
            all_stats["tackles_interceptions"].append(
                ((stats.tackles + stats.interceptions) / minutes) * 90
            )
            all_stats["progressive_carries"].append(
                (stats.progressive_carries / minutes) * 90
            )
            all_stats["shot_creating_actions"].append(
                (stats.shot_creating_actions / minutes) * 90
            )
            all_stats["pass_completion"].append(
                stats.pass_completion_pct
            )
            all_stats["goals_assists"].append(
                ((stats.goals + stats.assists) / minutes) * 90
            )

        # Calculate percentiles for each player
        updated = 0
        for player, stats in players_stats:
            minutes = max(stats.minutes, 1)

            # Calculate per-90 stats
            prog_passes_per90 = (stats.progressive_passes / minutes) * 90
            tackles_int_per90 = ((stats.tackles + stats.interceptions) / minutes) * 90
            prog_carries_per90 = (stats.progressive_carries / minutes) * 90
            sca_per90 = (stats.shot_creating_actions / minutes) * 90
            pass_comp = stats.pass_completion_pct
            goals_assists_per90 = ((stats.goals + stats.assists) / minutes) * 90

            # Calculate percentiles
            stats.percentile_progressive_passes = self.calculate_percentile(
                prog_passes_per90,
                all_stats["progressive_passes"]
            )
            stats.percentile_tackles_interceptions = self.calculate_percentile(
                tackles_int_per90,
                all_stats["tackles_interceptions"]
            )
            stats.percentile_progressive_carries = self.calculate_percentile(
                prog_carries_per90,
                all_stats["progressive_carries"]
            )
            stats.percentile_shot_creating_actions = self.calculate_percentile(
                sca_per90,
                all_stats["shot_creating_actions"]
            )
            stats.percentile_pass_completion = self.calculate_percentile(
                pass_comp,
                all_stats["pass_completion"]
            )
            stats.percentile_goals_assists = self.calculate_percentile(
                goals_assists_per90,
                all_stats["goals_assists"]
            )

            updated += 1

            # Commit every 50 players
            if updated % 50 == 0:
                self.db.commit()
                logger.info(f"Updated {updated} players...")

        # Final commit
        self.db.commit()
        logger.info(f"✅ Calculated percentiles for {updated} {position} players")

        return updated

    def calculate_all_positions(
        self,
        season: str = "2024-25",
        min_minutes: int = 900
    ) -> Dict[str, int]:
        """
        Calculate percentiles for all positions.

        Args:
            season: Season to calculate for
            min_minutes: Minimum minutes to include

        Returns:
            Dictionary mapping position to players updated
        """
        positions = ["GK", "CB", "FB", "WB", "DM", "CM", "AM", "W", "ST"]
        results = {}

        logger.info(f"\n{'='*60}")
        logger.info(f"Calculating Percentiles for Season {season}")
        logger.info(f"{'='*60}\n")

        for position in positions:
            count = self.calculate_for_position(position, season, min_minutes)
            results[position] = count

        return results


def main():
    """Main function to calculate percentiles."""
    print("="*60)
    print("ScoutAI Percentile Calculator")
    print("="*60)
    print("\nThis will calculate percentile rankings for all players")
    print("based on their per-90 statistics compared to position peers.")
    print("\nThis enables comparative analysis and helps identify outliers.\n")

    response = input("Continue? (y/n): ")
    if response.lower() != "y":
        print("Aborted.")
        return

    db = SessionLocal()
    calculator = PercentileCalculator(db)

    # Calculate for all positions
    results = calculator.calculate_all_positions()

    # Print summary
    print("\n" + "="*60)
    print("PERCENTILE CALCULATION COMPLETE")
    print("="*60)
    print("\nResults:")
    total = 0
    for position, count in results.items():
        print(f"  {position}: {count} players")
        total += count

    print(f"\nTotal players updated: {total}")
    print("\n✅ Percentiles calculated and cached!")

    db.close()


if __name__ == "__main__":
    main()
