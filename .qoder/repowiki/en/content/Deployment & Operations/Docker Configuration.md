# Docker Configuration

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/.dockerignore](file://backend/.dockerignore)
- [frontend/.dockerignore](file://frontend/.dockerignore)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/package.json](file://frontend/package.json)
- [architecture.md](file://architecture.md)
- [database.md](file://database.md)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)

## Introduction
This document provides comprehensive Docker configuration documentation for SawtQari, covering multi-container orchestration with docker-compose.yml and container build processes for the backend (FastAPI) and frontend (Next.js). It explains environment variable management, volume persistence for PostgreSQL and FAISS indices, health checks, service dependencies, networking, port mappings, and container communication patterns. It also includes troubleshooting guidance and performance tuning recommendations.

## Project Structure
SawtQari deploys three primary services:
- PostgreSQL database service
- FastAPI backend service
- Next.js frontend service

The project uses a single docker-compose.yml to define services, volumes, ports, environment variables, and dependencies. Each service has its own Dockerfile for building optimized images.

```mermaid
graph TB
subgraph "Docker Compose Services"
FE["Frontend (Next.js)<br/>Port 3000"]
BE["Backend (FastAPI)<br/>Port 8000"]
DB["PostgreSQL<br/>Port 5432"]
end
subgraph "Volumes"
VDB["postgres_data"]
VFAISS["faiss_index"]
end
FE --> |"HTTP /api"| BE
BE --> |"asyncpg"| DB
BE --> |"persist index"| VFAISS
DB --> |"persist data"| VDB
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [architecture.md:122-134](file://architecture.md#L122-L134)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [architecture.md:122-134](file://architecture.md#L122-L134)

## Core Components
- Postgres service: image-based database with healthcheck and persistent volume.
- Backend service: FastAPI app built from backend/Dockerfile, runs migrations at startup, exposes REST API on port 8000, persists FAISS index to a named volume.
- Frontend service: Next.js app built via multi-stage Dockerfile, serves static assets and server bundle on port 3000, communicates with backend over internal network.

Key aspects:
- Environment variables are injected via docker-compose.yml and can be overridden by host .env files.
- Healthcheck ensures Postgres readiness before backend starts.
- Volume mounts persist database state and FAISS index across restarts.

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/Dockerfile:1-17](file://backend/Dockerfile#L1-L17)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)

## Architecture Overview
The system follows a modular monolith architecture deployed as containers:
- Frontend (Next.js) calls backend REST endpoints under /api.
- Backend (FastAPI) handles requests, performs business logic, and interacts with PostgreSQL asynchronously.
- FAISS vector index is stored on disk and persisted via a Docker volume.

```mermaid
sequenceDiagram
participant User as "Browser"
participant FE as "Frontend Container"
participant BE as "Backend Container"
participant DB as "PostgreSQL Container"
User->>FE : Open UI (port 3000)
FE->>BE : HTTP GET /api/health
BE->>DB : Connect (asyncpg)
DB-->>BE : Ready
BE-->>FE : 200 OK
FE-->>User : UI loaded
```

**Diagram sources**
- [docker-compose.yml:21-34](file://docker-compose.yml#L21-L34)
- [backend/app/main.py:24-30](file://backend/app/main.py#L24-L30)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

## Detailed Component Analysis

### Docker Compose Orchestration
- Services defined: postgres, backend, frontend.
- Postgres:
  - Image: postgres:16-alpine
  - Environment: POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB
  - Volume: postgres_data mounted to /var/lib/postgresql/data
  - Healthcheck: pg_isready using provided credentials and database name
- Backend:
  - Build context: ./backend
  - Command: run Alembic migrations then start Uvicorn on 0.0.0.0:8000
  - Environment: DATABASE_URL
  - Volume: faiss_index mounted to /app/data/faiss
  - Ports: 8000:8000
  - Depends on postgres with condition service_healthy
- Frontend:
  - Build context: ./frontend with build arg NEXT_PUBLIC_API_URL
  - Environment: INTERNAL_API_URL for server-side fetches
  - Ports: 3000:3000
  - Depends on backend

```mermaid
flowchart TD
Start(["Compose Up"]) --> InitDB["Start Postgres<br/>Healthcheck: pg_isready"]
InitDB --> WaitDB{"Healthy?"}
WaitDB --> |No| RetryDB["Retry healthcheck"] --> WaitDB
WaitDB --> |Yes| StartBE["Build & Start Backend<br/>alembic upgrade head + uvicorn"]
StartBE --> StartFE["Build & Start Frontend<br/>next start"]
StartFE --> Ready(["All services ready"])
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

### Backend Dockerfile
- Base image: python:3.12-slim
- Installs ffmpeg for audio processing pipeline
- Copies requirements.txt and installs Python dependencies without cache
- Copies application code
- Exposes port 8000
- Runs Uvicorn with app.main:app

Optimization notes:
- Layer caching via requirements.txt install before copying source
- Minimal base image reduces size
- ffmpeg installed once during build

Runtime settings:
- Host binding to 0.0.0.0
- Port 8000 exposed

**Section sources**
- [backend/Dockerfile:1-17](file://backend/Dockerfile#L1-L17)
- [backend/requirements.txt:1-10](file://backend/requirements.txt#L1-L10)

### Frontend Dockerfile
- Multi-stage build:
  - Builder stage: node:20-alpine, sets NEXT_PUBLIC_API_URL via ARG and ENV, installs npm dependencies, builds Next.js app
  - Runtime stage: node:20-alpine, copies standalone output and static assets, sets NODE_ENV=production, exposes port 3000, runs server.js

Build optimization:
- Separate builder and runtime stages minimize final image size
- Standalone output allows running without full Next.js dev tooling
- Build-time env var injection for NEXT_PUBLIC_* variables

Runtime settings:
- Production Node environment
- Serves Next.js server bundle on port 3000

**Section sources**
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)
- [frontend/package.json:1-29](file://frontend/package.json#L1-L29)

### Environment Variables and Configuration
- Postgres credentials and database name configured via environment variables in docker-compose.yml
- Backend DATABASE_URL points to Postgres service using service name resolution
- Frontend NEXT_PUBLIC_API_URL set at build time; INTERNAL_API_URL used for server-side fetches inside the container network
- Backend Settings class reads database_url and other config values from environment or .env file

Best practices:
- Use docker-compose.yml to centralize environment configuration
- Override defaults via host .env file if needed
- Keep secrets out of version control

**Section sources**
- [docker-compose.yml:5-8](file://docker-compose.yml#L5-L8)
- [docker-compose.yml:25-26](file://docker-compose.yml#L25-L26)
- [docker-compose.yml:39-43](file://docker-compose.yml#L39-L43)
- [backend/app/core/config.py:1-24](file://backend/app/core/config.py#L1-L24)

### Volume Persistence
- postgres_data volume persists database files under /var/lib/postgresql/data
- faiss_index volume persists FAISS index files under /app/data/faiss
- Ensures data survives container restarts and rebuilds

Recommendations:
- Back up postgres_data regularly
- Monitor faiss_index volume size as embeddings grow

**Section sources**
- [docker-compose.yml:9-10](file://docker-compose.yml#L9-L10)
- [docker-compose.yml:27-29](file://docker-compose.yml#L27-L29)
- [database.md:89-106](file://database.md#L89-L106)

### Network Configuration and Service Communication
- Containers communicate over Docker’s default bridge network
- Backend reachable at http://backend:8000 from frontend container
- Frontend exposed on host port 3000
- Backend exposed on host port 8000
- CORS configured to allow frontend origin

Communication patterns:
- Frontend makes REST calls to backend /api endpoints
- Backend connects to Postgres using asyncpg with connection pooling enabled

**Section sources**
- [docker-compose.yml:41-47](file://docker-compose.yml#L41-47)
- [backend/app/main.py:12-18](file://backend/app/main.py#L12-L18)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

### Health Checks and Dependencies
- Postgres healthcheck uses pg_isready with user, password, and database name
- Backend depends on postgres being healthy before starting
- Frontend depends on backend availability

Operational tips:
- Adjust interval, timeout, and retries based on environment
- Use docker compose logs to inspect startup issues

**Section sources**
- [docker-compose.yml:11-19](file://docker-compose.yml#L11-L19)
- [docker-compose.yml:32-34](file://docker-compose.yml#L32-L34)
- [docker-compose.yml:46-47](file://docker-compose.yml#L46-L47)

## Dependency Analysis
Service dependency graph:
- Frontend depends on Backend
- Backend depends on Postgres (healthy)
- Postgres has no dependencies

Container-level dependencies ensure correct startup order and readiness.

```mermaid
graph LR
FE["Frontend"] --> BE["Backend"]
BE --> DB["PostgreSQL"]
```

**Diagram sources**
- [docker-compose.yml:32-34](file://docker-compose.yml#L32-L34)
- [docker-compose.yml:46-47](file://docker-compose.yml#L46-L47)

**Section sources**
- [docker-compose.yml:32-34](file://docker-compose.yml#L32-L34)
- [docker-compose.yml:46-47](file://docker-compose.yml#L46-L47)

## Performance Considerations
- Backend:
  - Use connection pooling (enabled via pool_pre_ping)
  - Keep FAISS index in memory after loading for fast similarity search
  - Avoid heavy synchronous operations in request handlers
- Frontend:
  - Leverage Next.js standalone output for efficient production runtime
  - Minimize client-side state; rely on backend as source of truth
- Database:
  - Tune Postgres shared_buffers and work_mem for workload characteristics
  - Regularly vacuum and analyze tables
- Volumes:
  - Place postgres_data and faiss_index on fast storage (SSD)
  - Monitor disk usage and implement retention policies

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Postgres not ready:
  - Check healthcheck logs and adjust retry parameters
  - Verify credentials match environment variables
- Backend fails to connect:
  - Ensure DATABASE_URL points to postgres service hostname
  - Confirm Alembic migrations ran successfully
- Frontend cannot reach backend:
  - Validate NEXT_PUBLIC_API_URL and INTERNAL_API_URL
  - Check CORS settings if browser blocks requests
- Volume permissions:
  - Ensure container user has write access to mounted volumes
  - Rebuild containers if permission errors occur

Debugging steps:
- Inspect logs: docker compose logs <service>
- Exec into containers: docker compose exec <service> sh
- Test connectivity: curl http://localhost:8000/api/health

**Section sources**
- [docker-compose.yml:11-19](file://docker-compose.yml#L11-L19)
- [backend/app/main.py:24-30](file://backend/app/main.py#L24-L30)

## Conclusion
SawtQari’s Docker configuration provides a robust, scalable foundation for personal deployment. The multi-container setup with docker-compose orchestrates PostgreSQL, FastAPI backend, and Next.js frontend with clear separation of concerns, persistent storage, and health checks. By following the documented best practices for environment management, volume persistence, and performance tuning, users can reliably deploy and operate the application locally or on home servers.

[No sources needed since this section summarizes without analyzing specific files]