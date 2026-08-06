"""Kategori qari jadi ENUM + kolom audio_hash untuk deteksi duplikat (PRD §3.2 & §3.3).

Revision ID: 0002_qari_category
Revises: 0001_initial
Create Date: 2026-08-05

"""
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002_qari_category"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    qari_category = sa.Enum("rawafed", "injaz", "hub_media", "fit", name="qari_category")
    qari_category.create(op.get_bind(), checkfirst=True)
    # Referensi kolom pakai create_type=False — tipe sudah dibuat di atas.
    qari_category_col = postgresql.ENUM(
        "rawafed", "injaz", "hub_media", "fit", name="qari_category", create_type=False
    )

    # Kolom sebelumnya VARCHAR nullable dan DB masih kosong (pre-Fase 1),
    # jadi konversi langsung + NOT NULL aman.
    op.alter_column(
        "qari",
        "category",
        type_=qari_category_col,
        postgresql_using="category::text::qari_category",
        nullable=False,
    )

    op.add_column("dataset", sa.Column("audio_hash", sa.String(64), nullable=True))
    op.create_index("ix_dataset_audio_hash", "dataset", ["audio_hash"])


def downgrade() -> None:
    op.drop_index("ix_dataset_audio_hash", table_name="dataset")
    op.drop_column("dataset", "audio_hash")
    op.alter_column(
        "qari",
        "category",
        type_=sa.String(50),
        postgresql_using="category::text",
        nullable=True,
    )
    sa.Enum(name="qari_category").drop(op.get_bind(), checkfirst=True)
