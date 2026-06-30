"""Бизнес-логика по услугам."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Service


class ServiceService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_active(self) -> list[Service]:
        result = await self.session.execute(
            select(Service).where(Service.is_active.is_(True)).order_by(Service.name)
        )
        return list(result.scalars().all())

    async def list_all(self) -> list[Service]:
        result = await self.session.execute(select(Service).order_by(Service.name))
        return list(result.scalars().all())

    async def get(self, service_id: int) -> Service | None:
        return await self.session.get(Service, service_id)

    async def create(
        self,
        name: str,
        description: str | None = None,
        duration_minutes: int = 60,
        price: float = 0,
    ) -> Service:
        service = Service(
            name=name,
            description=description,
            duration_minutes=duration_minutes,
            price=price,
        )
        self.session.add(service)
        await self.session.commit()
        await self.session.refresh(service)
        return service
