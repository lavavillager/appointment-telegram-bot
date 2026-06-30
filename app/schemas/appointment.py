from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.appointment import AppointmentStatus
from app.schemas.service import ServiceRead
from app.schemas.specialist import SpecialistRead
from app.schemas.user import UserRead


class AppointmentCreate(BaseModel):
    user_id: int
    service_id: int
    specialist_id: int
    start_at: datetime


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    start_at: datetime
    status: AppointmentStatus
    created_at: datetime
    user: UserRead
    service: ServiceRead
    specialist: SpecialistRead
