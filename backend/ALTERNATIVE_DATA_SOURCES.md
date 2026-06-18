# Alternative Data Sources for ScoutAI

## Issue: FBref 403 Forbidden

FBref may block automated scraping requests with 403 Forbidden errors. This is common with free scraping.

---

## **Solution 1: Wait and Retry** ⏰

FBref may temporarily block IPs. Try:

1. **Wait 10-15 minutes** then retry
2. **Try from different network** (mobile hotspot, different WiFi)
3. **Use VPN** to change IP address

```bash
# Wait, then retry with updated scraper
python data_pipeline/load_live_data.py
```

---

## **Solution 2: Manual CSV Download** 📥 (Recommended for Testing)

Download data manually from FBref and load it:

### Step 1: Download from FBref Website

1. Go to https://fbref.com/en/comps/9/Premier-League-Stats
2. Scroll to "Standard Stats" table
3. Click "Get table as CSV (for Excel)" button
4. Save as `premier_league_stats.csv` in `backend/data_pipeline/`

Repeat for other tables:
- Shooting stats
- Passing stats
- GCA (Goal and Shot Creation)
- Defensive stats
- Possession stats

### Step 2: Load CSV Files

Create a simple loader script:

```python
# backend/data_pipeline/load_from_csv.py
import pandas as pd
from app.database import SessionLocal
from data_pipeline.load_live_data import LiveDataLoader

db = SessionLocal()
loader = LiveDataLoader(db)

# Read your downloaded CSV
df = pd.read_csv("data_pipeline/premier_league_stats.csv")

# Process and load
# ... (custom processing)
```

---

## **Solution 3: Use Sample Data Generator** 🎲 (Quick Start)

For immediate testing, use the sample data generator:

```bash
cd backend
python data_pipeline/generate_sample_data.py
```

Then load it:

```bash
python setup_local_db.py
```

**Pros:**
- Works immediately
- No scraping issues
- Good for testing features

**Cons:**
- Fake data, not real players
- Can't use for production

---

## **Solution 4: Use StatsBomb Open Data** ⚽ (Free Alternative)

StatsBomb provides free event data:

https://github.com/statsbomb/open-data

**Setup:**
```bash
pip install statsbombpy

# Create new scraper
# backend/data_pipeline/scrapers/statsbomb_scraper.py
```

**Pros:**
- Free and legal
- No scraping restrictions
- High-quality data

**Cons:**
- Limited to specific competitions
- Different data format (event-based, not aggregated)
- Requires data transformation

---

## **Solution 5: API-Football** 🔌 (Best for Production)

Use a real API (100 requests/day free):

https://www.api-football.com/

**Setup:**
```bash
# Get API key from api-football.com
export API_FOOTBALL_KEY="your_key_here"

# Create API-based scraper
# backend/data_pipeline/scrapers/api_football_scraper.py
```

**Pros:**
- Reliable, no blocking
- Real-time data
- Official API

**Cons:**
- 100 requests/day limit on free tier
- Requires API key
- Different data structure

---

## **Solution 6: Use Pre-Scraped Dataset** 📦 (Fastest)

I can help you create a pre-scraped dataset that you can load directly.

### Quick Test Dataset

Let me create a minimal dataset with ~100 real players:

```bash
# Load pre-scraped test data
python data_pipeline/load_test_dataset.py
```

This gives you enough real data to test anti-filters and percentiles without scraping.

---

## **Recommended Approach for Right Now**

### For Immediate Testing:
1. Use the sample data generator to test the system
2. Once you verify features work, tackle the FBref issue

```bash
# Quick start with sample data
cd backend
python setup_local_db.py  # Uses existing sample data generator
python data_pipeline/calculate_percentiles.py
cd app
python main.py
```

### For Production:
1. Try FBref scraper again in 15 minutes (IP may be unblocked)
2. If still blocked, consider API-Football for reliable data
3. Alternatively, manual CSV download for initial dataset

---

## **Why This Is Happening**

FBref protects against scraping because:
1. They serve ads and want traffic on their site
2. Heavy scraping impacts their servers
3. They may have partnerships with data providers

**This is common** with free sports data sites. Professional solutions:
- Pay for FBref's Stathead subscription (~$8/month)
- Use paid APIs (API-Football, Opta, etc.)
- Manual downloads for smaller datasets

---

## **Next Steps**

**Option A: Test with Sample Data (5 minutes)**
```bash
cd backend
python setup_local_db.py
python data_pipeline/calculate_percentiles.py
# Test the system, then tackle real data later
```

**Option B: Try FBref Again (15 minutes)**
```bash
# Wait 10-15 minutes
# Try from different network if possible
python data_pipeline/load_live_data.py
```

**Option C: Manual CSV Download (20 minutes)**
- Download CSVs from FBref website
- Create custom loader
- Load into database

Let me know which approach you'd like to take!
