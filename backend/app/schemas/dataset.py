import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.dataset import DatasetStatus
from app.models.upload_log import UploadLogStatus


class DatasetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    qari_id: uuid.UUID
    name: str
    status: DatasetStatus
    segment_count: int
    uploaded_at: datetime
    processed_at: datetime | None
    failure_reason: str | None


class DatasetList(BaseModel):
    items: list[DatasetRead]


class DatasetCreated(BaseModel):
    """Response 202 untuk upload — proses lanjut async (api.md §3)."""

    id: uuid.UUID
    status: DatasetStatus


class UploadLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    step: str
    status: UploadLogStatus
    message: str | None
    logged_at: datetime


class UploadLogList(BaseModel):
    items: list[UploadLogRead]
