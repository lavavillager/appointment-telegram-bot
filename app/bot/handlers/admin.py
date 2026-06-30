"""Админ-режим: записи, статусы, добавление услуг и специалистов."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards import admin_menu_kb, admin_status_kb
from app.bot.states import AdminStates
from app.bot.utils import format_appointment
from app.config import settings
from app.database import async_session_factory
from app.models import AppointmentStatus
from app.services import ServiceService, SpecialistService
from app.services.appointment_service import AppointmentService
from app.services.notification_service import NotificationService

router = Router(name="admin")


def _is_admin(telegram_id: int) -> bool:
    return settings.is_admin(telegram_id)


@router.message(F.text == "🛠 Админ-панель")
async def admin_panel(message: Message) -> None:
    if not _is_admin(message.from_user.id):
        await message.answer("⛔ Доступ только для администраторов.")
        return
    await message.answer("Админ-панель:", reply_markup=admin_menu_kb())


@router.callback_query(F.data == "admin:list")
async def admin_list(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        await call.answer("⛔ Нет доступа", show_alert=True)
        return
    async with async_session_factory() as session:
        appointments = await AppointmentService(session).list_all()
    if not appointments:
        await call.message.answer("Записей пока нет.")
        await call.answer()
        return
    await call.message.answer("Все записи:")
    for appointment in appointments:
        await call.message.answer(
            format_appointment(appointment),
            reply_markup=admin_status_kb(appointment.id),
        )
    await call.answer()


@router.callback_query(F.data.startswith("status:"))
async def admin_set_status(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        await call.answer("⛔ Нет доступа", show_alert=True)
        return
    _, appointment_id_raw, status_raw = call.data.split(":")
    status = AppointmentStatus(status_raw)

    async with async_session_factory() as session:
        appointment = await AppointmentService(session).set_status(
            int(appointment_id_raw), status
        )
        await NotificationService(session, bot=call.bot).send(
            telegram_id=appointment.user.telegram_id,
            message=(
                f"Статус вашей записи №{appointment.id} изменён: "
                f"{status.value}."
            ),
            appointment_id=appointment.id,
        )

    await call.message.edit_text(
        format_appointment(appointment), reply_markup=admin_status_kb(appointment.id)
    )
    await call.answer("Статус обновлён")


# ----- Добавление услуги -----


@router.callback_query(F.data == "admin:add_service")
async def admin_add_service(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        await call.answer("⛔ Нет доступа", show_alert=True)
        return
    await state.set_state(AdminStates.adding_service)
    await call.message.answer(
        "Введите услугу в формате:\n"
        "<code>Название | Описание | Длительность(мин) | Цена</code>\n\n"
        "Пример: <code>Стрижка | Мужская стрижка | 45 | 1500</code>"
    )
    await call.answer()


@router.message(AdminStates.adding_service)
async def admin_save_service(message: Message, state: FSMContext) -> None:
    parts = [p.strip() for p in message.text.split("|")]
    if len(parts) < 4:
        await message.answer("Неверный формат. Нужно 4 поля через «|».")
        return
    name, description, duration_raw, price_raw = parts[:4]
    try:
        duration = int(duration_raw)
        price = float(price_raw.replace(",", "."))
    except ValueError:
        await message.answer("Длительность и цена должны быть числами.")
        return

    async with async_session_factory() as session:
        service = await ServiceService(session).create(
            name=name, description=description, duration_minutes=duration, price=price
        )
    await state.clear()
    await message.answer(f"✅ Услуга «{service.name}» добавлена.")


# ----- Добавление специалиста -----


@router.callback_query(F.data == "admin:add_specialist")
async def admin_add_specialist(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        await call.answer("⛔ Нет доступа", show_alert=True)
        return
    await state.set_state(AdminStates.adding_specialist)
    await call.message.answer(
        "Введите специалиста в формате:\n"
        "<code>Имя | Должность | Описание</code>\n\n"
        "Пример: <code>Иван Петров | Барбер | Стаж 5 лет</code>"
    )
    await call.answer()


@router.message(AdminStates.adding_specialist)
async def admin_save_specialist(message: Message, state: FSMContext) -> None:
    parts = [p.strip() for p in message.text.split("|")]
    if not parts or not parts[0]:
        await message.answer("Нужно указать хотя бы имя.")
        return
    name = parts[0]
    position = parts[1] if len(parts) > 1 else None
    description = parts[2] if len(parts) > 2 else None

    async with async_session_factory() as session:
        specialist = await SpecialistService(session).create(
            name=name, position=position, description=description
        )
    await state.clear()
    await message.answer(f"✅ Специалист «{specialist.name}» добавлен.")
