---
kind: logging_system
name: No Centralized Logging System
category: logging_system
scope:
    - '**'
source_files:
    - backend/alembic/env.py
---

This repository does not implement a centralized logging system. The backend (FastAPI/Uvicorn) and frontend (Next.js) contain no structured logging framework, logger initialization, or log-level configuration. The only logging-related code is in `backend/alembic/env.py`, which imports Python's standard `logging.config.fileConfig` to configure Alembic's own logging via an external config file — this is Alembic's default behavior and not application-wide logging.

There are no references to popular Python logging libraries such as `loguru`, `structlog`, `logzero`, or custom logger wrappers. No `LOG_LEVEL`, `LOG_FORMAT`, or similar environment variables are defined in the Pydantic settings (`app/core/config.py`). Application code uses bare exception handling without emitting logs (see `app/api/health.py`, where database errors are caught but only return a status string).

The project relies on Uvicorn's default console logging for request/response output during development, with no customization or structured formatting. There is no log rotation, file sinks, JSON/log-structured output, or centralized log aggregation configured anywhere in the Docker Compose setup.