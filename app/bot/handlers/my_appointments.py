"""Просмотр и отмена собственных записей."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards import cancel_appointment_kb
from app.bot.utils import format_appointment
from app.database import async_session_factory
from app.models import AppointmentStatus
from app.services import UserService
from app.services.appointment_service import AppointmentError, AppointmentService
from app.services.notification_service import NotificationService

router = Router(name="my_appointments")


@router.message(F.text == "📋 Мои записи")
async def my_appointments(message: Message) -> None:
    async with async_session_factory() as session:
        user = await UserService(session).get_by_telegram_id(message.from_user.id)
        if user is None:
            await message.answer("У вас пока нет записей.")
            return
        appointments = await AppointmentService(session).list_for_user(user.id)

    if not appointments:
        await message.answer("У вас пока нет записей. Нажмите «📝 Записаться».")
        return

    await message.answer("Ваши записи:")
    for appointment in appointments:
        kb = (
            cancel_appointment_kb(appointment.id)
            if appointment.status
            in (AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED)
            else None
        )
        await message.answer(format_appointment(appointment), reply_markup=kb)


@router.callback_query(F.data.startswith("cancel:"))
async def cancel_appointment(call: CallbackQuery) -> None:
    appointment_id = int(call.data.split(":")[1])
    async with async_session_factory() as session:
        user = await UserService(session).get_by_telegram_id(call.from_user.id)
        if user is None:
            await call.answer("Пользователь не найден", show_alert=True)
            return
        try:
            appointment = await AppointmentService(session).cancel(
                appointment_id, user_id=user.id
            )
        except AppointmentError as exc:
            await call.answer(str(exc), show_alert=True)
            return

        await NotificationService(session, bot=call.bot).send(
            telegram_id=call.from_user.id,
            message=f"Ваша запись №{appointment.id} отменена.",
            appointment_id=appointment.id,
        )

    await call.message.edit_text(format_appointment(appointment))
    await call.answer("Запись отменена")
