"""Бизнес-логика по специалистам."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Specialist


class SpecialistService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_active(self) -> list[Specialist]:
        result = await self.session.execute(
            select(Specialist)
            .where(Specialist.is_active.is_(True))
            .order_by(Specialist.name)
        )
        return list(result.scalars().all())

    async def list_all(self) -> list[Specialist]:
        result = await self.session.execute(
            select(Specialist).order_by(Specialist.name)
        )
        return list(result.scalars().all())

    async def get(self, specialist_id: int) -> Specialist | None:
        return await self.session.get(Specialist, specialist_id)

    async def create(
        self,
        name: str,
        position: str | None = None,
        description: str | None = None,
    ) -> Specialist:
        specialist = Specialist(name=name, position=position, description=description)
        self.session.add(specialist)
        await self.session.commit()
        await self.session.refresh(specialist)
        return specialist
