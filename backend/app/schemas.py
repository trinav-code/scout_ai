"""
Pydantic schemas for API request/response validation.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


# Request Models

class SearchRequest(BaseModel):
    """Request for player search."""
    query: str = Field(..., min_length=5, description="Natural language search query")
    max_results: int = Field(10, ge=1, le=50, description="Maximum results to return")


class PlayerListRequest(BaseModel):
    """Request for listing/filtering players."""
    position: Optional[str] = Field(None, description="Filter by position (CB, FB, etc.)")
    age_min: Optional[int] = Field(None, ge=16, le=45, description="Minimum age")
    age_max: Optional[int] = Field(None, ge=16, le=45, description="Maximum age")
    league: Optional[str] = Field(None, description="Filter by league")
    team: Optional[str] = Field(None, description="Filter by team")
    min_minutes: int = Field(450, ge=0, description="Minimum minutes played")
    limit: int = Field(20, ge=1, le=100, description="Results per page")
    offset: int = Field(0, ge=0, description="Pagination offset")


# Response Models

class PlayerStatsResponse(BaseModel):
    """Player statistics response."""
    minutes: int
    matches_played: int
    starts: int
    goals: int
    assists: int
    xg: float
    xg_assist: float
    pass_completion_pct: float
    progressive_passes: int
    progressive_carries: int
    tackles: int
    interceptions: int
    shot_creating_actions: int

    # Per-90 stats
    goals_per90: float
    assists_per90: float
    progressive_passes_per90: float
    tackles_interceptions_per90: float
    progressive_carries_per90: float
    shot_creating_actions_per90: float

    class Config:
        from_attributes = True


class PlayerResponse(BaseModel):
    """Basic player information response."""
    player_id: int
    name: str
    age: Optional[int]
    nationality: Optional[str]
    position: str
    position_detail: Optional[str]
    current_team: str
    league: str
    shirt_number: Optional[int]
    preferred_foot: Optional[str]

    class Config:
        from_attributes = True


class PlayerDetailResponse(PlayerResponse):
    """Detailed player response with stats."""
    stats: Optional[PlayerStatsResponse] = None


class CandidateResponse(BaseModel):
    """Candidate player with fit score."""
    player_id: int
    name: str
    age: int
    team: str
    league: str
    position: str
    stats: Dict[str, Any]
    fit_score: float


class SearchResponse(BaseModel):
    """Search results response."""
    query: str
    candidates_found: int
    top_candidates: List[CandidateResponse]
    analysis: str
    filters_applied: Dict[str, Any]


class PlayerListResponse(BaseModel):
    """List of players response."""
    players: List[PlayerDetailResponse]
    total: int
    offset: int
    limit: int


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    details: Optional[str] = None
    suggestions: Optional[List[str]] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    database: str
    knowledge_base: str
    details: Optional[Dict[str, Any]] = None


class StatsResponse(BaseModel):
    """System statistics response."""
    players_count: int
    knowledge_base_docs: int
    database_size_mb: float
    leagues: List[str]
    positions: Dict[str, int]
