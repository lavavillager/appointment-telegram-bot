"""Эндпоинты управления записями."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import AdminDep, get_db
from app.models import AppointmentStatus
from app.schemas import AppointmentRead, AppointmentStatusUpdate
from app.services.appointment_service import AppointmentError, AppointmentService

router = APIRouter(
    prefix="/api/appointments", tags=["appointments"], dependencies=[AdminDep]
)


@router.get("", response_model=list[AppointmentRead], summary="Список записей")
async def list_appointments(
    status: AppointmentStatus | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> list[AppointmentRead]:
    appointments = await AppointmentService(db).list_all(status=status)
    return [AppointmentRead.model_validate(a) for a in appointments]


@router.get("/{appointment_id}", response_model=AppointmentRead, summary="Запись по id")
async def get_appointment(
    appointment_id: int, db: AsyncSession = Depends(get_db)
) -> AppointmentRead:
    appointment = await AppointmentService(db).get(appointment_id)
    if appointment is None:
        raise HTTPException(status_code=404, detail="Запись не найдена.")
    return AppointmentRead.model_validate(appointment)


@router.patch(
    "/{appointment_id}/status",
    response_model=AppointmentRead,
    summary="Изменить статус записи",
)
async def update_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    db: AsyncSession = Depends(get_db),
) -> AppointmentRead:
    try:
        appointment = await AppointmentService(db).set_status(
            appointment_id, payload.status
        )
    except AppointmentError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return AppointmentRead.model_validate(appointment)
