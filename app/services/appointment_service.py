"""Бизнес-логика по записям на приём."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Appointment, AppointmentStatus


class AppointmentError(Exception):
    """Ошибка бизнес-логики записей (например, занятый слот)."""


# Статусы, при которых слот считается занятым.
ACTIVE_STATUSES = (AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED)

# Загрузка связанных сущностей для удобного отображения.
_WITH_RELATIONS = (
    selectinload(Appointment.user),
    selectinload(Appointment.service),
    selectinload(Appointment.specialist),
)


class AppointmentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def is_slot_taken(
        self, specialist_id: int, start_at: datetime
    ) -> bool:
        """Проверяет, занят ли слот у специалиста (активные записи)."""
        result = await self.session.execute(
            select(Appointment.id).where(
                Appointment.specialist_id == specialist_id,
                Appointment.start_at == start_at,
                Appointment.status.in_(ACTIVE_STATUSES),
            )
        )
        return result.first() is not None

    async def create(
        self,
        user_id: int,
        service_id: int,
        specialist_id: int,
        start_at: datetime,
    ) -> Appointment:
        """Создаёт запись, проверяя занятость слота."""
        if await self.is_slot_taken(specialist_id, start_at):
            raise AppointmentError("Выбранное время уже занято. Выберите другое.")

        appointment = Appointment(
            user_id=user_id,
            service_id=service_id,
            specialist_id=specialist_id,
            start_at=start_at,
            status=AppointmentStatus.PENDING,
        )
        self.session.add(appointment)
        await self.session.commit()
        return await self.get(appointment.id)  # type: ignore[return-value]

    async def get(self, appointment_id: int) -> Appointment | None:
        result = await self.session.execute(
            select(Appointment)
            .where(Appointment.id == appointment_id)
            .options(*_WITH_RELATIONS)
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, user_id: int) -> list[Appointment]:
        result = await self.session.execute(
            select(Appointment)
            .where(Appointment.user_id == user_id)
            .options(*_WITH_RELATIONS)
            .order_by(Appointment.start_at.desc())
        )
        return list(result.scalars().all())

    async def list_all(
        self, status: AppointmentStatus | None = None
    ) -> list[Appointment]:
        query = select(Appointment).options(*_WITH_RELATIONS)
        if status is not None:
            query = query.where(Appointment.status == status)
        query = query.order_by(Appointment.start_at.desc())
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def set_status(
        self, appointment_id: int, status: AppointmentStatus
    ) -> Appointment:
        appointment = await self.get(appointment_id)
        if appointment is None:
            raise AppointmentError("Запись не найдена.")
        appointment.status = status
        await self.session.commit()
        return await self.get(appointment_id)  # type: ignore[return-value]

    async def cancel(self, appointment_id: int, user_id: int | None = None) -> Appointment:
        """Отмена записи. Если передан user_id — проверяет владельца."""
        appointment = await self.get(appointment_id)
        if appointment is None:
            raise AppointmentError("Запись не найдена.")
        if user_id is not None and appointment.user_id != user_id:
            raise AppointmentError("Нельзя отменить чужую запись.")
        if appointment.status == AppointmentStatus.CANCELLED:
            raise AppointmentError("Запись уже отменена.")
        appointment.status = AppointmentStatus.CANCELLED
        await self.session.commit()
        return await self.get(appointment_id)  # type: ignore[return-value]
