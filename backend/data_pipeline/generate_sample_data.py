"""
Generate sample player data for testing ScoutAI.
Creates realistic-looking data with proper distributions.
"""

import pandas as pd
import random
import numpy as np
from datetime import datetime, timedelta

# Set random seed for reproducibility
random.seed(42)
np.random.seed(42)

# Premier League teams
PL_TEAMS = [
    "Arsenal", "Aston Villa", "Bournemouth", "Brentford", "Brighton",
    "Chelsea", "Crystal Palace", "Everton", "Fulham", "Liverpool",
    "Luton Town", "Manchester City", "Manchester United", "Newcastle United",
    "Nottingham Forest", "Sheffield United", "Tottenham", "West Ham", "Wolverhampton"
]

# Player first names and last names for variety
FIRST_NAMES = [
    "James", "John", "Robert", "Michael", "David", "William", "Joseph", "Thomas",
    "Lucas", "Alex", "Sam", "Ben", "Jack", "Harry", "Oliver", "George",
    "Mohamed", "Kevin", "Bruno", "Marcus", "Phil", "Raheem", "Bukayo", "Martin"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Rodriguez",
    "Martinez", "Silva", "Santos", "Henderson", "Walker", "Sterling", "Kane",
    "Salah", "De Bruyne", "Fernandes", "Rashford", "Foden", "Saka", "Odegaard"
]

NATIONALITIES = [
    "England", "Spain", "Brazil", "France", "Germany", "Argentina", "Portugal",
    "Netherlands", "Belgium", "Italy", "Uruguay", "Colombia", "Egypt", "Senegal"
]

POSITIONS = ["GK", "CB", "FB", "DM", "CM", "AM", "W", "ST"]

def generate_players(num_players=300):
    """Generate sample players with realistic distributions."""
    players = []

    for i in range(num_players):
        # Basic info
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        name = f"{first_name} {last_name} {i % 10}"  # Add number to ensure uniqueness

        position = random.choice(POSITIONS)
        team = random.choice(PL_TEAMS)
        nationality = random.choice(NATIONALITIES)
        age = random.randint(18, 35)

        # Playing time (some players have more minutes than others)
        # Top players: 2000+ minutes, Squad players: 900-2000, Subs: 450-900
        role = random.choices(["starter", "squad", "sub"], weights=[0.3, 0.4, 0.3])[0]

        if role == "starter":
            minutes = random.randint(1800, 2800)
            matches = random.randint(20, 35)
            starts = matches - random.randint(0, 3)
        elif role == "squad":
            minutes = random.randint(900, 1800)
            matches = random.randint(15, 30)
            starts = random.randint(5, 20)
        else:
            minutes = random.randint(450, 900)
            matches = random.randint(10, 20)
            starts = random.randint(2, 10)

        # Position-specific stat generation
        stats = generate_position_stats(position, minutes, age)

        player = {
            "Player": name,
            "Squad": team,
            "Nation": nationality,
            "Pos": position,
            "Age": f"{age}-{random.randint(0, 364)}",  # Age in days format
            "MP": matches,
            "Starts": starts,
            "Min": minutes,
            **stats
        }

        players.append(player)

    return pd.DataFrame(players)


def generate_position_stats(position, minutes, age):
    """Generate realistic stats based on position."""
    per90_factor = minutes / 90

    stats = {}

    # Scoring stats (position dependent)
    if position == "ST":
        stats["Gls"] = int(np.random.poisson(0.55 * per90_factor))
        stats["Ast"] = int(np.random.poisson(0.25 * per90_factor))
        stats["xG"] = round(np.random.gamma(2, 0.4) * per90_factor, 2)
        stats["xAG"] = round(np.random.gamma(1.5, 0.2) * per90_factor, 2)
        stats["npxG"] = round(stats["xG"] * 0.9, 2)
        stats["Sh"] = int(np.random.poisson(3.2 * per90_factor))
        stats["SoT"] = int(stats["Sh"] * 0.35)
        stats["SoT%"] = round(stats["SoT"] / max(stats["Sh"], 1) * 100, 1)

    elif position == "W":
        stats["Gls"] = int(np.random.poisson(0.35 * per90_factor))
        stats["Ast"] = int(np.random.poisson(0.35 * per90_factor))
        stats["xG"] = round(np.random.gamma(1.8, 0.3) * per90_factor, 2)
        stats["xAG"] = round(np.random.gamma(2, 0.25) * per90_factor, 2)
        stats["npxG"] = round(stats["xG"] * 0.95, 2)
        stats["Sh"] = int(np.random.poisson(2.5 * per90_factor))
        stats["SoT"] = int(stats["Sh"] * 0.32)
        stats["SoT%"] = round(stats["SoT"] / max(stats["Sh"], 1) * 100, 1)

    elif position in ["AM", "CM"]:
        stats["Gls"] = int(np.random.poisson(0.15 * per90_factor))
        stats["Ast"] = int(np.random.poisson(0.25 * per90_factor))
        stats["xG"] = round(np.random.gamma(1, 0.25) * per90_factor, 2)
        stats["xAG"] = round(np.random.gamma(1.5, 0.3) * per90_factor, 2)
        stats["npxG"] = round(stats["xG"] * 0.92, 2)
        stats["Sh"] = int(np.random.poisson(1.8 * per90_factor))
        stats["SoT"] = int(stats["Sh"] * 0.28)
        stats["SoT%"] = round(stats["SoT"] / max(stats["Sh"], 1) * 100, 1) if stats["Sh"] > 0 else 0

    else:  # Defenders
        stats["Gls"] = int(np.random.poisson(0.08 * per90_factor))
        stats["Ast"] = int(np.random.poisson(0.12 * per90_factor))
        stats["xG"] = round(np.random.gamma(0.8, 0.15) * per90_factor, 2)
        stats["xAG"] = round(np.random.gamma(0.8, 0.2) * per90_factor, 2)
        stats["npxG"] = round(stats["xG"] * 0.88, 2)
        stats["Sh"] = int(np.random.poisson(0.8 * per90_factor))
        stats["SoT"] = int(stats["Sh"] * 0.25)
        stats["SoT%"] = round(stats["SoT"] / max(stats["Sh"], 1) * 100, 1) if stats["Sh"] > 0 else 0

    # Passing stats
    if position == "GK":
        stats["Cmp"] = int(np.random.poisson(25 * per90_factor))
        stats["Att"] = int(stats["Cmp"] / 0.7)
        stats["Cmp%"] = round(stats["Cmp"] / max(stats["Att"], 1) * 100, 1)
        stats["PrgP"] = int(np.random.poisson(5 * per90_factor))
    elif position in ["CB", "DM"]:
        stats["Cmp"] = int(np.random.poisson(55 * per90_factor))
        stats["Att"] = int(stats["Cmp"] / 0.88)
        stats["Cmp%"] = round(stats["Cmp"] / max(stats["Att"], 1) * 100, 1)
        stats["PrgP"] = int(np.random.poisson(6 * per90_factor))
    elif position in ["CM", "AM"]:
        stats["Cmp"] = int(np.random.poisson(45 * per90_factor))
        stats["Att"] = int(stats["Cmp"] / 0.85)
        stats["Cmp%"] = round(stats["Cmp"] / max(stats["Att"], 1) * 100, 1)
        stats["PrgP"] = int(np.random.poisson(7 * per90_factor))
    else:  # Attackers
        stats["Cmp"] = int(np.random.poisson(30 * per90_factor))
        stats["Att"] = int(stats["Cmp"] / 0.78)
        stats["Cmp%"] = round(stats["Cmp"] / max(stats["Att"], 1) * 100, 1)
        stats["PrgP"] = int(np.random.poisson(4 * per90_factor))

    # Key passes
    stats["KP"] = int(np.random.poisson(1.2 * per90_factor)) if position in ["AM", "CM", "W"] else int(np.random.poisson(0.5 * per90_factor))

    # Defensive stats
    if position in ["CB", "FB", "DM"]:
        stats["Tkl"] = int(np.random.poisson(2.2 * per90_factor))
        stats["Int"] = int(np.random.poisson(1.5 * per90_factor))
        stats["Clr"] = int(np.random.poisson(2.8 * per90_factor))
        stats["Won"] = int(np.random.poisson(2.5 * per90_factor))  # Aerials won
        stats["Lost"] = int(np.random.poisson(1.8 * per90_factor))  # Aerials lost
    else:
        stats["Tkl"] = int(np.random.poisson(0.8 * per90_factor))
        stats["Int"] = int(np.random.poisson(0.6 * per90_factor))
        stats["Clr"] = int(np.random.poisson(0.4 * per90_factor))
        stats["Won"] = int(np.random.poisson(0.8 * per90_factor))
        stats["Lost"] = int(np.random.poisson(1.2 * per90_factor))

    # Progressive carries
    if position in ["W", "AM", "FB"]:
        stats["PrgC"] = int(np.random.poisson(4 * per90_factor))
    elif position in ["CM"]:
        stats["PrgC"] = int(np.random.poisson(3 * per90_factor))
    else:
        stats["PrgC"] = int(np.random.poisson(1.5 * per90_factor))

    # Touches
    if position == "GK":
        stats["Touches"] = int(np.random.poisson(40 * per90_factor))
    elif position in ["CB", "CM"]:
        stats["Touches"] = int(np.random.poisson(75 * per90_factor))
    else:
        stats["Touches"] = int(np.random.poisson(50 * per90_factor))

    # Discipline
    stats["CrdY"] = int(np.random.poisson(0.15 * per90_factor))
    stats["CrdR"] = 1 if random.random() < 0.02 else 0

    # Shot/goal creating actions
    stats["SCA"] = int(np.random.poisson(2 * per90_factor)) if position in ["AM", "W"] else int(np.random.poisson(1 * per90_factor))
    stats["GCA"] = int(stats["SCA"] * 0.15) if stats["SCA"] > 0 else 0

    # Penalty kicks
    stats["PK"] = 1 if random.random() < 0.05 else 0
    stats["PKatt"] = stats["PK"] + (1 if random.random() < 0.03 else 0)
    stats["npg"] = max(0, stats["Gls"] - stats["PK"])

    return stats


def main():
    """Generate and save sample data."""
    print("Generating sample Premier League player data...")

    # Generate players
    df = generate_players(num_players=300)

    # Add metadata
    df["league"] = "Premier League"
    df["season"] = "2024-25"

    # Save to CSV
    output_file = "sample_premier_league_data.csv"
    df.to_csv(output_file, index=False)

    print(f"\n{'='*60}")
    print(f"Sample Data Generated!")
    print(f"{'='*60}")
    print(f"Players: {len(df)}")
    print(f"Teams: {df['Squad'].nunique()}")
    print(f"Positions: {df['Pos'].value_counts().to_dict()}")
    print(f"\nOutput file: {output_file}")
    print(f"\nTo load into database:")
    print(f"  cd data_pipeline/processors")
    print(f"  python load_fbref_data.py ../{output_file} 'Premier League'")

    # Show sample
    print(f"\nSample players:")
    print(df[["Player", "Squad", "Pos", "Age", "Min", "Gls", "Ast", "PrgP"]].head(10))


if __name__ == "__main__":
    main()
