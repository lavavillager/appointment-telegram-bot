"""Тесты услуг, специалистов, пользователей и уведомлений."""
from __future__ import annotations

from app.models import NotificationStatus
from app.services import ServiceService, SpecialistService, UserService
from app.services.notification_service import NotificationService


async def test_create_and_list_service(session):
    svc = ServiceService(session)
    await svc.create(name="Маникюр", duration_minutes=60, price=2000)
    await svc.create(name="Педикюр", duration_minutes=90, price=2500)

    active = await svc.list_active()
    assert {s.name for s in active} == {"Маникюр", "Педикюр"}


async def test_create_specialist(session):
    svc = SpecialistService(session)
    specialist = await svc.create(name="Иван Петров", position="Барбер")
    assert specialist.id is not None
    assert (await svc.get(specialist.id)).name == "Иван Петров"


async def test_user_get_or_create_is_idempotent(session):
    svc = UserService(session)
    first = await svc.get_or_create(telegram_id=555, full_name="Имя")
    second = await svc.get_or_create(telegram_id=555, full_name="Имя")
    assert first.id == second.id


async def test_user_profile_updates(session):
    svc = UserService(session)
    await svc.get_or_create(telegram_id=777, username="old")
    updated = await svc.get_or_create(telegram_id=777, username="new")
    assert updated.username == "new"


async def test_notification_log_written(session):
    user = await UserService(session).get_or_create(telegram_id=999)
    log = await NotificationService(session, bot=None).send(
        telegram_id=user.telegram_id, message="Привет"
    )
    assert log.id is not None
    assert log.status == NotificationStatus.SENT
    assert log.message == "Привет"
