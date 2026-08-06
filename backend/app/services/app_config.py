"""Akses tabel `app_config` — setting configurable tanpa redeploy (agent.md §5.4).

Threshold confidence TIDAK BOLEH di-hardcode di tempat lain; selalu dibaca dari
sini (keputusan D8, PRD §12). Nilai diseed migration 0001 dan bisa dikalibrasi
ulang (decision D19) tanpa menyentuh kode.
"""
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.app_config import AppConfig

logger = logging.getLogger(__name__)

CONFIDENCE_THRESHOLD_HIGH = "confidence_threshold_high"
CONFIDENCE_THRESHOLD_MEDIUM = "confidence_threshold_medium"
ACTIVE_MODEL_VERSION = "active_model_version"
YOUTUBE_SAMPLING_DURATION_SECONDS = "youtube_sampling_duration_seconds"
# Mode tampilan brand di header FE (keputusan D37): text | text_logo | logo.
LOGO_DISPLAY_MODE = "logo_display_mode"
LOGO_MODE_TEXT = "text"
LOGO_MODE_TEXT_LOGO = "text_logo"
LOGO_MODE_LOGO = "logo"
LOGO_DISPLAY_MODES = {LOGO_MODE_TEXT, LOGO_MODE_TEXT_LOGO, LOGO_MODE_LOGO}

# Fallback hanya jika baris seed hilang (misal DB dimanipulasi manual) — angka
# default PRD §12, bukan sumber kebenaran utama.
_DEFAULTS: dict[str, str] = {
    CONFIDENCE_THRESHOLD_HIGH: "95",
    CONFIDENCE_THRESHOLD_MEDIUM: "85",
    ACTIVE_MODEL_VERSION: "ecapa-tdnn-v1",
    YOUTUBE_SAMPLING_DURATION_SECONDS: "120",
    LOGO_DISPLAY_MODE: LOGO_MODE_TEXT,
}


async def get_config_map(session: AsyncSession) -> dict[str, str]:
    """Seluruh isi app_config sebagai dict key -> value."""
    rows = await session.scalars(select(AppConfig))
    return {row.key: row.value for row in rows}


async def get_float(session: AsyncSession, key: str) -> float:
    """Baca nilai numerik; jatuh ke default PRD jika baris hilang/rusak."""
    value = (await get_config_map(session)).get(key, _DEFAULTS[key])
    try:
        return float(value)
    except ValueError:
        logger.warning(
            "app_config '%s' bukan angka: %r — pakai default %s", key, value, _DEFAULTS[key]
        )
        return float(_DEFAULTS[key])


async def get_str(session: AsyncSession, key: str) -> str:
    """Baca nilai string; jatuh ke default jika baris hilang."""
    return (await get_config_map(session)).get(key, _DEFAULTS[key])


async def set_value(session: AsyncSession, key: str, value: str) -> None:
    """Upsert satu key app_config (insert kalau belum ada, update kalau ada)."""
    await session.merge(AppConfig(key=key, value=value))
    await session.commit()


async def get_confidence_thresholds(session: AsyncSession) -> tuple[float, float]:
    """(threshold_high, threshold_medium) dalam persen — PRD §12."""
    high = await get_float(session, CONFIDENCE_THRESHOLD_HIGH)
    medium = await get_float(session, CONFIDENCE_THRESHOLD_MEDIUM)
    return high, medium
