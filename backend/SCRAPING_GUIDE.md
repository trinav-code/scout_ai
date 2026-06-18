# Data Scraping Guide

## 🚨 FBref Anti-Bot Protection

FBref actively blocks automated scraping (403 Forbidden errors). This is expected and intentional on their part.

## ✅ Working Solutions

### Option 1: Manual Download (Recommended for MVP)

**Steps:**

1. Go to FBref Premier League stats page:
   https://fbref.com/en/comps/9/2024-2025/stats/2024-2025-Premier-League-Stats

2. Scroll to the "Standard Stats" table

3. Click the "Share & Export" dropdown above the table

4. Click "Get table as CSV (for Excel)"

5. Copy the CSV data and save to a file: `premier_league_stats_2024_25.csv`

6. Repeat for other stat tables if needed:
   - Shooting: https://fbref.com/en/comps/9/2024-2025/shooting/2024-2025-Premier-League-Stats
   - Passing: https://fbref.com/en/comps/9/2024-2025/passing/2024-2025-Premier-League-Stats
   - Defense: https://fbref.com/en/comps/9/2024-2025/defense/2024-2025-Premier-League-Stats
   - Possession: https://fbref.com/en/comps/9/2024-2025/possession/2024-2025-Premier-League-Stats

7. Load into database:
   ```bash
   cd backend/data_pipeline/processors
   python load_fbref_data.py premier_league_stats_2024_25.csv "Premier League"
   ```

**Pros:**
- ✅ Works immediately
- ✅ No technical issues
- ✅ Respects FBref's terms
- ✅ Perfect for MVP/demo

**Cons:**
- ❌ Manual process
- ❌ Need to update weekly (for job search, once is fine)

---

### Option 2: Browser Automation (For Production)

Use Selenium or Playwright to scrape with a real browser.

**Install:**
```bash
pip install selenium playwright
playwright install chromium
```

**Example with Playwright:**
```python
from playwright.sync_api import sync_playwright

def scrape_with_browser(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        page.wait_for_load_state("networkidle")
        content = page.content()
        browser.close()
        return content

# Then parse with pandas as before
```

**Pros:**
- ✅ Automated
- ✅ Works with most sites
- ✅ Handles JavaScript

**Cons:**
- ❌ Slower (2-5 seconds per page)
- ❌ More resource intensive
- ❌ Requires browser installation
- ❌ Overkill for MVP

---

### Option 3: Use Sample Data (For Quick Testing)

I'll create a sample data generator with realistic stats.

**Usage:**
```bash
cd backend/data_pipeline
python generate_sample_data.py
```

**Pros:**
- ✅ Instant
- ✅ Perfect for development
- ✅ Can test full system

**Cons:**
- ❌ Not real data
- ❌ Less impressive for demo

---

## 📋 Recommendation

**For your MVP:**

1. **Manually download** Premier League stats from FBref (takes 5 minutes)
2. **Load into database** with our loader script
3. **Build the rest of the system** with real data
4. **For demo video**: Show the real data working
5. **For interviews**: Explain the scraping challenge and solutions

**This is actually good** - shows you understand:
- Real-world constraints
- Ethical scraping practices
- Problem-solving when tools don't work
- Pragmatic engineering decisions

---

## 🔄 Future Enhancements

**After MVP/Job Search:**

1. **Playwright scraper**: Implement browser automation
2. **Scraping service**: Use ScraperAPI or Bright Data ($30-50/month)
3. **Official API**: Check if FBref/StatsBomb has data partnerships
4. **Alternative sources**: Explore other free soccer data sources

---

## ⚖️ Legal & Ethical Notes

- FBref allows manual downloads (they provide CSV export)
- Automated scraping is discouraged (hence 403 blocks)
- For portfolio/education use: Manual download is ethical
- For commercial use: Would need to license data or use official APIs

**Our approach**: Manual download for MVP respects their wishes while still demonstrating technical skills.
