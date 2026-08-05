import uuid
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Embedding(Base):
    """Metadata baris embedding; vector-nya sendiri hidup di FAISS (index per model_version)."""

    __tablename__ = "embedding"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    segment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("dataset_segment.id", ondelete="CASCADE")
    )
    # Denormalisasi sengaja: query cepat saat voting tanpa join ke segment/dataset.
    qari_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("qari.id", ondelete="CASCADE")
    )
    # Wajib: dasar pemisahan file index FAISS (database.md §3).
    model_version: Mapped[str] = mapped_column(String(100))
    # FAISS IndexIDMap memakai integer 64-bit; UUID dipetakan ke kolom ini.
    faiss_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
