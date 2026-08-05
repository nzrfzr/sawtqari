import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.qari import QariCategory


class QariCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    name_arabic: str | None = Field(default=None, max_length=255)
    country: str | None = Field(default=None, max_length=100)
    category: QariCategory
    photo_url: str | None = Field(default=None, max_length=1024)


class QariUpdate(BaseModel):
    """Partial update — semua field opsional (api.md §2)."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    name_arabic: str | None = Field(default=None, max_length=255)
    country: str | None = Field(default=None, max_length=100)
    category: QariCategory | None = None
    photo_url: str | None = Field(default=None, max_length=1024)


class QariRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    name_arabic: str | None
    country: str | None
    category: QariCategory
    photo_url: str | None


class QariDetail(QariRead):
    created_at: datetime
    updated_at: datetime
    dataset_count: int
    embedding_count: int


class QariList(BaseModel):
    items: list[QariRead]
    total: int
    page: int
    page_size: int
