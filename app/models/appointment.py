"""Модель записи на приём."""
from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.service import Service
    from app.models.specialist import Specialist
    from app.models.user import User


class AppointmentStatus(str, enum.Enum):
    """Статусы записи."""

    PENDING = "pending"        # ожидает подтверждения
    CONFIRMED = "confirmed"    # подтверждена
    CANCELLED = "cancelled"    # отменена
    COMPLETED = "completed"    # выполнена


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"))
    specialist_id: Mapped[int] = mapped_column(ForeignKey("specialists.id"))

    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    status: Mapped[AppointmentStatus] = mapped_column(
        Enum(AppointmentStatus, name="appointment_status"),
        default=AppointmentStatus.PENDING,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="appointments")
    service: Mapped["Service"] = relationship(back_populates="appointments")
    specialist: Mapped["Specialist"] = relationship(back_populates="appointments")

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<Appointment id={self.id} start_at={self.start_at} "
            f"status={self.status.value}>"
        )
