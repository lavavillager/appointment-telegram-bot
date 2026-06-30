"""Регистрация роутеров бота."""
from aiogram import Router

from app.bot.handlers import admin, booking, my_appointments, start


def get_main_router() -> Router:
    router = Router(name="main")
    router.include_router(start.router)
    router.include_router(booking.router)
    router.include_router(my_appointments.router)
    router.include_router(admin.router)
    return router
