"""Schema recognition — bentuk response mengikuti api.md §4 & §5."""
import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.qari import QariCategory
from app.models.recognition import RecognitionMode


class RecognitionMainResult(BaseModel):
    """Hasil utama; qari_id/name/category null jika confidence < threshold medium."""

    qari_id: uuid.UUID | None
    name: str | None
    category: QariCategory | None
    confidence: float
    confidence_label: str


class RecognitionCandidate(BaseModel):
    """Satu baris Top-5 — format PRD §7."""

    rank: int
    qari_id: uuid.UUID
    name: str
    category: QariCategory
    score: float
    matched_segments: str  # misal "8/10"


class RecognitionResponse(BaseModel):
    result: RecognitionMainResult
    top5: list[RecognitionCandidate]
    model_version: str
    history_id: uuid.UUID


class YouTubeRequest(BaseModel):
    url: str


class YouTubeJobCreated(BaseModel):
    """Response 202 POST /recognition/youtube — proses async (api.md §4)."""

    job_id: uuid.UUID
    status: str


class YouTubeJobStatus(BaseModel):
    """Status polling; saat status='done' field result terisi (api.md §4)."""

    job_id: uuid.UUID
    status: str
    progress_stage: str | None
    error: str | None = None
    result: RecognitionResponse | None = None


class HistoryItem(BaseModel):
    id: uuid.UUID
    mode: RecognitionMode
    result_name: str | None
    confidence: float
    # Label dihitung backend dari threshold app_config agar FE tidak hardcode
    # (agent.md §5.4); dipakai untuk badge confidence berwarna (design.md §5).
    confidence_label: str
    created_at: datetime


class HistoryList(BaseModel):
    items: list[HistoryItem]
    total: int
    page: int
    page_size: int
