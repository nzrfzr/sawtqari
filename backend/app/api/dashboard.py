"""Endpoint dashboard — api.md §6. Agregasi statistik sederhana via COUNT."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import require_admin
from app.core.database import get_db
from app.models.admin_user import AdminUser
from app.models.dataset import Dataset, DatasetStatus
from app.models.embedding import Embedding
from app.models.qari import Qari
from app.models.recognition import RecognitionHistory
from app.schemas.dashboard import DashboardSummary

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/summary", response_model=DashboardSummary)
async def dashboard_summary(
    session: AsyncSession = Depends(get_db),
    _admin: AdminUser = Depends(require_admin),  # data manajemen butuh login (O2/D32)
) -> DashboardSummary:
    """Statistik sistem untuk halaman dashboard (planning.md Fase 4).

    total_embedding hanya menghitung baris aktif — sinkron dengan isi index FAISS
    setelah soft-delete (agent.md §5.3). datasets_processing mencakup status
    pending + processing (job upload antri maupun sedang jalan).
    """
    total_qari = await session.scalar(select(func.count(Qari.id))) or 0
    total_dataset = await session.scalar(select(func.count(Dataset.id))) or 0
    total_embedding = (
        await session.scalar(
            select(func.count(Embedding.id)).where(Embedding.is_active.is_(True))
        )
        or 0
    )
    total_recognition = await session.scalar(select(func.count(RecognitionHistory.id))) or 0
    datasets_processing = (
        await session.scalar(
            select(func.count(Dataset.id)).where(
                Dataset.status.in_([DatasetStatus.PENDING, DatasetStatus.PROCESSING])
            )
        )
        or 0
    )
    return DashboardSummary(
        total_qari=total_qari,
        total_dataset=total_dataset,
        total_embedding=total_embedding,
        total_recognition=total_recognition,
        datasets_processing=datasets_processing,
    )
