from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Single source of truth for app settings.

    Configurable values (confidence thresholds, active model version, dsb.)
    live in the `app_config` table, not here — see agent.md §5.4.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "SawtQari API"
    database_url: str = (
        "postgresql+asyncpg://sawtqari:sawtqari_dev@localhost:5432/sawtqari"
    )
    cors_origins: list[str] = ["http://localhost:3000"]
    faiss_index_dir: str = "./data/faiss"
    # Direktori sementara file upload — dihapus setelah pipeline selesai (PRD §4).
    upload_dir: str = "./data/uploads"
    # Salinan audio terkompresi (Opus) untuk re-embedding saat model di-upgrade
    # (keputusan D20). Persisten — perlu volume sendiri di docker-compose.
    audio_store_dir: str = "./data/audio"

    # ML layer (Fase 2) — agent.md §5.2: nama model hanya boleh hidup di config,
    # jangan di-hardcode tersebar. Versi embedding (pemisah index FAISS) ada di
    # services/ml, bukan di sini, karena melekat pada implementasi model.
    embedding_model_source: str = "speechbrain/spkrec-ecapa-voxceleb"
    embedding_dim: int = 192
    embedding_device: str = "cpu"


settings = Settings()
