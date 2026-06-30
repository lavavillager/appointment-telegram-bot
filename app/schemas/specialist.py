from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class SpecialistCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    position: str | None = None
    description: str | None = None


class SpecialistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    position: str | None = None
    description: str | None = None
    is_active: bool
