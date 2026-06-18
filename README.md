# ScoutAI ⚽🤖

AI-powered soccer player scouting platform that discovers undervalued talent through intelligent multi-perspective analysis.

## 🎯 Project Overview

ScoutAI helps discover hidden gems in soccer by analyzing players through:
- **Natural language queries** - Ask questions like "Find progressive left-backs under 23 in Premier League"
- **AI-powered analysis** - Multi-agent system analyzes position fit, tactical fit, and potential
- **Knowledge-grounded insights** - Uses soccer expertise knowledge base (RAG)
- **Up-to-date data** - Current season stats from FBref

## 🏗️ Architecture

**Zero-Cost MVP Stack:**
- **Frontend:** Next.js 14 + TypeScript + Tailwind CSS (Vercel free tier)
- **Backend:** FastAPI + Python 3.11 (Railway free tier)
- **Database:** PostgreSQL (Supabase 500MB free tier)
- **Cache:** Redis (Upstash free tier)
- **Vector DB:** Chroma (self-hosted, free)
- **LLM:** OpenAI GPT-4o-mini (cheap: $0.15/1M tokens)
- **Data:** FBref scraper (free, respects rate limits)

**Total Cost:** ~$0-20/month (just OpenAI credits)

## 📦 Project Structure

```
scout_ai/
├── backend/
│   ├── app/
│   │   ├── config.py              # Settings
│   │   ├── database.py            # DB connection
│   │   ├── models.py              # SQLAlchemy models
│   │   └── main.py                # FastAPI app (to be created)
│   ├── data_pipeline/
│   │   ├── scrapers/
│   │   │   └── fbref_scraper.py   # FBref data scraper
│   │   └── processors/
│   │       └── load_fbref_data.py # Load data to DB
│   ├── knowledge_base/            # Soccer knowledge docs
│   │   ├── positions/
│   │   ├── tactics/
│   │   └── metrics/
│   ├── requirements.txt
│   ├── database_schema.sql
│   └── .env.example
├── frontend/                      # Next.js app (to be created)
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (or Supabase account)
- OpenAI API key

### 1. Clone and Setup

```bash
git clone <your-repo>
cd scout_ai
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your credentials
```

### 3. Database Setup

**Option A: Supabase (Recommended - Free)**

1. Go to [supabase.com](https://supabase.com) and create account
2. Create new project
3. Get connection string from Settings > Database
4. Add to `.env` as `DATABASE_URL`

**Option B: Local PostgreSQL**

```bash
# Install PostgreSQL locally
# Create database
createdb scoutai

# Add to .env
DATABASE_URL=postgresql://user:pass@localhost:5432/scoutai
```

**Initialize Database:**

```bash
# Run schema
python -c "from app.database import init_db; init_db()"

# Or manually
psql $DATABASE_URL < database_schema.sql
```

### 4. Scrape Data

```bash
cd data_pipeline/scrapers

# Scrape Premier League (takes ~5-10 minutes)
python fbref_scraper.py

# This creates: premier_league_stats_2024_25.csv
```

### 5. Load Data into Database

```bash
cd ../processors

# Load scraped data
python load_fbref_data.py ../../scrapers/premier_league_stats_2024_25.csv "Premier League"

# Check it worked
python -c "from app.database import get_db_stats; print(get_db_stats())"
```

### 6. Verify Setup

```bash
# Check database has data
python
>>> from app.database import SessionLocal
>>> from app.models import Player
>>> db = SessionLocal()
>>> print(f"Players in DB: {db.query(Player).count()}")
>>> exit()
```

## 📊 Data Pipeline

### Scraping Schedule

**Manual (for now):**
```bash
# Scrape and load Premier League
cd backend/data_pipeline/scrapers
python fbref_scraper.py
cd ../processors
python load_fbref_data.py ../../scrapers/premier_league_stats_2024_25.csv "Premier League"
```

**Automated (future with GitHub Actions):**
- Weekly: Update all stats
- Respects FBref rate limits (3 second delay)
- ~500 players, ~50MB of data

### Adding More Leagues

```python
# Edit fbref_scraper.py main() function
stat_dfs = scraper.scrape_all_stats(
    league="La Liga",  # Change this
    season="2024-2025",
    stat_types=["stats", "shooting", "passing", "gca", "defense", "possession"]
)
```

## 🧠 Knowledge Base (Coming Next)

Write 10-15 markdown documents with soccer expertise:

```
knowledge_base/
├── positions/
│   ├── center_back.md
│   ├── fullback.md
│   ├── midfielder.md
│   ├── winger.md
│   └── striker.md
├── tactics/
│   ├── possession_football.md
│   ├── counter_attacking.md
│   └── pressing_systems.md
└── metrics/
    ├── key_stats_by_position.md
    └── interpreting_per90_stats.md
```

Each document should explain:
- What makes a good player in that position/system
- Key statistics to evaluate
- Tactical requirements
- Common pitfalls in evaluation

## 🤖 AI Agent System (Coming Next)

3-agent simplified architecture:

1. **Query Understanding Agent** - Parse query + get position requirements from KB
2. **Stats Retrieval Agent** - Query database + calculate fit scores
3. **Synthesis Agent** - Generate final report with recommendations

Uses GPT-4o-mini for cost efficiency (~$0.001 per query).

## 🌐 API (Coming Next)

FastAPI backend with endpoints:
- `POST /api/search` - Main scouting query
- `GET /api/players/{id}` - Player profile
- `GET /api/players` - List/filter players
- `POST /api/chat` - Chat interface

## 💻 Frontend (Coming Next)

Next.js app with:
- Landing page with search
- Chat interface (primary UX)
- Player profile pages
- Player cards with stats
- Radar charts (Recharts)

## 📈 Free Tier Limits

**Supabase PostgreSQL:**
- Limit: 500MB storage
- Current usage: ~50MB (1,000 players)
- Room to grow: 10x capacity

**Upstash Redis:**
- Limit: 10K commands/day
- Usage: ~400 cached queries/day
- Plenty of headroom

**Railway:**
- Limit: 500 hours/month
- Usage: 24/7 uptime = ~720 hours
- Solution: Use $5 free credit or scale-to-zero

**OpenAI:**
- Cost: ~$0.001 per query (GPT-4o-mini)
- $20 credit = ~16,000 queries
- Plenty for job search period

## 🚢 Deployment

**Frontend (Vercel):**
```bash
# Connect GitHub repo to Vercel
# Auto-deploys on push to main
```

**Backend (Railway):**
```bash
# Connect GitHub repo to Railway
# Add environment variables
# Auto-deploys on push
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Test scraper
python data_pipeline/scrapers/fbref_scraper.py

# Test database connection
python -c "from app.database import check_db_connection; check_db_connection()"
```

## 📝 Development Roadmap

- [x] Project structure
- [x] Database schema
- [x] FBref scraper
- [x] Data loader
- [ ] Knowledge base documents (10-15 docs)
- [ ] Chroma vector DB setup
- [ ] 3-agent AI system
- [ ] FastAPI backend
- [ ] Next.js frontend
- [ ] Deploy to production
- [ ] Demo video

**Timeline:** 6-7 weeks full-time

## 🎯 Success Metrics

**For Job Search:**
- ✅ Working AI-powered scouting demo
- ✅ Natural language query interface
- ✅ Real data (500+ players, current season)
- ✅ Knowledge-grounded analysis
- ✅ Professional UI
- ✅ Deployed and accessible

**Technical Skills Demonstrated:**
- Full-stack development (Next.js + FastAPI)
- AI/ML integration (LLM, RAG, embeddings)
- Database design and optimization
- Web scraping and data engineering
- System architecture
- Cloud deployment (Vercel, Railway, Supabase)

## 🤝 Contributing

This is a portfolio project, but suggestions welcome!

## 📄 License

MIT

## 🙋 Contact

[Your Name] - [Your Email]
Project Link: [GitHub URL]

---

**Built with:** Python, FastAPI, Next.js, PostgreSQL, OpenAI, Chroma, FBref data

**Status:** 🚧 In Development - Phase 1 Complete (Data Foundation)
