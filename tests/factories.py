"""Хелперы для создания тестовых данных."""
from __future__ import annotations

from app.services import ServiceService, SpecialistService, UserService


async def make_user(session, telegram_id: int = 100):
    return await UserService(session).get_or_create(
        telegram_id=telegram_id, username="tester", full_name="Тест Тестов"
    )


async def make_service(session, name: str = "Стрижка"):
    return await ServiceService(session).create(
        name=name, description="desc", duration_minutes=60, price=1000
    )


async def make_specialist(session, name: str = "Иван"):
    return await SpecialistService(session).create(name=name, position="Мастер")
