"""Tabel admin_user + seed akun admin (keputusan O2/D32 — login hanya untuk manajemen).

Revision ID: 0003_admin_auth
Revises: 0002_qari_category
Create Date: 2026-08-06

"""
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003_admin_auth"
down_revision: str | None = "0002_qari_category"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Seed awal: username "admin", password "sawtqari123" — WAJIB diganti setelah
# login pertama. Hash = PBKDF2-SHA256 (format layanan app/services/auth.py).
_SEED_USERNAME = "admin"
_SEED_PASSWORD_HASH = (
    "pbkdf2_sha256$390000$"
    "eec7a843fb7a645b72eee3c15d96ab6a$"
    "e02aea4dd33006736b9acc29823a7c736d08581719ad863acbb95280fce6ac5e"
)


def upgrade() -> None:
    op.create_table(
        "admin_user",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(50), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("username", name="uq_admin_user_username"),
    )
    op.execute(
        sa.text(
            "INSERT INTO admin_user (id, username, password_hash) "
            "VALUES (gen_random_uuid(), :username, :hash)"
        ).bindparams(username=_SEED_USERNAME, hash=_SEED_PASSWORD_HASH)
    )


def downgrade() -> None:
    op.drop_table("admin_user")
