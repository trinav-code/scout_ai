"""
Database connection and session management.
Uses SQLAlchemy with async support.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# Create SQLAlchemy engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # Verify connections before using
    pool_size=5,  # Small pool for free tier
    max_overflow=10,
    echo=settings.env == "development",  # Log SQL in dev
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI endpoints.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database with schema.
    Should be run once on first deployment.
    """
    logger.info("Initializing database...")

    # Read and execute schema file
    with open("database_schema.sql", "r") as f:
        schema_sql = f.read()

    with engine.begin() as conn:
        # Execute schema (split by semicolon for multiple statements)
        for statement in schema_sql.split(";"):
            statement = statement.strip()
            if statement:
                try:
                    conn.execute(text(statement))
                except Exception as e:
                    logger.warning(f"Statement execution warning: {e}")
                    # Some statements might fail if already exist, that's ok

    logger.info("Database initialized successfully")


def check_db_connection() -> bool:
    """
    Check if database connection is working.
    Returns True if successful, False otherwise.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection successful")
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


def get_db_stats() -> dict:
    """
    Get database statistics (table counts, storage, etc.)
    Useful for monitoring free tier limits.
    """
    with SessionLocal() as db:
        try:
            # Get table row counts
            players_count = db.execute(text("SELECT COUNT(*) FROM players")).scalar()
            stats_count = db.execute(text("SELECT COUNT(*) FROM player_stats")).scalar()
            teams_count = db.execute(text("SELECT COUNT(*) FROM teams")).scalar()

            # Get database size (Postgres specific)
            db_size_query = text("""
                SELECT pg_size_pretty(pg_database_size(current_database())) as size,
                       pg_database_size(current_database()) as size_bytes
            """)
            size_result = db.execute(db_size_query).fetchone()

            return {
                "players_count": players_count,
                "stats_count": stats_count,
                "teams_count": teams_count,
                "database_size": size_result[0] if size_result else "Unknown",
                "database_size_bytes": size_result[1] if size_result else 0,
                "free_tier_limit_bytes": 500 * 1024 * 1024,  # 500MB
                "usage_percent": (size_result[1] / (500 * 1024 * 1024) * 100) if size_result else 0,
            }
        except Exception as e:
            logger.error(f"Error getting database stats: {e}")
            return {"error": str(e)}
