import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.dataset import Dataset


class UploadLogStatus(enum.StrEnum):
    SUCCESS = "success"
    FAILED = "failed"


class UploadLog(Base):
    """Audit trail per tahap pipeline upload dataset (architecture.md §5)."""

    __tablename__ = "upload_log"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("dataset.id", ondelete="CASCADE")
    )
    # misal: convert, normalize, validate, vad, embedding, save_faiss
    step: Mapped[str] = mapped_column(String(50))
    status: Mapped[UploadLogStatus] = mapped_column(
        # values_callable: asyncpg harus kirim .value lowercase, bukan .name.
        Enum(
            UploadLogStatus,
            name="upload_log_status",
            values_callable=lambda cls: [e.value for e in cls],
        )
    )
    message: Mapped[str | None] = mapped_column(Text)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    dataset: Mapped["Dataset"] = relationship(back_populates="logs")
