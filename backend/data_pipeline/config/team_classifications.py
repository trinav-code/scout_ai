"""
Team classifications for anti-filter functionality.
Defines which teams are "big clubs" and their tier rankings.
"""

# Big clubs by league (Top 6-8 most prestigious/wealthy clubs)
BIG_CLUBS = {
    "Premier League": [
        "Arsenal", "Chelsea", "Liverpool", "Manchester City",
        "Manchester United", "Tottenham"
    ],
    "La Liga": [
        "Real Madrid", "Barcelona", "Atlético Madrid", "Sevilla"
    ],
    "Bundesliga": [
        "Bayern Munich", "Borussia Dortmund", "RB Leipzig", "Bayer Leverkusen"
    ],
    "Serie A": [
        "Juventus", "Inter Milan", "AC Milan", "Napoli", "Roma"
    ],
    "Ligue 1": [
        "Paris Saint-Germain", "Marseille", "Lyon", "Monaco"
    ]
}

# Team tier classifications (1=elite, 2=strong, 3=mid-table, 4=lower)
# Based on historical performance, finances, and European competition participation
TEAM_TIERS = {
    "Premier League": {
        # Tier 1: Champions League regulars, massive budgets
        "Manchester City": 1, "Liverpool": 1, "Arsenal": 1, "Chelsea": 1,
        "Manchester United": 1, "Tottenham": 1,

        # Tier 2: Europa League level, occasional CL
        "Newcastle United": 2, "Aston Villa": 2, "Brighton": 2,
        "West Ham": 2, "Brentford": 2,

        # Tier 3: Mid-table, established Premier League clubs
        "Crystal Palace": 3, "Fulham": 3, "Wolverhampton": 3,
        "Everton": 3, "Nottingham Forest": 3, "Bournemouth": 3,

        # Tier 4: Relegation battlers, newly promoted
        "Luton Town": 4, "Sheffield United": 4, "Burnley": 4
    },
    "La Liga": {
        "Real Madrid": 1, "Barcelona": 1, "Atlético Madrid": 1,
        "Sevilla": 2, "Real Betis": 2, "Real Sociedad": 2, "Villarreal": 2,
        "Athletic Bilbao": 2, "Valencia": 2, "Girona": 2,
        "Getafe": 3, "Osasuna": 3, "Celta Vigo": 3, "Rayo Vallecano": 3,
        "Mallorca": 3, "Las Palmas": 3, "Cádiz": 4, "Almería": 4, "Granada": 4
    },
    "Bundesliga": {
        "Bayern Munich": 1, "Borussia Dortmund": 1, "RB Leipzig": 1,
        "Bayer Leverkusen": 2, "Union Berlin": 2, "Eintracht Frankfurt": 2,
        "Freiburg": 2, "Wolfsburg": 2, "Borussia M'gladbach": 2,
        "Hoffenheim": 3, "Mainz": 3, "Augsburg": 3, "Werder Bremen": 3,
        "Köln": 3, "VfB Stuttgart": 3, "Bochum": 4, "Heidenheim": 4, "Darmstadt": 4
    },
    "Serie A": {
        "Inter Milan": 1, "AC Milan": 1, "Juventus": 1, "Napoli": 1,
        "Roma": 2, "Lazio": 2, "Atalanta": 2, "Fiorentina": 2,
        "Bologna": 2, "Torino": 3, "Genoa": 3, "Monza": 3,
        "Udinese": 3, "Empoli": 3, "Lecce": 3, "Sassuolo": 4,
        "Frosinone": 4, "Salernitana": 4
    },
    "Ligue 1": {
        "Paris Saint-Germain": 1, "Monaco": 1, "Marseille": 1,
        "Lyon": 2, "Lille": 2, "Nice": 2, "Lens": 2, "Rennes": 2,
        "Strasbourg": 3, "Montpellier": 3, "Nantes": 3, "Reims": 3,
        "Toulouse": 3, "Brest": 3, "Lorient": 4, "Le Havre": 4, "Metz": 4
    }
}


def get_team_tier(team_name: str, league: str) -> int:
    """
    Get team tier classification.

    Args:
        team_name: Team name
        league: League name

    Returns:
        Team tier (1-4), defaults to 3 if not found
    """
    if league not in TEAM_TIERS:
        return 3  # Default to mid-table

    return TEAM_TIERS[league].get(team_name, 3)


def is_big_club(team_name: str, league: str) -> bool:
    """
    Check if team is classified as a "big club".

    Args:
        team_name: Team name
        league: League name

    Returns:
        True if big club, False otherwise
    """
    if league not in BIG_CLUBS:
        return False

    return team_name in BIG_CLUBS[league]


def get_big_clubs_for_league(league: str) -> list:
    """
    Get list of big clubs for a league.

    Args:
        league: League name

    Returns:
        List of big club names
    """
    return BIG_CLUBS.get(league, [])
