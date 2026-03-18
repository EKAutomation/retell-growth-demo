# Retell AI Growth Demo

Full-pipeline SaaS demo booking system with AI voice agent callback and analytics dashboard. Built as a growth engineering portfolio project.

## Screenshots

### Landing Page
![Landing Page](screenshots/01-landing-page.png)

### Form Submission → Success
![Form Filled](screenshots/02-form-filled.png)
![Success State](screenshots/03-success-state.png)

### Analytics Dashboard
![Dashboard](screenshots/04-dashboard.png)

### API Documentation
![API Docs](screenshots/05-api-docs.png)

---

## Nasil Calisir?

Bu proje, bir SaaS sirketi icin **otomatik lead toplama ve sesli arama pipeline'i** gosteriyor:

```
1. Ziyaretci siteye gelir → "Book Demo" formunu doldurur
2. Backend lead'i veritabanina kaydeder
3. AI voice agent otomatik olarak musteriye geri arar (mock modda simule edilir)
4. Arama sonucu kaydedilir: converted (%40), no_answer (%30), callback (%30)
5. Tum metrikler dashboard'da canli olarak goruntulenir
```

### Neden Bu Proje?

Growth Engineering rolu icin "full loop" yetkinligini gostermek amacli:
- **Lead Capture**: Landing page ile ziyaretciyi lead'e cevirme
- **Automated Outreach**: AI voice agent ile otomatik geri arama
- **Analytics**: Conversion funnel, gunluk trend ve KPI takibi
- **Mock Mode**: API key olmadan bile calisir, demo icin hazir

---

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
