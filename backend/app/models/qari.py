import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.dataset import Dataset


class QariCategory(enum.StrEnum):
    """4 kategori qari — diputuskan 2026-08-05 (PRD §3.2, planning.md Keputusan #3)."""

    RAWAFED = "rawafed"
    INJAZ = "injaz"
    HUB_MEDIA = "hub_media"
    FIT = "fit"


class Qari(Base):
    __tablename__ = "qari"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    name_arabic: Mapped[str | None] = mapped_column(String(255))
    country: Mapped[str | None] = mapped_column(String(100))
    # values_callable wajib: asyncpg mengirim enum .name (RAWAFED) tanpa ini,
    # padahal nilai di PostgreSQL lowercase (rawafed).
    category: Mapped[QariCategory] = mapped_column(
        Enum(QariCategory, name="qari_category", values_callable=lambda cls: [e.value for e in cls])
    )
    photo_url: Mapped[str | None] = mapped_column(String(1024))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    datasets: Mapped[list["Dataset"]] = relationship(
        back_populates="qari", cascade="all, delete-orphan", passive_deletes=True
    )
