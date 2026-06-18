# 🚀 ScoutAI Quick Start Guide

## Prerequisites

✅ You should have:
- Python 3.11+ installed
- Node.js 18+ installed
- OpenAI API key

## Step-by-Step Setup

### Part 1: Backend Setup (10 minutes)

#### 1. Setup Environment File

```bash
cd backend
cp .env.example .env
```

Now edit `.env` and add your OpenAI API key:
```bash
nano .env  # or open in your editor
```

Add this line:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

Save and close.

#### 2. Create Virtual Environment & Install Dependencies

```bash
# Create venv
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (takes 2-3 minutes)
pip install -r requirements.txt
```

#### 3. Generate Sample Data (if not already done)

```bash
cd data_pipeline
python generate_sample_data.py
cd ..
```

You should see: "Sample Data Generated! 300 players"

#### 4. Initialize Knowledge Base (IMPORTANT!)

This embeds the 7 knowledge documents into Chroma vector database.
**Cost: ~$0.10 in OpenAI credits**

```bash
cd app
python knowledge_base.py
```

You'll see:
- Loading documents...
- Embedding sections...
- Knowledge base loaded: XX sections
- Test query results

This takes ~30-60 seconds.

#### 5. Start the Backend API

```bash
# From backend/app directory
python main.py

# OR use uvicorn directly
cd ..  # back to backend/
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Keep this terminal open!** Backend is now running.

#### 6. Test Backend (Open New Terminal)

```bash
# Test health endpoint
curl http://localhost:8000/api/health

# Should return: {"status":"healthy","database":"connected",...}
```

If you see `"status":"healthy"` - backend is working! ✅

---

### Part 2: Frontend Setup (5 minutes)

Open a **NEW terminal window** (keep backend running in first terminal).

#### 1. Install Dependencies

```bash
cd frontend
npm install
```

This takes 2-3 minutes.

#### 2. Create Environment File (Optional)

```bash
cp .env.local.example .env.local
```

Default is `http://localhost:8000` which should work.

#### 3. Start Frontend

```bash
npm run dev
```

You should see:
```
- ready started server on 0.0.0.0:3000
- Local:        http://localhost:3000
```

---

### Part 3: Test It! 🎉

1. **Open your browser:** http://localhost:3000

2. **You should see:**
   - "ScoutAI" header
   - "Discover Hidden Gems" title
   - Chat interface with example queries
   - 4 clickable example queries

3. **Try an example query:**
   - Click: "Find progressive fullbacks under 25"
   - You should see: "Analyzing players..." (with animated dots)
   - After 3-5 seconds: AI analysis + player cards

4. **Check the results:**
   - Should show 5 player cards
   - Each card has: name, age, team, position
   - Fit score (colored green/yellow/orange)
   - Stats: matches, minutes, pass %, progressive passes, etc.

5. **Try your own query:**
   - Type: "Find young creative midfielders"
   - Press Enter or click "Search"

---

## Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
# Make sure venv is activated
source venv/bin/activate
pip install -r requirements.txt
```

**"OpenAI API key not found":**
```bash
# Check .env file exists in backend/
cat .env | grep OPENAI_API_KEY

# If empty, edit it
nano .env
# Add: OPENAI_API_KEY=sk-your-key
```

**"Knowledge base not initialized":**
```bash
cd backend/app
python knowledge_base.py
```

**Backend won't start:**
```bash
# Check if port 8000 is already in use
lsof -i :8000

# Kill existing process if needed
kill -9 <PID>
```

### Frontend Issues

**"Failed to search players" error:**
- Check backend is running: `curl http://localhost:8000/api/health`
- Check CORS: backend should allow `http://localhost:3000`
- Check .env.local has correct API URL

**npm install fails:**
```bash
# Clear cache and retry
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

**Port 3000 already in use:**
```bash
# Use different port
npm run dev -- -p 3001
# Then open http://localhost:3001
```

### API Query Issues

**"No players found":**
- This is OK! Sample data is random
- Try different queries
- Check backend logs for errors

**Query takes too long:**
- First query is slow (~10s) due to cold start
- Subsequent queries are faster (~3-5s)
- This is normal with OpenAI API

**"Rate limit exceeded":**
- You've hit OpenAI rate limits
- Wait a few minutes
- Or upgrade OpenAI account

---

## What to Expect

### Backend Terminal Should Show:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000

# When you search:
INFO:     Processing query: Find progressive fullbacks under 25
INFO:     Agent 1: Parsing query...
INFO:     Agent 2: Retrieving and scoring players...
INFO:     Agent 3: Synthesizing final report...
INFO:     POST /api/search 200 OK
```

### Frontend Should Show:
1. Your query in blue bubble (right side)
2. "Analyzing players..." with animated dots
3. AI analysis text in glass bubble (left side)
4. Player cards below analysis
5. Each card with fit score and stats

### Example Result:
```
User: "Find progressive fullbacks under 25"

AI: "I've analyzed the database and found 12 candidates matching
your criteria. Here are the top 5 progressive fullbacks under
25, ranked by their tactical fit...

[Analysis paragraph about the players]"

[Player Card 1] - Score: 8.7/10
[Player Card 2] - Score: 8.3/10
[Player Card 3] - Score: 7.9/10
...
```

---

## Quick Test Checklist

- [ ] Backend starts without errors
- [ ] `curl http://localhost:8000/api/health` returns healthy
- [ ] Frontend loads at http://localhost:3000
- [ ] Can click example query
- [ ] See "Analyzing players..." loading state
- [ ] Results appear after 3-5 seconds
- [ ] Player cards display correctly
- [ ] Can type custom query
- [ ] Stats look reasonable

---

## If Everything Works 🎉

Congratulations! You have:
- ✅ AI-powered scouting system running
- ✅ 300 sample players in database
- ✅ 7 knowledge documents embedded
- ✅ Natural language queries working
- ✅ Professional UI displaying results

Try these queries:
- "Find goal-scoring wingers"
- "Show me young center backs who can pass"
- "Progressive center midfielders under 23"
- "Find strikers with good finishing"

---

## Stopping the App

**Backend:**
- Press `Ctrl+C` in backend terminal
- Or close terminal

**Frontend:**
- Press `Ctrl+C` in frontend terminal
- Or close terminal

**Restart:**
```bash
# Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Frontend (new terminal)
cd frontend
npm run dev
```

---

## Next Steps

**If it works:**
- Try different queries
- Check the AI analysis quality
- Look at player stats
- Test edge cases
- Share with friends!

**If you want to deploy:**
- See DEPLOYMENT.md (coming next)
- Deploy backend to Railway
- Deploy frontend to Vercel
- Use production database

**If you want to enhance:**
- Add more knowledge documents
- Add real FBref data
- Add player comparisons
- Add radar charts
- Improve UI

---

## Need Help?

**Check logs:**
- Backend: Look at terminal where uvicorn is running
- Frontend: Check browser console (F12)
- Network: Check Network tab in browser dev tools

**Common issues:**
1. Wrong directory - make sure you're in backend/ or frontend/
2. Virtual env not activated - run `source venv/bin/activate`
3. Dependencies not installed - run `pip install -r requirements.txt`
4. Backend not running - start it first before frontend
5. OpenAI key not set - check .env file

**Still stuck?**
- Check STATUS.md for progress
- Check BACKEND_README.md for backend details
- Check frontend/README.md for frontend details
- Review error messages carefully

---

**Good luck! You've got this! 🚀**
