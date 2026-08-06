"""Skema awal SawtQari (database.md): 7 tabel + seed app_config.

Revision ID: 0001_initial
Revises:
Create Date: 2026-08-05

"""
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Enum dibuat eksplisit dulu; referensi kolom wajib create_type=False agar
    # DDL create_table tidak mencoba membuat tipe yang sama untuk kedua kalinya.
    dataset_status = sa.Enum("pending", "processing", "done", "failed", name="dataset_status")
    recognition_mode = sa.Enum("microphone", "youtube", name="recognition_mode")
    upload_log_status = sa.Enum("success", "failed", name="upload_log_status")
    dataset_status.create(op.get_bind(), checkfirst=True)
    recognition_mode.create(op.get_bind(), checkfirst=True)
    upload_log_status.create(op.get_bind(), checkfirst=True)
    dataset_status_col = postgresql.ENUM(
        "pending", "processing", "done", "failed", name="dataset_status", create_type=False
    )
    recognition_mode_col = postgresql.ENUM(
        "microphone", "youtube", name="recognition_mode", create_type=False
    )
    upload_log_status_col = postgresql.ENUM(
        "success", "failed", name="upload_log_status", create_type=False
    )

    op.create_table(
        "qari",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("name_arabic", sa.String(255), nullable=True),
        sa.Column("country", sa.String(100), nullable=True),
        sa.Column("category", sa.String(50), nullable=True),
        sa.Column("photo_url", sa.String(1024), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "dataset",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "qari_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("qari.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("status", dataset_status_col, nullable=False, server_default="pending"),
        sa.Column("segment_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "uploaded_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failure_reason", sa.Text, nullable=True),
    )
    op.create_index("ix_dataset_qari_id", "dataset", ["qari_id"])
    op.create_index("ix_dataset_status", "dataset", ["status"])

    op.create_table(
        "dataset_segment",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "dataset_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dataset.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("duration_seconds", sa.Float, nullable=False),
        sa.Column("order_index", sa.Integer, nullable=False),
    )
    op.create_index("ix_dataset_segment_dataset_id", "dataset_segment", ["dataset_id"])

    op.create_table(
        "embedding",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "segment_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dataset_segment.id", ondelete="CASCADE"),
            nullable=False,
        ),
        # Denormalisasi sengaja untuk query voting cepat (database.md).
        sa.Column(
            "qari_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("qari.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("model_version", sa.String(100), nullable=False),
        # ID integer 64-bit untuk FAISS IndexIDMap.
        sa.Column("faiss_id", sa.BigInteger, nullable=False, unique=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_embedding_qari_id", "embedding", ["qari_id"])
    op.create_index("ix_embedding_model_version", "embedding", ["model_version"])

    op.create_table(
        "recognition_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("mode", recognition_mode_col, nullable=False),
        sa.Column("input_reference", sa.Text, nullable=True),
        sa.Column(
            "result_qari_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("qari.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("confidence", sa.Float, nullable=False),
        sa.Column("top5_json", postgresql.JSONB, nullable=False, server_default="[]"),
        sa.Column("model_version", sa.String(100), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_recognition_history_created_at", "recognition_history", ["created_at"])

    op.create_table(
        "upload_log",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "dataset_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dataset.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("step", sa.String(50), nullable=False),
        sa.Column("status", upload_log_status_col, nullable=False),
        sa.Column("message", sa.Text, nullable=True),
        sa.Column(
            "logged_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_upload_log_dataset_id", "upload_log", ["dataset_id"])

    op.create_table(
        "app_config",
        sa.Column("key", sa.String(100), primary_key=True),
        sa.Column("value", sa.Text, nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    # Seed default config (api.md §7, PRD §12) — angka awal, dikalibrasi di Fase 2.
    op.bulk_insert(
        sa.table(
            "app_config",
            sa.column("key", sa.String),
            sa.column("value", sa.Text),
        ),
        [
            {"key": "confidence_threshold_high", "value": "95"},
            {"key": "confidence_threshold_medium", "value": "85"},
            {"key": "active_model_version", "value": "ecapa-tdnn-v1"},
            {"key": "youtube_sampling_duration_seconds", "value": "120"},
        ],
    )


def downgrade() -> None:
    op.drop_table("app_config")
    op.drop_table("upload_log")
    op.drop_table("recognition_history")
    op.drop_table("embedding")
    op.drop_table("dataset_segment")
    op.drop_table("dataset")
    op.drop_table("qari")
    sa.Enum(name="upload_log_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="recognition_mode").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="dataset_status").drop(op.get_bind(), checkfirst=True)
