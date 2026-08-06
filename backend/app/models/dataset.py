import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.qari import Qari
    from app.models.upload_log import UploadLog


class DatasetStatus(enum.StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class Dataset(Base):
    __tablename__ = "dataset"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    qari_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("qari.id", ondelete="CASCADE")
    )
    name: Mapped[str] = mapped_column(String(255))
    status: Mapped[DatasetStatus] = mapped_column(
        # values_callable: asyncpg harus kirim .value lowercase, bukan .name.
        Enum(
            DatasetStatus, name="dataset_status", values_callable=lambda cls: [e.value for e in cls]
        ),
        default=DatasetStatus.PENDING,
    )
    segment_count: Mapped[int] = mapped_column(Integer, default=0)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    failure_reason: Mapped[str | None] = mapped_column(Text)
    # Hash kasar envelope audio untuk deteksi duplikat saat upload (PRD §3.3).
    audio_hash: Mapped[str | None] = mapped_column(String(64))

    qari: Mapped["Qari"] = relationship(back_populates="datasets")
    segments: Mapped[list["DatasetSegment"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan", passive_deletes=True
    )
    logs: Mapped[list["UploadLog"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan", passive_deletes=True
    )


class DatasetSegment(Base):
    __tablename__ = "dataset_segment"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("dataset.id", ondelete="CASCADE")
    )
    duration_seconds: Mapped[float] = mapped_column(Float)
    order_index: Mapped[int] = mapped_column(Integer)

    dataset: Mapped["Dataset"] = relationship(back_populates="segments")
