"""Стартовое меню и базовые команды."""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.keyboards import main_menu
from app.config import settings
from app.database import async_session_factory
from app.services import UserService

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    is_admin = settings.is_admin(user.id)

    async with async_session_factory() as session:
        await UserService(session).get_or_create(
            telegram_id=user.id,
            username=user.username,
            full_name=user.full_name,
            is_admin=is_admin,
        )

    await message.answer(
        f"👋 Здравствуйте, <b>{user.full_name}</b>!\n\n"
        "Это бот онлайн-записи к специалистам.\n"
        "Выберите действие в меню ниже.",
        reply_markup=main_menu(is_admin=is_admin),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "ℹ️ <b>Возможности бота:</b>\n"
        "📝 Записаться — выбрать услугу, специалиста, дату и время.\n"
        "📋 Мои записи — посмотреть и отменить свои записи.\n"
        "/start — вернуться в главное меню."
    )
