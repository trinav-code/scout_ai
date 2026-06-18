# ScoutAI Backend

FastAPI backend with AI agents, vector database, and PostgreSQL.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- OpenAI API key
- PostgreSQL database (optional - can use sample data without DB first)

### 1. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
nano .env  # or use your editor
```

**Required in .env:**
```
OPENAI_API_KEY=sk-your-key-here
```

**Optional (for database):**
```
DATABASE_URL=postgresql://user:pass@host:port/database
REDIS_URL=redis://localhost:6379
```

### 2. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 3. Generate Sample Data

```bash
cd data_pipeline
python generate_sample_data.py
cd ..
```

This creates `sample_premier_league_data.csv` with 300 realistic players.

### 4. Initialize Knowledge Base

```bash
cd app
python knowledge_base.py
cd ..
```

This:
- Loads 7 markdown documents from knowledge_base/
- Generates embeddings using OpenAI
- Stores in Chroma vector database
- Takes ~30 seconds, costs ~$0.10

### 5. (Optional) Load Data into Database

If you have a PostgreSQL database configured:

```bash
cd data_pipeline/processors
python load_fbref_data.py ../sample_premier_league_data.csv "Premier League"
cd ../..
```

### 6. Run the API

```bash
# From backend directory
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or:

```bash
cd app
python main.py
```

API will be available at:
- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 📡 API Endpoints

### Health & Info

**GET /**
- Root endpoint with API information

**GET /api/health**
- Health check (database, knowledge base status)

**GET /api/stats**
- System statistics (player counts, leagues, etc.)

### Players

**GET /api/players**
- List and filter players
- Query params: `position`, `age_min`, `age_max`, `league`, `team`, `min_minutes`, `limit`, `offset`
- Example: `/api/players?position=FB&age_max=25&limit=10`

**GET /api/players/{id}**
- Get detailed info for specific player
- Example: `/api/players/123`

### Search (AI-Powered)

**POST /api/search**
- Main scouting query endpoint
- Request body:
```json
{
  "query": "Find progressive fullbacks under 25 in Premier League",
  "max_results": 10
}
```

- Response includes:
  - Parsed query interpretation
  - Top candidates with fit scores
  - AI-generated analysis
  - Player statistics

## 🧪 Testing

### Quick Test

```bash
python test_api.py
```

This tests all endpoints and shows you if everything is working.

### Manual Testing

```bash
# Health check
curl http://localhost:8000/api/health

# List players
curl http://localhost:8000/api/players?limit=5

# Search (AI)
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Find young progressive midfielders", "max_results": 5}'
```

### Interactive Docs

Visit http://localhost:8000/docs for Swagger UI where you can test all endpoints interactively.

## 🏗️ Architecture

```
Backend Components:
├── app/
│   ├── main.py           # FastAPI application & endpoints
│   ├── schemas.py        # Pydantic models (request/response)
│   ├── ai_agents.py      # 3-agent scouting system
│   ├── knowledge_base.py # Vector DB + RAG
│   ├── database.py       # PostgreSQL connection
│   ├── models.py         # SQLAlchemy ORM models
│   └── config.py         # Settings management
├── data_pipeline/
│   ├── generate_sample_data.py    # Sample player data
│   ├── scrapers/fbref_scraper.py  # Real data scraper
│   └── processors/load_data.py    # DB loader
└── knowledge_base/
    ├── positions/  # 5 position guides
    ├── tactics/    # Tactical systems
    └── metrics/    # Stat interpretation
```

## 🤖 AI Agent System

**3-Agent Architecture:**

1. **Agent 1: Query Parser + Position Expert**
   - Parses natural language query
   - Extracts requirements (position, age, style, etc.)
   - Queries knowledge base for position requirements

2. **Agent 2: Stats Retrieval + Scoring**
   - Queries database with filters
   - Calculates per-90 stats
   - Scores players on fit

3. **Agent 3: Synthesis**
   - Combines all perspectives
   - Generates professional scouting report
   - Provides ranked recommendations

**Cost:** ~$0.001 per query (using GPT-4o-mini)

## 📚 Knowledge Base

**7 Documents (17,000 words):**
- Center Back guide
- Full Back guide
- Midfielder guide (CM/DM/AM)
- Winger guide
- Striker guide
- Possession Football tactics
- Statistical Interpretation

**RAG System:**
- Chroma vector database
- OpenAI embeddings (text-embedding-3-small)
- Semantic search for relevant context
- 3-5 most relevant chunks per query

## 🗄️ Database

**Tables:**
- `players` - Player info (name, age, position, team, etc.)
- `player_stats` - Season statistics (50+ stats per player)
- `teams` - Team information
- `competitions` - League information

**Sample Data:**
- 300 players
- 19 Premier League teams
- Current season (2024-25)
- Realistic statistical distributions

## ⚙️ Configuration

**Environment Variables (.env):**

```bash
# Required
OPENAI_API_KEY=sk-...

# Optional (defaults work for MVP)
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
CHROMA_PERSIST_DIR=./chroma_data
ENV=development
LOG_LEVEL=INFO
API_HOST=0.0.0.0
API_PORT=8000
```

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "Database connection failed"
- If you don't have a database, that's OK!
- The AI agent system works without a database
- You just can't use `/api/players` endpoints
- Focus on `/api/search` which uses sample data

### "Knowledge base not initialized"
```bash
cd app
python knowledge_base.py
```

### "OpenAI API key not found"
- Make sure `.env` file exists
- Check `OPENAI_API_KEY` is set
- Restart the API server after editing `.env`

## 📊 API Response Examples

**Search Response:**
```json
{
  "query": "Find progressive fullbacks under 25",
  "candidates_found": 12,
  "top_candidates": [
    {
      "player_id": 123,
      "name": "Player Name",
      "age": 23,
      "team": "Arsenal",
      "position": "FB",
      "stats": {
        "progressive_passes_per90": 5.2,
        "pass_completion_pct": 85.3,
        ...
      },
      "fit_score": 8.7
    }
  ],
  "analysis": "Professional scouting report generated by AI...",
  "filters_applied": {
    "position": "FB",
    "age_range": "Any-25"
  }
}
```

## 🚀 Deployment

**For Production:**

1. Setup PostgreSQL (Supabase free tier)
2. Load real data from FBref
3. Deploy to Railway:
   ```bash
   railway login
   railway init
   railway up
   ```
4. Add environment variables in Railway dashboard
5. Done!

**Cost:** $0/month (all free tiers + your OpenAI credits)

## 📝 Development

**Running in Development:**
```bash
uvicorn app.main:app --reload
```

**Code Structure:**
- `app/main.py` - Add new endpoints here
- `app/schemas.py` - Add new Pydantic models
- `app/ai_agents.py` - Modify AI logic
- `knowledge_base/` - Add more soccer knowledge

**Adding New Knowledge:**
1. Write markdown doc in `knowledge_base/`
2. Run `python app/knowledge_base.py` to re-embed
3. Restart API

## 📖 Further Reading

- FastAPI docs: https://fastapi.tiangolo.com/
- Chroma docs: https://docs.trychroma.com/
- OpenAI API: https://platform.openai.com/docs/

---

**Questions?** Check the main README.md or open an issue!
