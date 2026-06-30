"""Бизнес-логика по пользователям."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        result = await self.session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def get_or_create(
        self,
        telegram_id: int,
        username: str | None = None,
        full_name: str | None = None,
        is_admin: bool = False,
    ) -> User:
        user = await self.get_by_telegram_id(telegram_id)
        if user is not None:
            # обновляем профиль, если изменился
            changed = False
            if username and user.username != username:
                user.username, changed = username, True
            if full_name and user.full_name != full_name:
                user.full_name, changed = full_name, True
            if is_admin and not user.is_admin:
                user.is_admin, changed = True, True
            if changed:
                await self.session.commit()
                await self.session.refresh(user)
            return user

        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            is_admin=is_admin,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
