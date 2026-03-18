import random
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Depends, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from typing import Literal
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import init_db, get_db, Lead, CallLog
from app.retell_service import initiate_call
from app.config import MOCK_MODE

app = FastAPI(title="Retell Growth Demo")

@app.on_event("startup")
def startup():
    init_db()

# --- Pydantic models ---

class LeadCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=1, max_length=30)
    company: str = Field(..., min_length=1, max_length=200)

VALID_OUTCOMES = Literal["converted", "no_answer", "callback_requested"]

class WebhookPayload(BaseModel):
    lead_id: int
    outcome: VALID_OUTCOMES
    duration_seconds: int
    retell_call_id: str

# --- Routes ---

@app.post("/api/leads")
def create_lead(lead: LeadCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    db_lead = Lead(**lead.model_dump())
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    if MOCK_MODE:
        background_tasks.add_task(_run_mock_call, db_lead.id)
    return _lead_dict(db_lead)

def _run_mock_call(lead_id: int):
    import asyncio
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        asyncio.run(initiate_call(lead_id, db, mock=True))
    finally:
        db.close()

@app.get("/api/leads")
def list_leads(db: Session = Depends(get_db)):
    leads = db.query(Lead).order_by(Lead.created_at.desc()).all()
    result = []
    for lead in leads:
        d = _lead_dict(lead)
        last_call = db.query(CallLog).filter_by(lead_id=lead.id).order_by(CallLog.created_at.desc()).first()
        d["call_duration"] = last_call.duration_seconds if last_call else None
        result.append(d)
    return result

@app.post("/api/webhook")
def webhook(payload: WebhookPayload, db: Session = Depends(get_db)):
    lead = db.get(Lead, payload.lead_id)
    if not lead:
        return {"error": "lead not found"}
    lead.status = payload.outcome
    call_log = CallLog(
        lead_id=payload.lead_id,
        duration_seconds=payload.duration_seconds,
        outcome=payload.outcome,
        retell_call_id=payload.retell_call_id
    )
    db.add(call_log)
    db.commit()
    db.refresh(lead)
    return _lead_dict(lead)

@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Lead).count()
    called = db.query(Lead).filter(Lead.status.in_(["converted", "no_answer", "callback_requested"])).count()
    converted = db.query(Lead).filter_by(status="converted").count()
    avg_dur = db.query(func.avg(CallLog.duration_seconds)).scalar() or 0

    # Daily trend — last 14 days
    daily_trend = []
    for i in range(13, -1, -1):
        day = datetime.now(timezone.utc) - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        leads_count = db.query(Lead).filter(Lead.created_at >= day_start, Lead.created_at < day_end).count()
        conv_count = db.query(Lead).filter(Lead.created_at >= day_start, Lead.created_at < day_end, Lead.status == "converted").count()
        daily_trend.append({"date": day_start.strftime("%Y-%m-%d"), "leads": leads_count, "conversions": conv_count})

    return {
        "total_leads": total,
        "called": called,
        "converted": converted,
        "conversion_rate": round((converted / called * 100), 1) if called > 0 else 0,
        "avg_call_duration": round(avg_dur),
        "daily_trend": daily_trend,
        "funnel": {
            "form_filled": total,
            "called": called,
            "converted": converted
        }
    }

@app.post("/api/seed")
def seed_data(db: Session = Depends(get_db)):
    first_names = ["Alice", "Bob", "Carol", "David", "Eva", "Frank", "Grace", "Henry", "Ivy", "Jack"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Wilson", "Taylor"]
    companies = ["Acme Corp", "TechFlow", "DataSync", "CloudNine", "Quantum Labs", "NovaSoft", "PulseAI", "Vertex Inc", "Skyline", "BlueShift"]
    statuses = ["converted"] * 4 + ["no_answer"] * 3 + ["callback_requested"] * 3
    count = random.randint(50, 100)
    for i in range(count):
        days_ago = random.randint(0, 13)
        hours_ago = random.randint(0, 23)
        created = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=hours_ago)
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        status = random.choice(statuses)
        lead = Lead(
            name=f"{fname} {lname}",
            email=f"{fname.lower()}.{lname.lower()}@example.com",
            phone=f"+1{random.randint(2000000000, 9999999999)}",
            company=random.choice(companies),
            status=status,
            created_at=created
        )
        db.add(lead)
        db.flush()
        duration = random.randint(15, 120)
        call_log = CallLog(
            lead_id=lead.id,
            duration_seconds=duration,
            outcome=status,
            retell_call_id=f"mock_seed_{lead.id}",
            created_at=created + timedelta(minutes=random.randint(1, 30))
        )
        db.add(call_log)
    db.commit()
    return {"created": count}

def _lead_dict(lead: Lead) -> dict:
    return {
        "id": lead.id,
        "name": lead.name,
        "email": lead.email,
        "phone": lead.phone,
        "company": lead.company,
        "status": lead.status,
        "created_at": lead.created_at.isoformat() if lead.created_at else None
    }

# Mount static files last — but only if directory exists
import os
if os.path.isdir("static"):
    app.mount("/", StaticFiles(directory="static", html=True), name="static")
