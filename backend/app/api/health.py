from fastapi import APIRouter
from sqlalchemy import text

from app.core.database import engine

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness probe + cek koneksi database (planning.md Fase 0)."""
    db_status = "ok"
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001 — probe harus selalu balas, jangan bocorkan stack trace
        db_status = "error"
    return {"status": "ok", "database": db_status}
