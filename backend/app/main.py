"""
ScoutAI FastAPI Backend
Main application with API endpoints.
"""

import sys
from pathlib import Path

# Add parent directory to path so imports work when run directly
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct

from app.config import settings
from app.database import get_db, check_db_connection, get_db_stats
from app.models import Player, PlayerStats
from app.schemas import (
    SearchRequest, SearchResponse, PlayerListRequest, PlayerListResponse,
    PlayerResponse, PlayerDetailResponse, PlayerStatsResponse,
    ErrorResponse, HealthResponse, StatsResponse
)
from app.ai_agents import ScoutAIAgents
from app.knowledge_base import KnowledgeBase

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    # Startup
    logger.info("Starting ScoutAI API...")

    # Check database connection
    if not check_db_connection():
        logger.error("Database connection failed!")
    else:
        logger.info("Database connected successfully")

    # Initialize knowledge base
    try:
        kb = KnowledgeBase()
        logger.info(f"Knowledge base initialized: {kb.collection.count()} documents")
    except Exception as e:
        logger.error(f"Knowledge base initialization failed: {e}")

    yield

    # Shutdown
    logger.info("Shutting down ScoutAI API...")


# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="AI-powered soccer player scouting platform",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "ScoutAI API",
        "version": settings.api_version,
        "status": "running",
        "endpoints": {
            "search": "POST /api/search",
            "players": "GET /api/players",
            "player_detail": "GET /api/players/{id}",
            "health": "GET /api/health",
            "stats": "GET /api/stats"
        }
    }


# Health check endpoint
@app.get("/api/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint.
    Returns status of database and knowledge base.
    """
    try:
        # Check database
        db_ok = check_db_connection()

        # Check knowledge base
        try:
            kb = KnowledgeBase()
            kb_count = kb.collection.count()
            kb_ok = kb_count > 0
        except Exception as e:
            logger.error(f"KB health check failed: {e}")
            kb_ok = False
            kb_count = 0

        # Get database stats
        try:
            db_stats = get_db_stats()
        except Exception as e:
            logger.error(f"DB stats failed: {e}")
            db_stats = {}

        overall_status = "healthy" if (db_ok and kb_ok) else "degraded"

        return HealthResponse(
            status=overall_status,
            database="connected" if db_ok else "disconnected",
            knowledge_base=f"{kb_count} documents" if kb_ok else "not available",
            details=db_stats if db_stats else None
        )

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")


# System stats endpoint
@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(db: Session = Depends(get_db)):
    """
    Get system statistics.
    Returns counts, leagues, positions, etc.
    """
    try:
        # Get player count
        players_count = db.query(Player).count()

        # Get knowledge base doc count
        kb = KnowledgeBase()
        kb_count = kb.collection.count()

        # Get database size
        db_stats = get_db_stats()
        db_size_mb = db_stats.get("database_size_bytes", 0) / (1024 * 1024)

        # Get unique leagues
        leagues = db.query(distinct(Player.league)).all()
        leagues = [l[0] for l in leagues if l[0]]

        # Get position distribution
        position_counts = db.query(
            Player.position,
            func.count(Player.player_id)
        ).group_by(Player.position).all()

        positions = {pos: count for pos, count in position_counts}

        return StatsResponse(
            players_count=players_count,
            knowledge_base_docs=kb_count,
            database_size_mb=round(db_size_mb, 2),
            leagues=leagues,
            positions=positions
        )

    except Exception as e:
        logger.error(f"Stats endpoint failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to get statistics")


# Main search endpoint
@app.post("/api/search", response_model=SearchResponse)
async def search_players(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    Main scouting search endpoint.
    Uses AI agents to analyze query and return ranked candidates.
    """
    try:
        logger.info(f"Search query: {request.query}")

        # Initialize agents
        agents = ScoutAIAgents(db)

        # Run query through agent system
        result = agents.run_query(request.query)

        # Check for errors
        if "error" in result:
            raise HTTPException(
                status_code=404,
                detail=result["error"]
            )

        # Limit results
        result["top_candidates"] = result["top_candidates"][:request.max_results]

        return SearchResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Search processing failed: {str(e)}"
        )


# List/filter players endpoint
@app.get("/api/players", response_model=PlayerListResponse)
async def list_players(
    position: Optional[str] = Query(None, description="Filter by position"),
    age_min: Optional[int] = Query(None, ge=16, le=45, description="Minimum age"),
    age_max: Optional[int] = Query(None, ge=16, le=45, description="Maximum age"),
    league: Optional[str] = Query(None, description="Filter by league"),
    team: Optional[str] = Query(None, description="Filter by team"),
    min_minutes: int = Query(450, ge=0, description="Minimum minutes played"),
    limit: int = Query(20, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: Session = Depends(get_db)
):
    """
    List and filter players.
    Supports pagination and various filters.
    """
    try:
        # Build query
        query = db.query(Player, PlayerStats).join(
            PlayerStats,
            Player.player_id == PlayerStats.player_id
        ).filter(
            PlayerStats.season == "2024-25",
            PlayerStats.minutes >= min_minutes
        )

        # Apply filters
        if position:
            query = query.filter(Player.position == position.upper())

        if age_min:
            query = query.filter(Player.age >= age_min)

        if age_max:
            query = query.filter(Player.age <= age_max)

        if league:
            query = query.filter(Player.league.ilike(f"%{league}%"))

        if team:
            query = query.filter(Player.current_team.ilike(f"%{team}%"))

        # Get total count
        total = query.count()

        # Apply pagination
        results = query.order_by(PlayerStats.minutes.desc()).offset(offset).limit(limit).all()

        # Format response
        players = []
        for player, stats in results:
            # Calculate per-90 stats
            minutes = max(stats.minutes, 1)

            stats_response = PlayerStatsResponse(
                minutes=stats.minutes,
                matches_played=stats.matches_played,
                starts=stats.starts,
                goals=stats.goals,
                assists=stats.assists,
                xg=stats.xg,
                xg_assist=stats.xg_assist,
                pass_completion_pct=stats.pass_completion_pct,
                progressive_passes=stats.progressive_passes,
                progressive_carries=stats.progressive_carries,
                tackles=stats.tackles,
                interceptions=stats.interceptions,
                shot_creating_actions=stats.shot_creating_actions,
                goals_per90=(stats.goals / minutes) * 90,
                assists_per90=(stats.assists / minutes) * 90,
                progressive_passes_per90=(stats.progressive_passes / minutes) * 90,
                tackles_interceptions_per90=((stats.tackles + stats.interceptions) / minutes) * 90,
                progressive_carries_per90=(stats.progressive_carries / minutes) * 90,
                shot_creating_actions_per90=(stats.shot_creating_actions / minutes) * 90
            )

            player_response = PlayerDetailResponse(
                player_id=player.player_id,
                name=player.name,
                age=player.age,
                nationality=player.nationality,
                position=player.position,
                position_detail=player.position_detail,
                current_team=player.current_team,
                league=player.league,
                shirt_number=player.shirt_number,
                preferred_foot=player.preferred_foot,
                stats=stats_response
            )

            players.append(player_response)

        return PlayerListResponse(
            players=players,
            total=total,
            offset=offset,
            limit=limit
        )

    except Exception as e:
        logger.error(f"List players failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to list players")


# Get single player endpoint
@app.get("/api/players/{player_id}", response_model=PlayerDetailResponse)
async def get_player(
    player_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information for a single player.
    """
    try:
        # Query player with stats
        result = db.query(Player, PlayerStats).join(
            PlayerStats,
            Player.player_id == PlayerStats.player_id
        ).filter(
            Player.player_id == player_id,
            PlayerStats.season == "2024-25"
        ).first()

        if not result:
            raise HTTPException(status_code=404, detail="Player not found")

        player, stats = result

        # Calculate per-90 stats
        minutes = max(stats.minutes, 1)

        stats_response = PlayerStatsResponse(
            minutes=stats.minutes,
            matches_played=stats.matches_played,
            starts=stats.starts,
            goals=stats.goals,
            assists=stats.assists,
            xg=stats.xg,
            xg_assist=stats.xg_assist,
            pass_completion_pct=stats.pass_completion_pct,
            progressive_passes=stats.progressive_passes,
            progressive_carries=stats.progressive_carries,
            tackles=stats.tackles,
            interceptions=stats.interceptions,
            shot_creating_actions=stats.shot_creating_actions,
            goals_per90=(stats.goals / minutes) * 90,
            assists_per90=(stats.assists / minutes) * 90,
            progressive_passes_per90=(stats.progressive_passes / minutes) * 90,
            tackles_interceptions_per90=((stats.tackles + stats.interceptions) / minutes) * 90,
            progressive_carries_per90=(stats.progressive_carries / minutes) * 90,
            shot_creating_actions_per90=(stats.shot_creating_actions / minutes) * 90
        )

        return PlayerDetailResponse(
            player_id=player.player_id,
            name=player.name,
            age=player.age,
            nationality=player.nationality,
            position=player.position,
            position_detail=player.position_detail,
            current_team=player.current_team,
            league=player.league,
            shirt_number=player.shirt_number,
            preferred_foot=player.preferred_foot,
            stats=stats_response
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get player failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to get player details")


# Run the app
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.env == "development",
        log_level=settings.log_level.lower()
    )
