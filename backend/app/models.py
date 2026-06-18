"""
SQLAlchemy ORM models for ScoutAI database.
"""

from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, TIMESTAMP, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from app.database import Base


class Player(Base):
    """Player model - core player information."""

    __tablename__ = "players"

    player_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    full_name = Column(String(255))
    date_of_birth = Column(Date)
    age = Column(Integer, index=True)
    nationality = Column(String(100))
    position = Column(String(50), nullable=False, index=True)
    position_detail = Column(String(100))
    current_team = Column(String(255), nullable=False, index=True)
    league = Column(String(100), nullable=False, index=True)
    shirt_number = Column(Integer)
    preferred_foot = Column(String(10))
    photo_url = Column(String(500))
    fbref_id = Column(String(50), unique=True)

    # Visibility & Market Data (for anti-filters)
    international_caps = Column(Integer, default=0, index=True)
    estimated_market_value_eur = Column(Integer)  # In euros
    contract_expiry = Column(Date)
    injury_days_missed_last_season = Column(Integer, default=0)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    stats = relationship("PlayerStats", back_populates="player", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint(
            "position IN ('GK', 'CB', 'FB', 'WB', 'DM', 'CM', 'AM', 'W', 'ST')",
            name="chk_position"
        ),
        CheckConstraint(
            "preferred_foot IN ('left', 'right', 'both')",
            name="chk_foot"
        ),
    )

    def __repr__(self):
        return f"<Player {self.name} ({self.position}, {self.current_team})>"


class PlayerStats(Base):
    """Player statistics - season aggregates."""

    __tablename__ = "player_stats"

    stat_id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.player_id", ondelete="CASCADE"), nullable=False, index=True)
    season = Column(String(10), nullable=False, default="2024-25")
    competition = Column(String(100), nullable=False, index=True)
    team = Column(String(255), nullable=False)

    # Playing Time
    matches_played = Column(Integer, default=0)
    starts = Column(Integer, default=0)
    minutes = Column(Integer, default=0, index=True)

    # Scoring
    goals = Column(Integer, default=0)
    assists = Column(Integer, default=0)
    non_penalty_goals = Column(Integer, default=0)
    penalty_kicks_made = Column(Integer, default=0)
    xg = Column(Float, default=0)
    non_penalty_xg = Column(Float, default=0)
    xg_assist = Column(Float, default=0)

    # Shooting
    shots_total = Column(Integer, default=0)
    shots_on_target = Column(Integer, default=0)
    shots_on_target_pct = Column(Float, default=0)

    # Passing
    passes_completed = Column(Integer, default=0)
    passes_attempted = Column(Integer, default=0)
    pass_completion_pct = Column(Float, default=0)
    progressive_passes = Column(Integer, default=0)
    key_passes = Column(Integer, default=0)
    passes_into_final_third = Column(Integer, default=0)
    passes_into_penalty_area = Column(Integer, default=0)
    crosses = Column(Integer, default=0)

    # Progressive Actions
    progressive_carries = Column(Integer, default=0)
    progressive_passes_received = Column(Integer, default=0)

    # Creation
    shot_creating_actions = Column(Integer, default=0)
    goal_creating_actions = Column(Integer, default=0)

    # Defensive
    tackles = Column(Integer, default=0)
    tackles_won = Column(Integer, default=0)
    interceptions = Column(Integer, default=0)
    blocks = Column(Integer, default=0)
    clearances = Column(Integer, default=0)
    aerials_won = Column(Integer, default=0)
    aerials_lost = Column(Integer, default=0)

    # Possession
    touches = Column(Integer, default=0)
    touches_att_3rd = Column(Integer, default=0)
    touches_att_pen_area = Column(Integer, default=0)
    dribbles_completed = Column(Integer, default=0)
    dribbles_attempted = Column(Integer, default=0)
    carries = Column(Integer, default=0)
    carry_distance = Column(Integer, default=0)
    carry_progressive_distance = Column(Integer, default=0)

    # Discipline
    yellow_cards = Column(Integer, default=0)
    red_cards = Column(Integer, default=0)
    fouls_committed = Column(Integer, default=0)

    # Percentile rankings (cached for performance)
    percentile_progressive_passes = Column(Float)
    percentile_tackles_interceptions = Column(Float)
    percentile_progressive_carries = Column(Float)
    percentile_shot_creating_actions = Column(Float)
    percentile_pass_completion = Column(Float)
    percentile_goals_assists = Column(Float)

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    player = relationship("Player", back_populates="stats")

    def __repr__(self):
        return f"<PlayerStats {self.player_id} - {self.season} {self.competition}>"

    @property
    def goals_per90(self) -> float:
        """Calculate goals per 90 minutes."""
        return (self.goals / self.minutes * 90) if self.minutes > 0 else 0

    @property
    def assists_per90(self) -> float:
        """Calculate assists per 90 minutes."""
        return (self.assists / self.minutes * 90) if self.minutes > 0 else 0

    @property
    def xg_per90(self) -> float:
        """Calculate xG per 90 minutes."""
        return (self.xg / self.minutes * 90) if self.minutes > 0 else 0

    @property
    def progressive_passes_per90(self) -> float:
        """Calculate progressive passes per 90 minutes."""
        return (self.progressive_passes / self.minutes * 90) if self.minutes > 0 else 0

    @property
    def tackles_interceptions_per90(self) -> float:
        """Calculate tackles + interceptions per 90 minutes."""
        return ((self.tackles + self.interceptions) / self.minutes * 90) if self.minutes > 0 else 0


class Team(Base):
    """Team model."""

    __tablename__ = "teams"

    team_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    league = Column(String(100), nullable=False, index=True)
    country = Column(String(100))
    stadium = Column(String(255))
    manager = Column(String(255))
    formation_primary = Column(String(20))
    avg_possession_pct = Column(Float)

    # Team tier for anti-filters (1=elite, 2=strong, 3=mid-table, 4=lower)
    tier = Column(Integer, default=3, index=True)
    current_league_position = Column(Integer)
    is_big_club = Column(Integer, default=0, index=True)  # Boolean-like: 0 or 1

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        CheckConstraint(
            "tier IN (1, 2, 3, 4)",
            name="chk_team_tier"
        ),
    )

    def __repr__(self):
        return f"<Team {self.name} ({self.league})>"


class Competition(Base):
    """Competition model."""

    __tablename__ = "competitions"

    competition_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    country = Column(String(100))
    level = Column(String(50), nullable=False)
    tier = Column(Integer, default=1)

    __table_args__ = (
        CheckConstraint(
            "level IN ('domestic_league', 'domestic_cup', 'continental', 'international')",
            name="chk_level"
        ),
    )

    def __repr__(self):
        return f"<Competition {self.name}>"


class ScrapingMetadata(Base):
    """Tracks scraping status and data freshness."""

    __tablename__ = "scraping_metadata"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False)
    league = Column(String(100))
    last_scraped = Column(TIMESTAMP)
    status = Column(String(50))
    players_scraped = Column(Integer, default=0)
    errors = Column(String)

    def __repr__(self):
        return f"<ScrapingMetadata {self.source} - {self.league}>"
