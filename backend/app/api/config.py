"""Endpoint config aplikasi — api.md §7 (GET/PUT /config).

GET terbuka untuk publik (FE butuh mode logo sebelum login); PUT khusus admin.
Nilai disimpan di tabel `app_config` (agent.md §5.4) — perubahan langsung
terbaca tanpa redeploy.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import require_admin
from app.api.errors import ApiError, ErrorCode
from app.core.database import get_db
from app.models.admin_user import AdminUser
from app.schemas.config import ConfigResponse, ConfigUpdateRequest
from app.services.app_config import (
    ACTIVE_MODEL_VERSION,
    CONFIDENCE_THRESHOLD_HIGH,
    CONFIDENCE_THRESHOLD_MEDIUM,
    LOGO_DISPLAY_MODE,
    LOGO_DISPLAY_MODES,
    YOUTUBE_SAMPLING_DURATION_SECONDS,
    get_float,
    get_str,
    set_value,
)

router = APIRouter(prefix="/config", tags=["config"])


async def _build_response(session: AsyncSession) -> ConfigResponse:
    return ConfigResponse(
        confidence_threshold_high=await get_float(session, CONFIDENCE_THRESHOLD_HIGH),
        confidence_threshold_medium=await get_float(session, CONFIDENCE_THRESHOLD_MEDIUM),
        active_model_version=await get_str(session, ACTIVE_MODEL_VERSION),
        youtube_sampling_duration_seconds=await get_float(
            session, YOUTUBE_SAMPLING_DURATION_SECONDS
        ),
        logo_display_mode=await get_str(session, LOGO_DISPLAY_MODE),
    )


@router.get("", response_model=ConfigResponse)
async def get_config(session: AsyncSession = Depends(get_db)) -> ConfigResponse:
    """Seluruh config yang relevan untuk FE — publik (tanpa sesi admin)."""
    return await _build_response(session)


@router.put("", response_model=ConfigResponse)
async def update_config(
    payload: ConfigUpdateRequest,
    _user: AdminUser = Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> ConfigResponse:
    """Update key config yang diizinkan (saat ini hanya mode logo, D37)."""
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise ApiError(ErrorCode.INVALID_INPUT, "Tidak ada key config yang dikirim.")
    mode = updates.get(LOGO_DISPLAY_MODE)
    if mode is not None and mode not in LOGO_DISPLAY_MODES:
        raise ApiError(
            ErrorCode.INVALID_INPUT,
            f"Mode logo tidak dikenal: {mode!r} — pilih salah satu dari "
            f"{', '.join(sorted(LOGO_DISPLAY_MODES))}.",
        )
    for key, value in updates.items():
        await set_value(session, key, str(value))
    return await _build_response(session)
