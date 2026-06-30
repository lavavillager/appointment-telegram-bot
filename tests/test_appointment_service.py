"""Тесты бизнес-логики записей."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from app.models import AppointmentStatus
from app.services.appointment_service import AppointmentError, AppointmentService
from tests.factories import make_service, make_specialist, make_user

START = datetime(2026, 7, 1, 12, 0)


async def _prepare(session):
    user = await make_user(session)
    service = await make_service(session)
    specialist = await make_specialist(session)
    return user, service, specialist


async def test_create_appointment(session):
    user, service, specialist = await _prepare(session)
    svc = AppointmentService(session)

    appointment = await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )

    assert appointment.id is not None
    assert appointment.status == AppointmentStatus.PENDING
    assert appointment.service.name == service.name
    assert appointment.specialist.name == specialist.name


async def test_double_booking_is_rejected(session):
    user, service, specialist = await _prepare(session)
    svc = AppointmentService(session)

    await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )

    with pytest.raises(AppointmentError):
        await svc.create(
            user_id=user.id,
            service_id=service.id,
            specialist_id=specialist.id,
            start_at=START,
        )


async def test_cancel_frees_the_slot(session):
    user, service, specialist = await _prepare(session)
    svc = AppointmentService(session)

    first = await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )
    await svc.cancel(first.id, user_id=user.id)

    # после отмены слот снова свободен
    assert await svc.is_slot_taken(specialist.id, START) is False
    second = await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )
    assert second.id != first.id


async def test_cancel_foreign_appointment_rejected(session):
    user, service, specialist = await _prepare(session)
    svc = AppointmentService(session)
    appointment = await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )

    with pytest.raises(AppointmentError):
        await svc.cancel(appointment.id, user_id=user.id + 999)


async def test_set_status(session):
    user, service, specialist = await _prepare(session)
    svc = AppointmentService(session)
    appointment = await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )

    updated = await svc.set_status(appointment.id, AppointmentStatus.CONFIRMED)
    assert updated.status == AppointmentStatus.CONFIRMED


async def test_list_for_user(session):
    user, service, specialist = await _prepare(session)
    svc = AppointmentService(session)
    await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START,
    )
    await svc.create(
        user_id=user.id,
        service_id=service.id,
        specialist_id=specialist.id,
        start_at=START + timedelta(hours=1),
    )

    items = await svc.list_for_user(user.id)
    assert len(items) == 2
