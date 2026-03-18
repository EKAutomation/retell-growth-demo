import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, Lead, CallLog

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

def test_create_lead(db_session):
    lead = Lead(name="Test User", email="test@example.com", phone="+1234567890", company="TestCo")
    db_session.add(lead)
    db_session.commit()
    assert lead.id is not None
    assert lead.status == "new"
    assert lead.created_at is not None

def test_create_call_log(db_session):
    lead = Lead(name="Test User", email="test@example.com", phone="+1234567890", company="TestCo")
    db_session.add(lead)
    db_session.commit()
    call_log = CallLog(lead_id=lead.id, duration_seconds=45, outcome="converted", retell_call_id="mock_123")
    db_session.add(call_log)
    db_session.commit()
    assert call_log.id is not None
    assert call_log.lead_id == lead.id

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_create_lead_endpoint():
    response = client.post("/api/leads", json={
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1234567890",
        "company": "Acme Inc"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Jane Doe"
    assert data["status"] == "new"
    assert "id" in data

def test_get_leads_endpoint():
    client.post("/api/leads", json={
        "name": "Jane", "email": "j@e.com", "phone": "+1", "company": "Co"
    })
    response = client.get("/api/leads")
    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_get_stats_endpoint():
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_leads" in data
    assert "funnel" in data
    assert "daily_trend" in data

def test_webhook_endpoint():
    lead_resp = client.post("/api/leads", json={
        "name": "Jane", "email": "j@e.com", "phone": "+1", "company": "Co"
    })
    lead_id = lead_resp.json()["id"]
    response = client.post("/api/webhook", json={
        "lead_id": lead_id,
        "outcome": "converted",
        "duration_seconds": 60,
        "retell_call_id": "retell_abc123"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "converted"

def test_seed_endpoint():
    response = client.post("/api/seed")
    assert response.status_code == 200
    data = response.json()
    assert data["created"] >= 50
