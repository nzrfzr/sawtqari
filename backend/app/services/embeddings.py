"""Operasi metadata embedding yang melibatkan DB + FAISS sekaligus.

Aturan hapus (agent.md §5.3, database.md §3): soft-delete baris `embedding`
(is_active=false) + `remove_ids()` di FAISS SEBELUM baris dataset dihapus
cascade — supaya faiss_id masih bisa dibaca dan recognition tidak pernah
melihat vektor yang sudah tidak aktif.
"""
import logging
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.dataset import DatasetSegment
from app.models.embedding import Embedding
from app.services.faiss_store import get_faiss_store

logger = logging.getLogger(__name__)


async def soft_delete_dataset_embeddings(session: AsyncSession, dataset_id: uuid.UUID) -> int:
    """Nonaktifkan semua embedding milik dataset dan hapus vektornya dari FAISS."""
    rows = (
        await session.scalars(
            select(Embedding)
            .join(DatasetSegment, Embedding.segment_id == DatasetSegment.id)
            .where(DatasetSegment.dataset_id == dataset_id, Embedding.is_active.is_(True))
        )
    ).all()
    if not rows:
        return 0

    store = get_faiss_store()
    by_version: dict[str, list[int]] = {}
    for row in rows:
        by_version.setdefault(row.model_version, []).append(row.faiss_id)
    for model_version, faiss_ids in by_version.items():
        removed = store.remove(model_version, faiss_ids)
        logger.info(
            "Dataset %s: %s vektor dihapus dari FAISS index %s.", dataset_id, removed, model_version
        )

    for row in rows:
        row.is_active = False
    await session.commit()
    return len(rows)
