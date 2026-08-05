"""Endpoint dataset & upload — api.md §3. Upload diproses async via background job."""
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.errors import ApiError, ErrorCode
from app.core.database import get_db
from app.models.dataset import Dataset, DatasetStatus
from app.models.qari import Qari
from app.models.upload_log import UploadLog
from app.schemas.dataset import (
    DatasetCreated,
    DatasetList,
    DatasetRead,
    UploadLogList,
    UploadLogRead,
)
from app.services.audio import AUDIO_EXTENSIONS
from app.workers.upload import process_dataset, upload_dir

router = APIRouter(tags=["dataset"])


async def _get_dataset_or_404(session: AsyncSession, dataset_id: uuid.UUID) -> Dataset:
    dataset = await session.get(Dataset, dataset_id)
    if dataset is None:
        raise ApiError(ErrorCode.DATASET_NOT_FOUND, "Dataset tidak ditemukan.", http_status=404)
    return dataset


@router.get("/qari/{qari_id}/datasets", response_model=DatasetList)
async def list_datasets(
    qari_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> DatasetList:
    qari = await session.get(Qari, qari_id)
    if qari is None:
        raise ApiError(ErrorCode.QARI_NOT_FOUND, "Qari tidak ditemukan.", http_status=404)
    rows = await session.scalars(
        select(Dataset).where(Dataset.qari_id == qari_id).order_by(Dataset.uploaded_at.desc())
    )
    return DatasetList(items=[DatasetRead.model_validate(d) for d in rows])


@router.post("/qari/{qari_id}/datasets", response_model=DatasetCreated, status_code=202)
async def upload_dataset(
    qari_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    name: str = Form(...),
    session: AsyncSession = Depends(get_db),
) -> DatasetCreated:
    qari = await session.get(Qari, qari_id)
    if qari is None:
        raise ApiError(ErrorCode.QARI_NOT_FOUND, "Qari tidak ditemukan.", http_status=404)

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in AUDIO_EXTENSIONS:
        raise ApiError(
            ErrorCode.UNSUPPORTED_AUDIO_FORMAT,
            f"Format '{suffix or 'tanpa ekstensi'} tidak didukung. "
            f"Format yang didukung: {', '.join(sorted(AUDIO_EXTENSIONS))}.",
        )

    dataset = Dataset(qari_id=qari_id, name=name, status=DatasetStatus.PENDING)
    session.add(dataset)
    await session.commit()
    await session.refresh(dataset)

    # Simpan file mentah sementara sebagai {dataset_id}{ext}; dihapus worker setelah selesai.
    destination = upload_dir() / f"{dataset.id}{suffix}"
    content = await file.read()
    destination.write_bytes(content)

    background_tasks.add_task(process_dataset, dataset.id)
    return DatasetCreated(id=dataset.id, status=dataset.status)


@router.get("/datasets/{dataset_id}", response_model=DatasetRead)
async def get_dataset(
    dataset_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> DatasetRead:
    dataset = await _get_dataset_or_404(session, dataset_id)
    return DatasetRead.model_validate(dataset)


@router.delete("/datasets/{dataset_id}", status_code=204)
async def delete_dataset(dataset_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> None:
    """Hapus dataset + metadata terkait.

    Fase 1: cukup hapus baris DB (cascade) + file sementara.
    Fase 2 menambah soft-delete embedding + FAISS remove_ids() (agent.md §5.3).
    """
    dataset = await _get_dataset_or_404(session, dataset_id)
    await session.delete(dataset)
    await session.commit()


@router.get("/datasets/{dataset_id}/logs", response_model=UploadLogList)
async def get_dataset_logs(
    dataset_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> UploadLogList:
    await _get_dataset_or_404(session, dataset_id)
    rows = await session.scalars(
        select(UploadLog).where(UploadLog.dataset_id == dataset_id).order_by(UploadLog.logged_at)
    )
    return UploadLogList(items=[UploadLogRead.model_validate(log) for log in rows])
