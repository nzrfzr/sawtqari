"""Schema endpoint config (api.md §7) — nilai app_config yang aman dipublikasikan."""
from pydantic import BaseModel


class ConfigResponse(BaseModel):
    """GET /config — seluruh setting yang relevan untuk FE.

    Threshold & durasi dikembalikan numerik; mode logo string enum
    (text | text_logo | logo, keputusan D37).
    """

    confidence_threshold_high: float
    confidence_threshold_medium: float
    active_model_version: str
    youtube_sampling_duration_seconds: float
    logo_display_mode: str


class ConfigUpdateRequest(BaseModel):
    """PUT /config — hanya key yang boleh diubah admin dari UI (D37)."""

    logo_display_mode: str | None = None
