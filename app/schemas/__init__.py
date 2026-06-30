"""Pydantic-схемы для API."""
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentStatusUpdate,
)
from app.schemas.service import ServiceCreate, ServiceRead
from app.schemas.specialist import SpecialistCreate, SpecialistRead
from app.schemas.user import UserRead

__all__ = [
    "AppointmentCreate",
    "AppointmentRead",
    "AppointmentStatusUpdate",
    "ServiceCreate",
    "ServiceRead",
    "SpecialistCreate",
    "SpecialistRead",
    "UserRead",
]
