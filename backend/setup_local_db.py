"""
Quick setup script for local database.
Creates tables and loads sample data.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import engine, SessionLocal
from app.models import Base
from data_pipeline.processors.load_fbref_data import FBrefDataLoader

def main():
    print("=" * 60)
    print("ScoutAI Local Database Setup")
    print("=" * 60)

    # Create all tables
    print("\n1. Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created")

    # Load sample data
    print("\n2. Loading sample data...")
    csv_file = "data_pipeline/sample_premier_league_data.csv"

    db = SessionLocal()
    try:
        loader = FBrefDataLoader(db)
        stats = loader.load_players_and_stats(csv_file, league="Premier League")

        print(f"\n✅ Data loaded successfully!")
        print(f"   - Players added: {stats['players_added']}")
        print(f"   - Players updated: {stats['players_updated']}")
        print(f"   - Stats added: {stats['stats_added']}")

        if stats['errors']:
            print(f"   - Errors: {len(stats['errors'])}")
            for error in stats['errors'][:3]:
                print(f"     {error}")

    finally:
        db.close()

    print("\n" + "=" * 60)
    print("Database setup complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run: cd app && python knowledge_base.py")
    print("2. Run: cd app && python main.py")
    print("=" * 60)

if __name__ == "__main__":
    main()
