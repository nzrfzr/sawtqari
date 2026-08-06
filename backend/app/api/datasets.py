"""Endpoint dataset & upload — api.md §3. Upload diproses async via background job."""
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import require_admin
from app.api.errors import ApiError, ErrorCode
from app.core.database import get_db
from app.models.admin_user import AdminUser
from app.models.dataset import Dataset, DatasetStatus
from app.models.qari import Qari
from app.models.upload_log import UploadLog
from app.schemas.dataset import (
    DatasetCreated,
    DatasetList,
    DatasetRead,
    DatasetSummaryList,
    DatasetSummaryRead,
    UploadLogList,
    UploadLogRead,
)
from app.services.audio import AUDIO_EXTENSIONS, stored_audio_path
from app.services.embeddings import soft_delete_dataset_embeddings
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
    _admin: AdminUser = Depends(require_admin),  # operasi manajemen butuh login (O2/D32)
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

    # Simpan file mentah sementara sebagai {dataset_id}.raw{ext}; dihapus worker setelah
    # selesai. Penanda .raw penting: tanpa itu file .wav mentah tak bisa dibedakan
    # dari hasil konversi WAV ({dataset_id}.wav).
    destination = upload_dir() / f"{dataset.id}.raw{suffix}"
    content = await file.read()
    destination.write_bytes(content)

    background_tasks.add_task(process_dataset, dataset.id)
    return DatasetCreated(id=dataset.id, status=dataset.status)


@router.get("/datasets", response_model=DatasetSummaryList)
async def list_all_datasets(
    qari_id: uuid.UUID | None = None,
    status: DatasetStatus | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
) -> DatasetSummaryList:
    """Daftar dataset lintas qari (Fase 4) — data mentah halaman log preprocessing.

    qari_name ikut di-join agar FE tak perlu fetch qari satu-satu.
    """
    filters = []
    if qari_id is not None:
        filters.append(Dataset.qari_id == qari_id)
    if status is not None:
        filters.append(Dataset.status == status)

    total = await session.scalar(
        select(func.count()).select_from(Dataset).where(*filters)
    )
    rows = (
        await session.execute(
            select(Dataset, Qari.name)
            .join(Qari, Dataset.qari_id == Qari.id)
            .where(*filters)
            .order_by(Dataset.uploaded_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()
    items = [
        DatasetSummaryRead(
            id=dataset.id,
            qari_id=dataset.qari_id,
            qari_name=qari_name,
            name=dataset.name,
            status=dataset.status,
            segment_count=dataset.segment_count,
            uploaded_at=dataset.uploaded_at,
            processed_at=dataset.processed_at,
        )
        for dataset, qari_name in rows
    ]
    return DatasetSummaryList(items=items, total=int(total or 0), page=page, page_size=page_size)


@router.get("/datasets/{dataset_id}", response_model=DatasetRead)
async def get_dataset(
    dataset_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> DatasetRead:
    dataset = await _get_dataset_or_404(session, dataset_id)
    return DatasetRead.model_validate(dataset)


@router.delete("/datasets/{dataset_id}", status_code=204)
async def delete_dataset(
    dataset_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
    _admin: AdminUser = Depends(require_admin),  # operasi manajemen butuh login (O2/D32)
) -> None:
    """Hapus dataset + metadata terkait.

    Urutan wajib (agent.md §5.3): soft-delete embedding + remove_ids() FAISS
    DULU (butuh faiss_id yang masih ada), baru hapus baris dataset cascade.
    """
    dataset = await _get_dataset_or_404(session, dataset_id)
    await soft_delete_dataset_embeddings(session, dataset_id)
    await session.delete(dataset)
    await session.commit()
    # Salinan audio terkompresi juga dihapus (keputusan D20).
    stored_audio_path(dataset_id).unlink(missing_ok=True)


@router.get("/datasets/{dataset_id}/logs", response_model=UploadLogList)
async def get_dataset_logs(
    dataset_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> UploadLogList:
    await _get_dataset_or_404(session, dataset_id)
    rows = await session.scalars(
        select(UploadLog).where(UploadLog.dataset_id == dataset_id).order_by(UploadLog.logged_at)
    )
    return UploadLogList(items=[UploadLogRead.model_validate(log) for log in rows])
