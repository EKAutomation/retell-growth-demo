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
