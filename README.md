# Retell AI Growth Demo

Full-pipeline SaaS demo booking system with AI voice agent callback and analytics dashboard. Built as a growth engineering portfolio project.

## Features

- Landing page with demo booking form (glassmorphism dark theme)
- Mock AI voice agent that simulates callback calls
- Real-time analytics dashboard with Chart.js
- Conversion funnel tracking (Form → Called → Converted)
- Daily trend visualization
- Seed data generator for demo purposes
- Ready for real Retell AI API integration

## Quick Start

```bash
git clone <repo-url>
cd retell-growth-demo

python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000

### Seed Demo Data

```bash
curl -X POST http://localhost:8000/api/seed
```

Then visit http://localhost:8000/dashboard.html to see the analytics dashboard.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/leads | Create a new lead |
| GET | /api/leads | List all leads |
| POST | /api/webhook | Retell call result callback |
| GET | /api/stats | Dashboard metrics & funnel |
| POST | /api/seed | Generate 50-100 demo leads |

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite
- **Frontend:** Vanilla HTML/CSS/JS, Chart.js
- **Voice AI:** Retell AI (mock mode included)

## Connecting Real Retell API

1. Sign up at [retellai.com](https://retellai.com)
2. Copy your API key
3. Create a `.env` file:
   ```
   RETELL_API_KEY=your_key_here
   MOCK_MODE=false
   ```
4. Restart the server

## Architecture

```
Landing Page → FastAPI Backend → SQLite DB
                    ↓
              Retell AI (mock/real)
                    ↓
            Analytics Dashboard
```

## License

MIT
