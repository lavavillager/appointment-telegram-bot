"""Точка входа FastAPI-приложения (админский API)."""
from __future__ import annotations

from fastapi import FastAPI

from app import __version__
from app.api.routers import appointments, services, specialists

app = FastAPI(
    title="Appointment Bot — Admin API",
    description=(
        "Административный REST API для управления записями, услугами и "
        "специалистами Telegram-бота записи клиентов.\n\n"
        "Все эндпоинты требуют заголовок `X-Admin-Token`."
    ),
    version=__version__,
    contact={"name": "Appointment Bot"},
)


@app.get("/health", tags=["system"], summary="Проверка работоспособности")
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(services.router)
app.include_router(specialists.router)
app.include_router(appointments.router)
