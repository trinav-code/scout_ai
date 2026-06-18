# 🚀 Local Setup Guide (5 minutes)

## Backend Setup

### 1. Setup Database & Load Sample Data

```bash
cd /Users/trinav/personal/scout_ai/backend

# Activate virtual environment
source venv/bin/activate

# Setup database and load 300 sample players
python setup_local_db.py
```

**Expected output:**
```
Creating database tables...
✅ Tables created
Loading sample data...
✅ Data loaded successfully!
   - Players added: 300
   - Stats added: 300
```

### 2. Initialize Knowledge Base (Important!)

This embeds the 7 soccer knowledge documents into the vector database.
**Cost: ~$0.10 in OpenAI credits**

```bash
cd app
python knowledge_base.py
```

**Expected output:**
```
Loading knowledge base documents...
Embedding XX document sections...
✅ Knowledge base loaded: XX sections
```

This takes ~30-60 seconds.

### 3. Start Backend Server

```bash
# From backend/app directory
python main.py

# OR from backend/ directory
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Keep this terminal open!**

### 4. Test Backend (New Terminal)

```bash
curl http://localhost:8000/api/health
```

**Should return:**
```json
{"status":"healthy","database":"connected"}
```

---

## Frontend Setup

Open a **NEW terminal** (keep backend running).

### 1. Install Dependencies

```bash
cd /Users/trinav/personal/scout_ai/frontend
npm install
```

Takes 2-3 minutes.

### 2. Start Frontend

```bash
npm run dev
```

**Expected output:**
```
- ready started server on 0.0.0.0:3000
- Local:        http://localhost:3000
```

---

## Test It! 🎉

1. Open browser: **http://localhost:3000**

2. You should see:
   - ScoutAI header
   - Chat interface
   - 4 example queries

3. Click: **"Find progressive fullbacks under 25"**

4. Wait 3-5 seconds for AI analysis

5. See results:
   - AI analysis text
   - 5 player cards with stats

---

## Quick Command Reference

### Start Everything (2 terminals needed)

**Terminal 1 - Backend:**
```bash
cd /Users/trinav/personal/scout_ai/backend
source venv/bin/activate
uvicorn app.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd /Users/trinav/personal/scout_ai/frontend
npm run dev
```

### Stop Everything

Press `Ctrl+C` in both terminals.

---

## Troubleshooting

**"Module not found" error:**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

**"OpenAI API key not found":**
```bash
# Check .env file
cat backend/.env | grep OPENAI_API_KEY
```

**Backend won't start:**
```bash
# Check if port 8000 is in use
lsof -i :8000
# Kill if needed
kill -9 <PID>
```

**Frontend connection error:**
- Make sure backend is running first
- Check http://localhost:8000/api/health

---

## Files Created

After setup, you should see:
- `backend/scout_ai.db` - SQLite database with 300 players
- `backend/chroma_data/` - Vector database with knowledge
- `frontend/node_modules/` - NPM packages

---

**Total setup time: ~5 minutes**
**First query time: ~5 seconds**
**Subsequent queries: ~3 seconds**
