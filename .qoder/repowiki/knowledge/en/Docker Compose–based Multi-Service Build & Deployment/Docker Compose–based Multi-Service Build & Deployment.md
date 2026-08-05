---
kind: build_system
name: Docker Compose–based Multi-Service Build & Deployment
category: build_system
scope:
    - '**'
source_files:
    - docker-compose.yml
    - backend/Dockerfile
    - frontend/Dockerfile
    - backend/pyproject.toml
    - backend/requirements.txt
    - frontend/package.json
    - backend/.dockerignore
    - frontend/.dockerignore
---

The SawtQari project uses a Docker Compose–centric build and deployment system that orchestrates three services — a FastAPI backend, a Next.js frontend, and a PostgreSQL database — on a single machine. There is no Makefile, CI pipeline, or dedicated build script; the entire lifecycle (build, run, migrate, expose) is declared in `docker-compose.yml` and per-service Dockerfiles.

**Build tools and packaging**
- Backend: Python 3.12 slim image with dependencies pinned via `backend/requirements.txt`. The `backend/Dockerfile` installs requirements, copies source, and runs `uvicorn app.main:app` on port 8000.
- Frontend: Node 20 Alpine multi-stage build (`frontend/Dockerfile`). A builder stage runs `npm install` and `next build`, then a minimal runtime stage serves the `.next/standalone` output on port 3000. Build-time env var `NEXT_PUBLIC_API_URL` is injected via a Docker `ARG`.
- Database: `postgres:16-alpine` image with persistent volume `postgres_data` and a healthcheck using `pg_isready`.

**Orchestration and runtime**
- `docker-compose.yml` defines service ordering: `backend` depends on `postgres` being healthy; `frontend` depends on `backend`. The backend command idempotently runs `alembic upgrade head` before starting uvicorn.
- Persistent volumes: `postgres_data` for DB state and `faiss_index:/app/data/faiss` for the FAISS vector index (reserved for Phase 2).
- Ports exposed: backend `8000`, frontend `3000`. Environment variables are supplied through `${VAR:-default}` substitution, with an example `.env.example` at the repo root.

**Language-level build configuration**
- Backend: `pyproject.toml` declares project metadata, Ruff linting rules, Black formatting (line-length 100, target py311), and pytest asyncio auto mode.
- Frontend: `package.json` scripts (`dev`, `build`, `start`, `lint`) drive Next.js tooling; ESLint + Prettier + Tailwind are configured via their respective config files.

**Containerization conventions**
- Each service has its own `Dockerfile` and `.dockerignore` to keep images small (excluding caches, venvs, node_modules, tests, and `.env`).
- No CI/CD files (`.github`, `.gitlab-ci`, etc.) were found; the system is intended for personal/single-machine use as noted in the compose header comment.

**Constraints and conventions observed**
- Services communicate over REST; the frontend's API URL is baked in at build time via `NEXT_PUBLIC_API_URL` and also available server-side through `INTERNAL_API_URL`.
- Database migrations are applied automatically on every backend start via `alembic upgrade head`, making them safe to repeat.
- All dependency versions are constrained with version ranges in `requirements.txt` and `package.json` rather than fully pinned lockfiles.