import uuid
from datetime import date

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.dependencies import DatabaseSession
from app.models import Appointment, Professional, Service, Shop
from app.schemas import AppointmentOutput, PublicAppointmentInput, PublicShopOutput, SlotOutput
from app.services.availability import appointment_is_available, available_slots
from app.services.whatsapp import send_whatsapp_message

router = APIRouter(prefix="/public", tags=["public"])


async def get_public_shop(db: DatabaseSession, slug: str) -> Shop:
    shop = await db.scalar(
        select(Shop)
        .options(selectinload(Shop.services), selectinload(Shop.professionals))
        .where(Shop.slug == slug)
    )
    if shop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estabelecimento nao encontrado.")
    return shop


@router.get("/{slug}", response_model=PublicShopOutput)
async def public_shop(slug: str, db: DatabaseSession) -> dict[str, object]:
    shop = await get_public_shop(db, slug)
    return {
        "name": shop.name,
        "slug": shop.slug,
        "timezone": shop.timezone,
        "services": [service for service in shop.services if service.active],
        "professionals": [professional for professional in shop.professionals if professional.active],
    }


@router.get("/{slug}/slots", response_model=list[SlotOutput])
async def get_slots(slug: str, professional_id: uuid.UUID, service_id: uuid.UUID, day: date, db: DatabaseSession) -> list[dict[str, object]]:
    shop = await get_public_shop(db, slug)
    professional = await db.scalar(select(Professional).where(Professional.id == professional_id, Professional.shop_id == shop.id, Professional.active.is_(True)))
    service = await db.scalar(select(Service).where(Service.id == service_id, Service.shop_id == shop.id, Service.active.is_(True)))
    if professional is None or service is None:
        raise HTTPException(status_code=404, detail="Servico ou profissional nao encontrado.")
    return [{"starts_at": starts_at, "ends_at": ends_at} for starts_at, ends_at in await available_slots(db, professional, service, day)]


@router.post("/{slug}/appointments", response_model=AppointmentOutput, status_code=status.HTTP_201_CREATED)
async def book_appointment(slug: str, data: PublicAppointmentInput, db: DatabaseSession, background_tasks: BackgroundTasks) -> Appointment:
    shop = await get_public_shop(db, slug)
    professional = await db.scalar(select(Professional).where(Professional.id == data.professional_id, Professional.shop_id == shop.id, Professional.active.is_(True)))
    service = await db.scalar(select(Service).where(Service.id == data.service_id, Service.shop_id == shop.id, Service.active.is_(True)))
    if professional is None or service is None:
        raise HTTPException(status_code=404, detail="Servico ou profissional nao encontrado.")
    try:
        is_available, ends_at = await appointment_is_available(db, professional, service, data.starts_at)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    if not is_available:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Este horario nao esta mais disponivel.")

    appointment = Appointment(shop_id=shop.id, professional_id=professional.id, service_id=service.id, ends_at=ends_at, **data.model_dump())
    db.add(appointment)
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Este horario acabou de ser reservado.") from error
    await db.refresh(appointment)
    background_tasks.add_task(send_whatsapp_message, appointment.customer_phone, f"Agendamento confirmado para {appointment.starts_at.strftime('%d/%m as %H:%M')}.")
    return appointment