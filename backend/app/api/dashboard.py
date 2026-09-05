import uuid
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select

from app.dependencies import CurrentUser, DatabaseSession
from app.models import Appointment, AppointmentStatus, Availability, Professional, Service, Shop
from app.schemas import (
    AppointmentOutput,
    AppointmentStatusInput,
    AvailabilityInput,
    AvailabilityOutput,
    ProfessionalInput,
    ProfessionalOutput,
    ServiceInput,
    ServiceOutput,
    ShopOutput,
    ShopUpdateInput,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
SAO_PAULO = ZoneInfo("America/Sao_Paulo")


async def get_owned_professional(db: DatabaseSession, user: CurrentUser, professional_id: uuid.UUID) -> Professional:
    professional = await db.scalar(select(Professional).where(Professional.id == professional_id, Professional.shop_id == user.shop_id))
    if professional is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profissional nao encontrado.")
    return professional


@router.get("/shop", response_model=ShopOutput)
async def get_shop(user: CurrentUser, db: DatabaseSession) -> Shop:
    shop = await db.get(Shop, user.shop_id)
    assert shop is not None
    return shop


@router.put("/shop", response_model=ShopOutput)
async def update_shop(data: ShopUpdateInput, user: CurrentUser, db: DatabaseSession) -> Shop:
    shop = await db.get(Shop, user.shop_id)
    assert shop is not None
    shop.name = data.name
    shop.whatsapp_number = data.whatsapp_number
    await db.commit()
    await db.refresh(shop)
    return shop


@router.get("/services", response_model=list[ServiceOutput])
async def list_services(user: CurrentUser, db: DatabaseSession) -> list[Service]:
    return list((await db.scalars(select(Service).where(Service.shop_id == user.shop_id).order_by(Service.name))).all())


@router.post("/services", response_model=ServiceOutput, status_code=status.HTTP_201_CREATED)
async def create_service(data: ServiceInput, user: CurrentUser, db: DatabaseSession) -> Service:
    service = Service(shop_id=user.shop_id, **data.model_dump())
    db.add(service)
    await db.commit()
    await db.refresh(service)
    return service


@router.put("/services/{service_id}", response_model=ServiceOutput)
async def update_service(service_id: uuid.UUID, data: ServiceInput, user: CurrentUser, db: DatabaseSession) -> Service:
    service = await db.scalar(select(Service).where(Service.id == service_id, Service.shop_id == user.shop_id))
    if service is None:
        raise HTTPException(status_code=404, detail="Servico nao encontrado.")
    for field, value in data.model_dump().items():
        setattr(service, field, value)
    await db.commit()
    await db.refresh(service)
    return service


@router.delete("/services/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(service_id: uuid.UUID, user: CurrentUser, db: DatabaseSession) -> Response:
    service = await db.scalar(select(Service).where(Service.id == service_id, Service.shop_id == user.shop_id))
    if service is None:
        raise HTTPException(status_code=404, detail="Servico nao encontrado.")
    await db.delete(service)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/professionals", response_model=list[ProfessionalOutput])
async def list_professionals(user: CurrentUser, db: DatabaseSession) -> list[Professional]:
    return list((await db.scalars(select(Professional).where(Professional.shop_id == user.shop_id).order_by(Professional.name))).all())


@router.post("/professionals", response_model=ProfessionalOutput, status_code=status.HTTP_201_CREATED)
async def create_professional(data: ProfessionalInput, user: CurrentUser, db: DatabaseSession) -> Professional:
    professional = Professional(shop_id=user.shop_id, **data.model_dump())
    db.add(professional)
    await db.commit()
    await db.refresh(professional)
    return professional


@router.put("/professionals/{professional_id}", response_model=ProfessionalOutput)
async def update_professional(professional_id: uuid.UUID, data: ProfessionalInput, user: CurrentUser, db: DatabaseSession) -> Professional:
    professional = await get_owned_professional(db, user, professional_id)
    for field, value in data.model_dump().items():
        setattr(professional, field, value)
    await db.commit()
    await db.refresh(professional)
    return professional


@router.delete("/professionals/{professional_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_professional(professional_id: uuid.UUID, user: CurrentUser, db: DatabaseSession) -> Response:
    professional = await get_owned_professional(db, user, professional_id)
    await db.delete(professional)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/professionals/{professional_id}/availability", response_model=list[AvailabilityOutput])
async def list_availability(professional_id: uuid.UUID, user: CurrentUser, db: DatabaseSession) -> list[Availability]:
    professional = await get_owned_professional(db, user, professional_id)
    return list((await db.scalars(select(Availability).where(Availability.professional_id == professional.id))).all())


@router.post("/professionals/{professional_id}/availability", response_model=AvailabilityOutput, status_code=status.HTTP_201_CREATED)
async def create_availability(professional_id: uuid.UUID, data: AvailabilityInput, user: CurrentUser, db: DatabaseSession) -> Availability:
    professional = await get_owned_professional(db, user, professional_id)
    if data.start_time >= data.end_time:
        raise HTTPException(status_code=422, detail="O inicio deve ser anterior ao fim.")
    availability = Availability(professional_id=professional.id, **data.model_dump())
    db.add(availability)
    await db.commit()
    await db.refresh(availability)
    return availability


@router.delete("/availability/{availability_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_availability(availability_id: uuid.UUID, user: CurrentUser, db: DatabaseSession) -> Response:
    availability = await db.scalar(
        select(Availability).join(Professional).where(Availability.id == availability_id, Professional.shop_id == user.shop_id)
    )
    if availability is None:
        raise HTTPException(status_code=404, detail="Horario nao encontrado.")
    await db.delete(availability)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/appointments", response_model=list[AppointmentOutput])
async def list_appointments(user: CurrentUser, db: DatabaseSession, day: date | None = None) -> list[Appointment]:
    query = select(Appointment).where(Appointment.shop_id == user.shop_id).order_by(Appointment.starts_at)
    if day:
        local_start = datetime.combine(day, datetime.min.time(), tzinfo=SAO_PAULO)
        start = local_start.astimezone(UTC)
        query = query.where(Appointment.starts_at >= start, Appointment.starts_at < (local_start + timedelta(days=1)).astimezone(UTC))
    return list((await db.scalars(query)).all())


@router.patch("/appointments/{appointment_id}", response_model=AppointmentOutput)
async def set_appointment_status(appointment_id: uuid.UUID, data: AppointmentStatusInput, user: CurrentUser, db: DatabaseSession) -> Appointment:
    appointment = await db.scalar(select(Appointment).where(Appointment.id == appointment_id, Appointment.shop_id == user.shop_id))
    if appointment is None:
        raise HTTPException(status_code=404, detail="Agendamento nao encontrado.")
    appointment.status = data.status
    await db.commit()
    await db.refresh(appointment)
    return appointment