"""Заполнение базы демонстрационными данными.

Запуск: ``python -m app.seed``
Скрипт идемпотентен — повторный запуск не создаёт дубликаты.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta

from sqlalchemy import select

from app.database import async_session_factory
from app.models import (
    Appointment,
    AppointmentStatus,
    Service,
    Specialist,
    User,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed")

SERVICES = [
    {"name": "Стрижка мужская", "description": "Классическая мужская стрижка", "duration_minutes": 45, "price": 1500},
    {"name": "Стрижка женская", "description": "Стрижка и укладка", "duration_minutes": 90, "price": 2500},
    {"name": "Маникюр", "description": "Гигиенический маникюр с покрытием", "duration_minutes": 60, "price": 2000},
    {"name": "Массаж спины", "description": "Расслабляющий массаж 30 минут", "duration_minutes": 30, "price": 1800},
]

SPECIALISTS = [
    {"name": "Иван Петров", "position": "Барбер", "description": "Стаж 7 лет"},
    {"name": "Мария Соколова", "position": "Стилист", "description": "Колорист, стаж 5 лет"},
    {"name": "Анна Иванова", "position": "Мастер маникюра", "description": "Nail-мастер"},
]


async def _get_or_create(session, model, defaults=None, **filters):  # noqa: ANN001
    result = await session.execute(select(model).filter_by(**filters))
    obj = result.scalar_one_or_none()
    if obj is not None:
        return obj
    obj = model(**filters, **(defaults or {}))
    session.add(obj)
    await session.flush()
    return obj


async def seed() -> None:
    async with async_session_factory() as session:
        services = [
            await _get_or_create(
                session, Service, defaults={k: v for k, v in s.items() if k != "name"},
                name=s["name"],
            )
            for s in SERVICES
        ]
        specialists = [
            await _get_or_create(
                session, Specialist,
                defaults={k: v for k, v in s.items() if k != "name"},
                name=s["name"],
            )
            for s in SPECIALISTS
        ]

        demo_user = await _get_or_create(
            session, User,
            defaults={"username": "demo_client", "full_name": "Демо Клиент"},
            telegram_id=1,
        )

        # одна демо-запись, если у пользователя ещё нет записей
        existing = await session.execute(
            select(Appointment).where(Appointment.user_id == demo_user.id)
        )
        if existing.scalar_one_or_none() is None:
            session.add(
                Appointment(
                    user_id=demo_user.id,
                    service_id=services[0].id,
                    specialist_id=specialists[0].id,
                    start_at=datetime.now().replace(
                        minute=0, second=0, microsecond=0
                    ) + timedelta(days=1, hours=2),
                    status=AppointmentStatus.CONFIRMED,
                )
            )

        await session.commit()
    logger.info("Seed-данные успешно загружены.")


if __name__ == "__main__":
    asyncio.run(seed())
