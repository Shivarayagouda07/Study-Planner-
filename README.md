# 🎯 StudyMind AI — Adaptive Study Planner

Full-stack AI-powered study planner built with **React + FastAPI + Claude AI**.

---

## 📁 Project Structure

```
study-planner/
├── frontend/          ← React + Vite (UI)
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── components/
│   │       ├── SchedulePlanner.jsx
│   │       ├── ChatAssistant.jsx
│   │       └── MissedTaskTracker.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
└── backend/           ← FastAPI + Claude AI
    ├── main.py
    ├── requirements.txt
    └── render.yaml
```

---

## 🖥️ Run Locally

### Step 1 — Get Anthropic API Key (FREE credits available)
1. Go to https://console.anthropic.com
2. Sign up → API Keys → Create Key
3. Copy your key

---

### Step 2 — Start the Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and paste your Anthropic API key

# Start the server
uvicorn main:app --reload --port 8000
```

✅ Backend runs at: http://localhost:8000
📖 API docs at: http://localhost:8000/docs

---

### Step 3 — Start the Frontend

```bash
cd frontend

# Install packages
npm install

# Create .env file
cp .env.example .env
# (default points to http://localhost:8000 — no changes needed locally)

# Start React app
npm run dev
```

✅ Frontend runs at: http://localhost:3000

---

## 🌐 Deploy FREE Online

### Backend → Render.com (Free tier)

1. Push your project to GitHub
2. Go to https://render.com → Sign up free
3. Click **New → Web Service**
4. Connect your GitHub repo
5. Settings:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Add Environment Variable:
   - Key: `ANTHROPIC_API_KEY`
   - Value: your key
7. Click **Deploy**

✅ You get a free URL: `https://your-app.onrender.com`

---

### Frontend → Vercel.com (Free domain included)

1. Go to https://vercel.com → Sign up free
2. Click **New Project** → Import your GitHub repo
3. Settings:
   - **Root Directory**: `frontend`
   - **Framework**: Vite
4. Add Environment Variable:
   - Key: `VITE_API_URL`
   - Value: your Render backend URL (e.g. `https://your-app.onrender.com`)
5. Click **Deploy**

✅ You get a FREE domain: `https://study-planner-abc.vercel.app`

---

## 🤖 AI Features

| Feature | Endpoint | Description |
|---|---|---|
| Generate Schedule | `POST /api/schedule` | AI creates prioritized day-by-day study plan |
| Chat Assistant | `POST /api/chat` | Multi-turn study advice chatbot |
| Recovery Plan | `POST /api/recommendations` | Adaptive suggestions for missed tasks |

---

## 🛠️ Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Frontend | React + Vite | Fast, modern, component-based |
| Backend | FastAPI (Python) | Async, fast, great for AI |
| AI | Claude API (Anthropic) | Best reasoning for scheduling |
| Hosting (Frontend) | Vercel | Free, instant deploys |
| Hosting (Backend) | Render | Free tier, supports Python |

---

## 💡 Tips

- **Render free tier sleeps** after 15 min inactivity — first request may be slow (cold start ~30s). Upgrade to paid if needed.
- **Vercel free tier** has no cold starts — frontend is always fast.
- To add a **custom domain** on Vercel: Settings → Domains → Add your domain.
- Free domain providers: https://www.freenom.com or https://freedns.afraid.org
