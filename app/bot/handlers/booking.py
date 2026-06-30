"""Процесс записи: услуга → специалист → дата → время → подтверждение."""
from __future__ import annotations

from datetime import date, datetime

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards import (
    confirm_kb,
    dates_kb,
    main_menu,
    services_kb,
    specialists_kb,
    times_kb,
)
from app.bot.states import BookingStates
from app.bot.utils import day_slots, format_appointment, upcoming_dates
from app.config import settings
from app.database import async_session_factory
from app.services import ServiceService, SpecialistService, UserService
from app.services.appointment_service import AppointmentError, AppointmentService
from app.services.notification_service import NotificationService

router = Router(name="booking")


@router.message(F.text == "📝 Записаться")
async def start_booking(message: Message, state: FSMContext) -> None:
    async with async_session_factory() as session:
        services = await ServiceService(session).list_active()
    if not services:
        await message.answer("Пока нет доступных услуг. Загляните позже 🙏")
        return
    await state.clear()
    await state.set_state(BookingStates.choosing_service)
    await message.answer("Выберите услугу:", reply_markup=services_kb(services))


@router.callback_query(BookingStates.choosing_service, F.data.startswith("service:"))
async def choose_service(call: CallbackQuery, state: FSMContext) -> None:
    service_id = int(call.data.split(":")[1])
    async with async_session_factory() as session:
        service = await ServiceService(session).get(service_id)
        specialists = await SpecialistService(session).list_active()
    if service is None:
        await call.answer("Услуга не найдена", show_alert=True)
        return
    if not specialists:
        await call.message.edit_text("Пока нет доступных специалистов 🙏")
        await state.clear()
        return
    await state.update_data(service_id=service_id, service_name=service.name)
    await state.set_state(BookingStates.choosing_specialist)
    await call.message.edit_text(
        f"Услуга: <b>{service.name}</b>\nВыберите специалиста:",
        reply_markup=specialists_kb(specialists),
    )
    await call.answer()


@router.callback_query(
    BookingStates.choosing_specialist, F.data.startswith("specialist:")
)
async def choose_specialist(call: CallbackQuery, state: FSMContext) -> None:
    specialist_id = int(call.data.split(":")[1])
    async with async_session_factory() as session:
        specialist = await SpecialistService(session).get(specialist_id)
    if specialist is None:
        await call.answer("Специалист не найден", show_alert=True)
        return
    await state.update_data(
        specialist_id=specialist_id, specialist_name=specialist.name
    )
    await state.set_state(BookingStates.choosing_date)
    await call.message.edit_text(
        f"Специалист: <b>{specialist.name}</b>\nВыберите дату:",
        reply_markup=dates_kb(upcoming_dates()),
    )
    await call.answer()


@router.callback_query(BookingStates.choosing_date, F.data.startswith("date:"))
async def choose_date(call: CallbackQuery, state: FSMContext) -> None:
    chosen = date.fromisoformat(call.data.split(":", 1)[1])
    data = await state.get_data()
    slots = day_slots(chosen)

    async with async_session_factory() as session:
        service = AppointmentService(session)
        taken = {
            slot for slot in slots
            if await service.is_slot_taken(data["specialist_id"], slot)
        }

    free = [s for s in slots if s not in taken]
    if not free:
        await call.answer("На эту дату нет свободных слотов", show_alert=True)
        return

    await state.update_data(date=chosen.isoformat())
    await state.set_state(BookingStates.choosing_time)
    await call.message.edit_text(
        f"Дата: <b>{chosen:%d.%m.%Y}</b>\nВыберите время:",
        reply_markup=times_kb(slots, taken),
    )
    await call.answer()


@router.callback_query(BookingStates.choosing_time, F.data.startswith("time:"))
async def choose_time(call: CallbackQuery, state: FSMContext) -> None:
    start_at = datetime.fromisoformat(call.data.split(":", 1)[1])
    data = await state.get_data()
    await state.update_data(start_at=start_at.isoformat())
    await state.set_state(BookingStates.confirming)
    await call.message.edit_text(
        "Проверьте данные записи:\n\n"
        f"Услуга: <b>{data['service_name']}</b>\n"
        f"Специалист: <b>{data['specialist_name']}</b>\n"
        f"Дата и время: <b>{start_at:%d.%m.%Y %H:%M}</b>\n\n"
        "Подтвердить запись?",
        reply_markup=confirm_kb(),
    )
    await call.answer()


@router.callback_query(BookingStates.confirming, F.data == "confirm:no")
async def confirm_no(call: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await call.message.edit_text("Запись отменена. Возвращаю в меню.")
    await call.message.answer(
        "Главное меню:",
        reply_markup=main_menu(is_admin=settings.is_admin(call.from_user.id)),
    )
    await call.answer()


@router.callback_query(BookingStates.confirming, F.data == "confirm:yes")
async def confirm_yes(call: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    start_at = datetime.fromisoformat(data["start_at"])

    async with async_session_factory() as session:
        user = await UserService(session).get_or_create(
            telegram_id=call.from_user.id,
            username=call.from_user.username,
            full_name=call.from_user.full_name,
        )
        try:
            appointment = await AppointmentService(session).create(
                user_id=user.id,
                service_id=data["service_id"],
                specialist_id=data["specialist_id"],
                start_at=start_at,
            )
        except AppointmentError as exc:
            await call.answer(str(exc), show_alert=True)
            await state.clear()
            return

        text = "✅ Запись создана!\n\n" + format_appointment(appointment)
        # уведомление + лог
        await NotificationService(session, bot=call.bot).send(
            telegram_id=call.from_user.id,
            message=f"Ваша запись №{appointment.id} принята и ожидает подтверждения.",
            appointment_id=appointment.id,
        )

    await state.clear()
    await call.message.edit_text(text)
    await call.answer("Готово!")
