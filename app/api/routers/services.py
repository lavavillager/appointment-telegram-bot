"""Эндпоинты управления услугами."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import AdminDep, get_db
from app.schemas import ServiceCreate, ServiceRead
from app.services import ServiceService

router = APIRouter(prefix="/api/services", tags=["services"], dependencies=[AdminDep])


@router.get("", response_model=list[ServiceRead], summary="Список всех услуг")
async def list_services(db: AsyncSession = Depends(get_db)) -> list[ServiceRead]:
    services = await ServiceService(db).list_all()
    return [ServiceRead.model_validate(s) for s in services]


@router.post("", response_model=ServiceRead, status_code=201, summary="Добавить услугу")
async def create_service(
    payload: ServiceCreate, db: AsyncSession = Depends(get_db)
) -> ServiceRead:
    service = await ServiceService(db).create(
        name=payload.name,
        description=payload.description,
        duration_minutes=payload.duration_minutes,
        price=payload.price,
    )
    return ServiceRead.model_validate(service)
