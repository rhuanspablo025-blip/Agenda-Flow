from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Appointment, AppointmentStatus
from app.services.availability import SAO_PAULO
from app.services.whatsapp import send_whatsapp_message


async def send_due_reminders(db: AsyncSession) -> int:
    now = datetime.now(UTC)
    appointments = (await db.scalars(
        select(Appointment)
        .where(
            Appointment.status == AppointmentStatus.confirmed,
            Appointment.reminder_sent_at.is_(None),
            Appointment.starts_at >= now + timedelta(hours=23, minutes=45),
            Appointment.starts_at <= now + timedelta(hours=24, minutes=15),
        )
        .with_for_update(skip_locked=True)
    )).all()
    sent = 0
    for appointment in appointments:
        message = f"Lembrete: seu agendamento e em {appointment.starts_at.astimezone(SAO_PAULO).strftime('%d/%m as %H:%M')}."
        if await send_whatsapp_message(appointment.customer_phone, message):
            appointment.reminder_sent_at = now
            sent += 1
    await db.commit()
    return sent