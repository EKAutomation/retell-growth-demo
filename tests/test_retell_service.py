# tests/test_retell_service.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, Lead, CallLog
from app.retell_service import initiate_call

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.mark.asyncio
async def test_mock_call_updates_lead_status(db_session):
    lead = Lead(name="Test", email="t@t.com", phone="+1234567890", company="Co")
    db_session.add(lead)
    db_session.commit()
    await initiate_call(lead.id, db_session, mock=True)
    db_session.refresh(lead)
    assert lead.status in ("converted", "no_answer", "callback_requested")

@pytest.mark.asyncio
async def test_mock_call_creates_call_log(db_session):
    lead = Lead(name="Test", email="t@t.com", phone="+1234567890", company="Co")
    db_session.add(lead)
    db_session.commit()
    await initiate_call(lead.id, db_session, mock=True)
    logs = db_session.query(CallLog).filter_by(lead_id=lead.id).all()
    assert len(logs) == 1
    assert logs[0].duration_seconds > 0
    assert logs[0].outcome in ("converted", "no_answer", "callback_requested")
