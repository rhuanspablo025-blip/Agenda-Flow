import secrets

from fastapi import APIRouter, Header, HTTPException, status

from app.config import get_settings
from app.dependencies import DatabaseSession
from app.services.reminders import send_due_reminders

router = APIRouter(prefix="/internal", tags=["internal"])


@router.post("/reminders/send")
async def process_reminders(db: DatabaseSession, x_cron_secret: str | None = Header(default=None)) -> dict[str, int]:
    configured_secret = get_settings().reminder_cron_secret
    if not configured_secret or not x_cron_secret or not secrets.compare_digest(x_cron_secret, configured_secret):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Nao autorizado.")
    return {"sent": await send_due_reminders(db)}