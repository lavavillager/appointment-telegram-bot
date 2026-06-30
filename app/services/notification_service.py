"""Отправка уведомлений пользователям и журналирование."""
from __future__ import annotations

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import NotificationLog, NotificationStatus

logger = logging.getLogger(__name__)


class NotificationService:
    """Отправляет сообщение через Telegram-бота и пишет лог.

    `bot` опционален: в тестах его можно не передавать — тогда фактическая
    отправка не выполняется, но запись в журнал создаётся.
    """

    def __init__(self, session: AsyncSession, bot: object | None = None) -> None:
        self.session = session
        self.bot = bot

    async def send(
        self,
        telegram_id: int,
        message: str,
        appointment_id: int | None = None,
    ) -> NotificationLog:
        status = NotificationStatus.SENT
        error: str | None = None

        if self.bot is not None:
            try:
                await self.bot.send_message(chat_id=telegram_id, text=message)  # type: ignore[attr-defined]
            except Exception as exc:  # pragma: no cover - сетевые ошибки
                status = NotificationStatus.FAILED
                error = str(exc)
                logger.warning("Не удалось отправить уведомление: %s", exc)

        log = NotificationLog(
            telegram_id=telegram_id,
            appointment_id=appointment_id,
            message=message,
            status=status,
            error=error,
        )
        self.session.add(log)
        await self.session.commit()
        await self.session.refresh(log)
        return log
