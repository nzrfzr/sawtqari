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


settings = Settings()
