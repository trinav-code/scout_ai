

# ScoutAI Live Data Setup

This guide explains how to set up **real, up-to-date player data** from FBref for production use.

---

## 🎯 Overview

Instead of using generated sample data, ScoutAI can now pull live statistics from FBref for:
- **5 top leagues**: Premier League, La Liga, Bundesliga, Serie A, Ligue 1
- **Current season**: 2024-25 data
- **1000+ players** with comprehensive statistics
- **Weekly updates** to stay current with matches

---

## 📋 Prerequisites

1. Python 3.11+ installed
2. PostgreSQL database set up
3. Environment variables configured (`.env` file with database credentials)
4. Dependencies installed: `pip install -r requirements.txt`

---

## 🚀 Initial Setup (First Time)

### Step 1: Run Database Migration

Add the new fields for anti-filters and percentile rankings:

```bash
cd backend

# If using PostgreSQL:
psql -U your_user -d scout_ai_db -f migrations/add_anti_filter_fields.sql

# If using SQLite (local dev):
# Fields will be auto-created by SQLAlchemy
```

### Step 2: Load Live Player Data

This will scrape current season data from FBref for all 5 top leagues:

```bash
cd backend
python data_pipeline/load_live_data.py
```

**⏱️ Time required:** 10-15 minutes (due to respectful rate limiting)

**What it does:**
- Scrapes Premier League, La Liga, Bundesliga, Serie A, Ligue 1
- Loads ~1000-1500 players with 50+ statistics each
- Classifies teams into tiers (elite, strong, mid-table, lower)
- Marks "big clubs" for anti-filter functionality

**Output:**
```
Premier League: 287 players
La Liga: 312 players
Bundesliga: 298 players
Serie A: 305 players
Ligue 1: 289 players

Total players loaded: 1491
```

### Step 3: Calculate Percentile Rankings

Calculate where each player ranks compared to position peers:

```bash
python data_pipeline/calculate_percentiles.py
```

**⏱️ Time required:** 30-60 seconds

**What it does:**
- Groups players by position (CB, FB, DM, CM, AM, W, ST)
- Calculates percentile rankings for key stats (progressive passes, tackles, etc.)
- Caches percentiles in database for fast querying

**Output:**
```
CB: 215 players
FB: 183 players
DM: 127 players
CM: 312 players
AM: 98 players
W: 264 players
ST: 192 players

Total players updated: 1391
```

### Step 4: Start the API

```bash
cd backend/app
python main.py
```

Your API now has **real, current season data** with percentile rankings!

---

## 🔄 Keeping Data Fresh

### Option 1: Manual Refresh (Recommended for MVP)

Run this weekly during the season:

```bash
python data_pipeline/scheduler.py --mode once
```

This will:
1. Re-scrape all player statistics (captures new matches)
2. Recalculate percentile rankings
3. Update database timestamps

### Option 2: Automated Refresh (Production)

Run the scheduler as a background service:

```bash
# Runs continuously, refreshes weekly during season
python data_pipeline/scheduler.py --mode scheduled
```

**Schedule:**
- **During season** (Aug-May): Refreshes every Sunday at 2 AM
- **Off-season** (Jun-July): Refreshes monthly

---

## 📊 Data Sources

### FBref (Current Implementation)
- **Coverage**: Top 5 European leagues
- **Update frequency**: 2-3 days after matches
- **Data points**: 50+ statistics per player
- **Cost**: Free (with respectful rate limiting)

### Team Classifications
Team tiers and "big club" designations are defined in:
```
backend/data_pipeline/config/team_classifications.py
```

You can edit these classifications to match your definition of "big clubs" and team tiers.

---

## 🎯 What This Enables

### 1. Anti-Filter Queries
```
"Find progressive fullbacks under 25, NOT from top-6 clubs"
"Show me midfielders from mid-table teams only"
"Wingers NOT from elite clubs with high international caps"
```

### 2. Comparative Analysis
```
"87th percentile in progressive carries among fullbacks"
"Top 10% in tackles+interceptions for his position"
"Outperforming 92% of center midfielders in shot creation"
```

### 3. Hidden Gem Discovery
- Percentile rankings identify statistical outliers
- Anti-filters exclude obvious/expensive players
- Combination surfaces undervalued talent

---

## 🔧 Configuration

### Leagues to Scrape

Edit `load_live_data.py` line 250:

```python
leagues = [
    "Premier League",   # EPL
    "La Liga",          # Spain
    "Bundesliga",       # Germany
    "Serie A",          # Italy
    "Ligue 1"           # France
]
```

### Minimum Minutes Filter

Edit `calculate_percentiles.py` line 125:

```python
min_minutes = 900  # ~10 matches worth
```

Lower this to include more fringe players, raise it for only regulars.

### Update Frequency

Edit `scheduler.py` line 87:

```python
# Weekly refresh
schedule.every().sunday.at("02:00").do(self.refresh_data)

# Or daily:
# schedule.every().day.at("02:00").do(self.refresh_data)
```

---

## 🐛 Troubleshooting

### Issue: "No players found for [league]"

**Cause:** FBref structure changed or scraping blocked

**Solution:**
1. Check FBref website is accessible
2. Verify league names match exactly: `"Premier League"` not `"EPL"`
3. Check rate limiting (3 seconds between requests is default)

### Issue: "Percentiles all showing 0"

**Cause:** Not enough players in position group

**Solution:** Lower `min_minutes` threshold in `calculate_percentiles.py`

### Issue: "Database schema mismatch"

**Cause:** Migration not run

**Solution:** Run the SQL migration file or recreate database:
```bash
# SQLite: Delete and recreate
rm scout_ai.db
python -c "from app.database import Base, engine; Base.metadata.create_all(engine)"

# PostgreSQL: Run migration
psql -U user -d dbname -f migrations/add_anti_filter_fields.sql
```

---

## 📈 Database Storage

**Expected size:**
- **1500 players** × **50 stats** = ~5-10 MB for player_stats
- **Team metadata**: <1 MB
- **Knowledge base** (Chroma): ~50 MB
- **Total**: ~60-70 MB well within free tier limits

---

## ✅ Verification

Test that everything works:

```bash
# Start API
cd backend/app
python main.py

# In another terminal, test the search endpoint
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Find progressive fullbacks under 25, NOT from top-6 clubs", "max_results": 5}'
```

You should see real players with percentile rankings!

---

## 🚀 Next Steps

Now that you have real data:

1. **Test anti-filter queries** (see next implementation phase)
2. **Add percentile badges to UI** (player cards showing rankings)
3. **Implement comparison views** (radar charts, scatter plots)
4. **Add watch lists** (track specific players)

---

## 📝 Notes

- **FBref rate limiting**: 3 seconds between requests (configured in scraper)
- **Data lag**: FBref updates 2-3 days after matches
- **Season coverage**: Current season only (historical coming in Phase 2)
- **Position inference**: Basic logic maps FBref positions to our codes (can be refined)

