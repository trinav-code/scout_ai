# ScoutAI Frontend

Next.js 14 chat interface for AI-powered soccer player scouting.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- npm or yarn
- Backend API running on http://localhost:8000

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.local.example .env.local

# Edit if backend is on different URL
# Default: http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## 📁 Project Structure

```
frontend/
├── app/
│   ├── layout.tsx       # Root layout
│   ├── page.tsx         # Home/chat page
│   └── globals.css      # Global styles
├── components/
│   ├── ChatInterface.tsx  # Main chat UI
│   └── PlayerCard.tsx     # Player result cards
├── lib/
│   └── api.ts           # Backend API client
└── package.json
```

## 🎨 Features

### Chat Interface
- Natural language query input
- Example queries for quick start
- Real-time search with loading states
- Beautiful glassmorphism design

### Player Cards
- Fit score visualization (color-coded)
- Key statistics displayed
- Per-90 metrics
- Team and position info

### Design
- Dark mode by default
- Gradient accents (blue/green/orange)
- Glassmorphism effects
- Responsive layout
- Smooth animations

## 🔌 API Integration

The frontend connects to the FastAPI backend at `NEXT_PUBLIC_API_URL`.

**Endpoints Used:**
- `POST /api/search` - Main search functionality
- `GET /api/health` - Health check (optional)
- `GET /api/stats` - System stats (optional)

**Example API Call:**
```typescript
import { api } from '@/lib/api'

const results = await api.search({
  query: 'Find progressive fullbacks under 25',
  max_results: 5
})
```

## 🎨 Customization

### Colors

Edit `tailwind.config.ts`:
```typescript
colors: {
  primary: '#0066FF',    // Blue
  secondary: '#00FF66',  // Green
  accent: '#FF6600',     // Orange
  dark: '#0A0E27',       // Navy
}
```

### Example Queries

Edit `ChatInterface.tsx`:
```typescript
const exampleQueries = [
  "Your custom query 1",
  "Your custom query 2",
  // ...
]
```

## 🧪 Testing

### Manual Testing
1. Start backend: `cd backend && uvicorn app.main:app --reload`
2. Start frontend: `npm run dev`
3. Open browser to http://localhost:3000
4. Try example queries

### Check API Connection
```bash
# Make sure backend is running
curl http://localhost:8000/api/health

# If not working:
# 1. Check NEXT_PUBLIC_API_URL in .env.local
# 2. Check backend is running
# 3. Check CORS is configured
```

## 🐛 Troubleshooting

### "Failed to search players"
- **Check**: Is backend running? (`http://localhost:8000`)
- **Check**: Is `NEXT_PUBLIC_API_URL` correct in `.env.local`?
- **Check**: CORS configured in backend (should allow `http://localhost:3000`)

### Styling Not Working
```bash
# Rebuild Tailwind
rm -rf .next
npm run dev
```

### API Errors
- Check browser console (F12) for detailed errors
- Check Network tab for failed requests
- Verify backend logs

## 🚀 Production Build

### Build for Production
```bash
npm run build
npm start
```

### Deploy to Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Add environment variable in Vercel dashboard:
# NEXT_PUBLIC_API_URL = https://your-backend-url.com
```

## 📊 Performance

- **Bundle Size**: ~200KB (gzipped)
- **First Load**: <2s
- **Search Latency**: 3-5s (depends on AI backend)

## 🎯 Future Enhancements

**Planned Features:**
- [ ] Player comparison view
- [ ] Save search history
- [ ] Export results as PDF
- [ ] Advanced filters sidebar
- [ ] Radar charts for player stats
- [ ] Dark/light mode toggle
- [ ] Mascot animations
- [ ] Real-time stats updates

## 📖 Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Fonts**: Inter (Google Fonts)

## 🤝 Contributing

This is a portfolio project, but suggestions welcome!

## 📝 License

MIT

---

**Built with:** Next.js 14, TypeScript, Tailwind CSS
**Part of:** ScoutAI - AI-Powered Soccer Scouting Platform
