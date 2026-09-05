import uuid
from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import AppointmentStatus


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class RegisterInput(BaseModel):
    shop_name: str = Field(min_length=2, max_length=120)
    shop_slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=3, max_length=80)
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenOutput(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ShopOutput(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    timezone: str
    whatsapp_number: str | None


class ShopUpdateInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    whatsapp_number: str | None = Field(default=None, max_length=30)


class ServiceInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    duration_minutes: int = Field(gt=0, le=480)
    price_cents: int = Field(ge=0)
    active: bool = True


class ServiceOutput(ServiceInput, ORMModel):
    id: uuid.UUID


class ProfessionalInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    active: bool = True


class ProfessionalOutput(ProfessionalInput, ORMModel):
    id: uuid.UUID


class AvailabilityInput(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start_time: time
    end_time: time


class AvailabilityOutput(AvailabilityInput, ORMModel):
    id: uuid.UUID
    professional_id: uuid.UUID


class PublicShopOutput(BaseModel):
    name: str
    slug: str
    timezone: str
    services: list[ServiceOutput]
    professionals: list[ProfessionalOutput]


class SlotOutput(BaseModel):
    starts_at: datetime
    ends_at: datetime


class PublicAppointmentInput(BaseModel):
    professional_id: uuid.UUID
    service_id: uuid.UUID
    starts_at: datetime
    customer_name: str = Field(min_length=2, max_length=120)
    customer_phone: str = Field(min_length=8, max_length=30)
    customer_email: EmailStr | None = None


class AppointmentOutput(ORMModel):
    id: uuid.UUID
    professional_id: uuid.UUID
    service_id: uuid.UUID
    customer_name: str
    customer_phone: str
    customer_email: EmailStr | None
    starts_at: datetime
    ends_at: datetime
    status: AppointmentStatus


class AppointmentStatusInput(BaseModel):
    status: AppointmentStatus


class AppointmentQuery(BaseModel):
    date: date | None = None