"""Общие фикстуры тестов.

Используется in-memory SQLite (aiosqlite), поэтому тесты не требуют
запущенного PostgreSQL и проходят в любой среде, включая CI.
"""
from __future__ import annotations

import os

# Перед импортом приложения подменяем БД на in-memory SQLite,
# чтобы тесты не требовали PostgreSQL/asyncpg-движка.
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.database import Base
from app import models  # noqa: F401 -- регистрирует таблицы в metadata


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as s:
        yield s

    await engine.dispose()
