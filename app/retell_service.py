import asyncio
import random
from app.database import Lead, CallLog

OUTCOMES = ["converted"] * 4 + ["no_answer"] * 3 + ["callback_requested"] * 3

async def initiate_call(lead_id: int, db, mock: bool = True):
    lead = db.get(Lead, lead_id)
    if not lead:
        return
    lead.status = "calling"
    db.commit()

    if mock:
        await asyncio.sleep(random.uniform(1, 3))
        outcome = random.choice(OUTCOMES)
        duration = random.randint(15, 120)
        call_log = CallLog(
            lead_id=lead_id,
            duration_seconds=duration,
            outcome=outcome,
            retell_call_id=f"mock_{lead_id}_{random.randint(1000,9999)}"
        )
        db.add(call_log)
        lead.status = outcome
        db.commit()
    else:
        # Real Retell API call — implemented when API key available
        pass
