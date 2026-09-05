from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Appointment, AppointmentStatus, Availability, Professional, Service

SAO_PAULO = ZoneInfo("America/Sao_Paulo")
SLOT_INTERVAL_MINUTES = 30


def to_sao_paulo(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("A data deve incluir fuso horario.")
    return value.astimezone(SAO_PAULO)


async def appointment_is_available(
    db: AsyncSession,
    professional: Professional,
    service: Service,
    starts_at: datetime,
) -> tuple[bool, datetime]:
    local_start = to_sao_paulo(starts_at)
    local_end = local_start + timedelta(minutes=service.duration_minutes)
    if local_start.date() != local_end.date():
        return False, local_end.astimezone(UTC)
    windows = (await db.scalars(
        select(Availability).where(
            Availability.professional_id == professional.id,
            Availability.weekday == local_start.weekday(),
            Availability.start_time <= local_start.time().replace(tzinfo=None),
            Availability.end_time >= local_end.time().replace(tzinfo=None),
        )
    )).all()
    if not windows or local_start < datetime.now(SAO_PAULO):
        return False, local_end.astimezone(UTC)

    starts_utc = local_start.astimezone(UTC)
    ends_utc = local_end.astimezone(UTC)
    conflicting = await db.scalar(
        select(Appointment.id).where(
            Appointment.professional_id == professional.id,
            Appointment.status == AppointmentStatus.confirmed,
            Appointment.starts_at < ends_utc,
            Appointment.ends_at > starts_utc,
        ).limit(1)
    )
    return conflicting is None, ends_utc


async def available_slots(db: AsyncSession, professional: Professional, service: Service, target_date: date) -> list[tuple[datetime, datetime]]:
    windows = (await db.scalars(
        select(Availability).where(
            Availability.professional_id == professional.id,
            Availability.weekday == target_date.weekday(),
        ).order_by(Availability.start_time)
    )).all()
    slots: list[tuple[datetime, datetime]] = []
    for window in windows:
        current = datetime.combine(target_date, window.start_time, SAO_PAULO)
        limit = datetime.combine(target_date, window.end_time, SAO_PAULO)
        while current + timedelta(minutes=service.duration_minutes) <= limit:
            is_available, ends_at = await appointment_is_available(db, professional, service, current)
            if is_available:
                slots.append((current.astimezone(UTC), ends_at))
            current += timedelta(minutes=SLOT_INTERVAL_MINUTES)
    return slots