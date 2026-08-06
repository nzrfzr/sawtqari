"""Tabel `admin_user` — login admin (keputusan O2/D32).

Hanya halaman manajemen (qari, dataset, log) yang butuh login; tools pengenalan
tetap terbuka. Saat ini cukup satu akun admin (seed "admin" di migration 0003).
"""
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AdminUser(Base):
    __tablename__ = "admin_user"

    id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    # Username unik, lowercase; password_hash = PBKDF2-SHA256 (lihat services/auth.py).
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
