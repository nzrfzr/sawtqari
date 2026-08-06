"""CRUD Qari — api.md §2. Route handler tipis, logic query langsung di sini sederhana."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import require_admin
from app.api.errors import ApiError, ErrorCode
from app.core.database import get_db
from app.models.admin_user import AdminUser
from app.models.dataset import Dataset
from app.models.embedding import Embedding
from app.models.qari import Qari, QariCategory
from app.schemas.qari import QariCreate, QariDetail, QariList, QariRead, QariUpdate

router = APIRouter(prefix="/qari", tags=["qari"])


async def _get_qari_or_404(session: AsyncSession, qari_id: uuid.UUID) -> Qari:
    qari = await session.get(Qari, qari_id)
    if qari is None:
        raise ApiError(ErrorCode.QARI_NOT_FOUND, "Qari tidak ditemukan.", http_status=404)
    return qari


@router.get("", response_model=QariList)
async def list_qari(
    search: str | None = None,
    category: QariCategory | None = None,
    country: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
) -> QariList:
    query = select(Qari)
    count_query = select(func.count(Qari.id))

    if search:
        pattern = f"%{search}%"
        filters = Qari.name.ilike(pattern) | Qari.name_arabic.ilike(pattern)
        query = query.where(filters)
        count_query = count_query.where(filters)
    if category is not None:
        query = query.where(Qari.category == category)
        count_query = count_query.where(Qari.category == category)
    if country:
        query = query.where(Qari.country.ilike(f"%{country}%"))
        count_query = count_query.where(Qari.country.ilike(f"%{country}%"))

    total = await session.scalar(count_query) or 0
    rows = await session.scalars(
        query.order_by(Qari.name).offset((page - 1) * page_size).limit(page_size)
    )
    return QariList(
        items=[QariRead.model_validate(q) for q in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=QariRead, status_code=201)
async def create_qari(
    payload: QariCreate,
    session: AsyncSession = Depends(get_db),
    _admin: AdminUser = Depends(require_admin),  # operasi manajemen butuh login (O2/D32)
) -> QariRead:
    qari = Qari(**payload.model_dump())
    session.add(qari)
    await session.commit()
    await session.refresh(qari)
    return QariRead.model_validate(qari)


@router.get("/{qari_id}", response_model=QariDetail)
async def get_qari(qari_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> QariDetail:
    qari = await _get_qari_or_404(session, qari_id)
    dataset_count = (
        await session.scalar(select(func.count(Dataset.id)).where(Dataset.qari_id == qari_id))
        or 0
    )
    embedding_count = (
        await session.scalar(
            select(func.count(Embedding.id)).where(Embedding.qari_id == qari_id)
        )
        or 0
    )
    return QariDetail(
        **QariRead.model_validate(qari).model_dump(),
        created_at=qari.created_at,
        updated_at=qari.updated_at,
        dataset_count=dataset_count,
        embedding_count=embedding_count,
    )


@router.put("/{qari_id}", response_model=QariRead)
async def update_qari(
    qari_id: uuid.UUID,
    payload: QariUpdate,
    session: AsyncSession = Depends(get_db),
    _admin: AdminUser = Depends(require_admin),  # operasi manajemen butuh login (O2/D32)
) -> QariRead:
    qari = await _get_qari_or_404(session, qari_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(qari, field, value)
    await session.commit()
    await session.refresh(qari)
    return QariRead.model_validate(qari)


@router.delete("/{qari_id}", status_code=204)
async def delete_qari(
    qari_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
    _admin: AdminUser = Depends(require_admin),  # operasi manajemen butuh login (O2/D32)
) -> None:
    """Cascade hapus semua dataset, segmen, embedding & log terkait (api.md §2)."""
    qari = await _get_qari_or_404(session, qari_id)
    await session.delete(qari)
    await session.commit()
