"""Клавиатуры Telegram-бота."""
from __future__ import annotations

from datetime import date, datetime

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

from app.models import Service, Specialist

# Названия дней недели на русском.
WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


def main_menu(is_admin: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text="📝 Записаться")],
        [KeyboardButton(text="📋 Мои записи")],
    ]
    if is_admin:
        rows.append([KeyboardButton(text="🛠 Админ-панель")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def services_kb(services: list[Service]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=s.name, callback_data=f"service:{s.id}")]
        for s in services
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def specialists_kb(specialists: list[Specialist]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=s.name, callback_data=f"specialist:{s.id}")]
        for s in specialists
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def dates_kb(dates: list[date]) -> InlineKeyboardMarkup:
    rows = []
    for d in dates:
        label = f"{WEEKDAYS[d.weekday()]} {d:%d.%m}"
        rows.append(
            [InlineKeyboardButton(text=label, callback_data=f"date:{d.isoformat()}")]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def times_kb(slots: list[datetime], taken: set[datetime]) -> InlineKeyboardMarkup:
    rows = []
    row: list[InlineKeyboardButton] = []
    for slot in slots:
        if slot in taken:
            continue
        row.append(
            InlineKeyboardButton(
                text=f"{slot:%H:%M}", callback_data=f"time:{slot.isoformat()}"
            )
        )
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm:yes"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="confirm:no"),
            ]
        ]
    )


def cancel_appointment_kb(appointment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ Отменить запись",
                    callback_data=f"cancel:{appointment_id}",
                )
            ]
        ]
    )


def admin_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 Все записи", callback_data="admin:list")],
            [InlineKeyboardButton(text="➕ Добавить услугу", callback_data="admin:add_service")],
            [
                InlineKeyboardButton(
                    text="➕ Добавить специалиста", callback_data="admin:add_specialist"
                )
            ],
        ]
    )


def admin_status_kb(appointment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Подтвердить",
                    callback_data=f"status:{appointment_id}:confirmed",
                ),
                InlineKeyboardButton(
                    text="🏁 Выполнена",
                    callback_data=f"status:{appointment_id}:completed",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="❌ Отменить",
                    callback_data=f"status:{appointment_id}:cancelled",
                )
            ],
        ]
    )
