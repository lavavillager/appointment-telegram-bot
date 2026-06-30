"""Эндпоинты управления специалистами."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import AdminDep, get_db
from app.schemas import SpecialistCreate, SpecialistRead
from app.services import SpecialistService

router = APIRouter(
    prefix="/api/specialists", tags=["specialists"], dependencies=[AdminDep]
)


@router.get("", response_model=list[SpecialistRead], summary="Список специалистов")
async def list_specialists(db: AsyncSession = Depends(get_db)) -> list[SpecialistRead]:
    specialists = await SpecialistService(db).list_all()
    return [SpecialistRead.model_validate(s) for s in specialists]


@router.post(
    "", response_model=SpecialistRead, status_code=201, summary="Добавить специалиста"
)
async def create_specialist(
    payload: SpecialistCreate, db: AsyncSession = Depends(get_db)
) -> SpecialistRead:
    specialist = await SpecialistService(db).create(
        name=payload.name,
        position=payload.position,
        description=payload.description,
    )
    return SpecialistRead.model_validate(specialist)
