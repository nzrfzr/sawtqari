"""Seed app_config logo_display_mode (keputusan D37 — mode tampilan brand).

Revision ID: 0004_app_settings
Revises: 0003_admin_auth
Create Date: 2026-08-06

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004_app_settings"
down_revision: str | None = "0003_admin_auth"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Default "text" = tampilan brand saat ini (teks SawtQari + nama Arab).
    # ON CONFLICT: aman dijalankan ulang / DB yang sudah dimanipulasi manual.
    op.execute(
        "INSERT INTO app_config (key, value) VALUES ('logo_display_mode', 'text') "
        "ON CONFLICT (key) DO NOTHING"
    )


def downgrade() -> None:
    op.execute("DELETE FROM app_config WHERE key = 'logo_display_mode'")
