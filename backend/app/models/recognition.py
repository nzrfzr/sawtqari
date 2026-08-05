import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RecognitionMode(str, enum.Enum):
    MICROPHONE = "microphone"
    YOUTUBE = "youtube"


class RecognitionHistory(Base):
    __tablename__ = "recognition_history"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    mode: Mapped[RecognitionMode] = mapped_column(Enum(RecognitionMode, name="recognition_mode"))
    input_reference: Mapped[str | None] = mapped_column(Text)
    result_qari_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("qari.id", ondelete="SET NULL")
    )
    confidence: Mapped[float] = mapped_column(Float)
    # Snapshot Top-5 kandidat saat recognition (format PRD §7).
    top5_json: Mapped[dict | list] = mapped_column(JSONB, default=list)
    model_version: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
