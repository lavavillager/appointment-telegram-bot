"""Вспомогательные функции бота."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta

# Рабочие часы для генерации слотов.
WORK_START_HOUR = 10
WORK_END_HOUR = 19
SLOT_STEP_MINUTES = 60


def upcoming_dates(days: int = 7) -> list[date]:
    """Возвращает список дат начиная с завтрашнего дня."""
    today = date.today()
    return [today + timedelta(days=offset) for offset in range(1, days + 1)]


def day_slots(day: date) -> list[datetime]:
    """Возвращает слоты времени на выбранную дату."""
    slots: list[datetime] = []
    current = datetime.combine(day, time(hour=WORK_START_HOUR))
    end = datetime.combine(day, time(hour=WORK_END_HOUR))
    while current < end:
        slots.append(current)
        current += timedelta(minutes=SLOT_STEP_MINUTES)
    return slots


def format_appointment(appointment) -> str:  # noqa: ANN001
    """Человекочитаемое описание записи."""
    from app.models import AppointmentStatus

    status_labels = {
        AppointmentStatus.PENDING: "⏳ Ожидает подтверждения",
        AppointmentStatus.CONFIRMED: "✅ Подтверждена",
        AppointmentStatus.CANCELLED: "❌ Отменена",
        AppointmentStatus.COMPLETED: "🏁 Выполнена",
    }
    return (
        f"<b>Запись №{appointment.id}</b>\n"
        f"Услуга: {appointment.service.name}\n"
        f"Специалист: {appointment.specialist.name}\n"
        f"Дата и время: {appointment.start_at:%d.%m.%Y %H:%M}\n"
        f"Статус: {status_labels.get(appointment.status, appointment.status.value)}"
    )
