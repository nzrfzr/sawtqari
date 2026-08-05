---
kind: configuration_system
name: Pydantic Settings + Docker Environment Configuration
category: configuration_system
scope:
    - '**'
source_files:
    - backend/app/core/config.py
    - .env.example
    - docker-compose.yml
    - backend/alembic/env.py
    - backend/app/main.py
---

The SawtQari platform uses a layered configuration system built around Pydantic v2 `BaseSettings` for the backend, environment variables injected by Docker Compose, and build-time arguments for the frontend.

**Backend configuration (FastAPI)**
- Single source of truth: `backend/app/core/config.py` defines a `Settings` class inheriting from `pydantic_settings.BaseSettings`. It loads values from `.env` via `SettingsConfigDict(env_file=".env", extra="ignore")`, with sensible defaults for `app_name`, `database_url`, `cors_origins`, and `faiss_index_dir`.
- The `settings` singleton is consumed at application startup in `backend/app/main.py` to initialize the FastAPI app title and CORS middleware.
- Runtime-tunable application behavior (confidence thresholds, active model version, etc.) is intentionally stored in the `app_config` database table rather than in code or env vars — the config module's docstring explicitly delegates those values to the database layer.

**Environment variable management**
- `.env.example` documents all required variables (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DATABASE_URL`, `NEXT_PUBLIC_API_URL`, `INTERNAL_API_URL`) and includes Indonesian comments instructing users to copy it to `.env`.
- Docker Compose (`docker-compose.yml`) injects these variables into each service using `${VAR:-default}` syntax, providing container-aware defaults (e.g., `postgres` hostname for DB, `backend:8000` for internal API).
- Alembic reads `DATABASE_URL` directly from `os.environ` in `alembic/env.py` and overrides `sqlalchemy.url` in `alembic.ini`, keeping migration configuration decoupled from the app settings.

**Frontend configuration (Next.js)**
- Public-facing API URL is baked into the image at build time via `NEXT_PUBLIC_API_URL` passed as a Docker build argument in `docker-compose.yml`, then consumed by the Next.js client.
- Server-side fetches use `INTERNAL_API_URL` set as an environment variable at runtime, allowing different URLs inside the container network vs. the browser.
- `next.config.mjs` is minimal (standalone output only); no additional config files are used.

**Architecture conventions**
- Configuration is split by scope: immutable defaults live in Python code (`config.py`), per-environment overrides come from `.env`/Docker env vars, and mutable runtime flags are persisted in the `app_config` database table.
- Secrets (DB credentials) are never hardcoded; they flow exclusively through environment variables, with `.env.example` serving as the single reference for required keys.