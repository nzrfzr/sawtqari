---
kind: dependency_management
name: Dual-Stack Dependency Management (Python + Node.js)
category: dependency_management
scope:
    - '**'
source_files:
    - backend/pyproject.toml
    - backend/requirements.txt
    - backend/requirements-dev.txt
    - frontend/package.json
    - frontend/package-lock.json
    - docker-compose.yml
---

The SawtQari platform manages dependencies across two independent stacks with separate toolchains and lockfiles.

**Python backend (FastAPI)**
- Dependencies are declared in `backend/requirements.txt` using PEP 440 version ranges (e.g. `fastapi>=0.115,<1.0`, `sqlalchemy[asyncio]>=2.0,<3.0`). No `requirements.lock` or `poetry.lock` is committed; the project also includes a `pyproject.toml` that declares metadata, Python version (`requires-python = ">=3.11"`), and dev tool configuration for Ruff, Black, and pytest but does not list runtime dependencies there.
- Development-only packages live in `backend/requirements-dev.txt`, which reuses production deps via `-r requirements.txt` and adds `pytest`, `pytest-asyncio`, `httpx`, and `ruff`.
- A local virtual environment exists at `backend/.venv` but is gitignored; no vendored third-party code is present.
- Docker builds install from `requirements.txt` inside the `backend/Dockerfile`.

**Node.js frontend (Next.js)**
- Dependencies are declared in `frontend/package.json` under `dependencies` and `devDependencies`. The lockfile `frontend/package-lock.json` is committed, pinning exact transitive versions for reproducible installs.
- Scripts expose standard Next.js commands (`dev`, `build`, `start`, `lint`).
- A local `node_modules` directory exists but is gitignored; no `yarn.lock` or `pnpm-lock.yaml` is used — npm is the package manager.

**Container orchestration**
- `docker-compose.yml` defines three services (`postgres`, `backend`, `frontend`) with explicit image tags (`postgres:16-alpine`) and pinned dependency versions through the application manifests above. The backend service runs Alembic migrations before starting uvicorn.

**Conventions observed**
- Production vs. development dependencies are separated for Python (`requirements.txt` vs. `requirements-dev.txt`) but combined for Node.js via `dependencies` / `devDependencies` fields.
- Versioning style differs by stack: Python uses flexible upper-bound ranges to allow patch/minor updates while preventing breaking changes; Node.js pins exact versions in the manifest and relies on `package-lock.json` for full determinism.
- No private registries, vendoring, or monorepo dependency sharing are used — each subproject manages its own dependency graph independently.