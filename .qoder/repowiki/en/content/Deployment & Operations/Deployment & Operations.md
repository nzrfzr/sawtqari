# Deployment & Operations

<cite>
**Referenced Files in This Document**
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/alembic/env.py](file://backend/alembic/env.py)
- [backend/alembic.ini](file://backend/alembic.ini)
- [backend/.dockerignore](file://backend/.dockerignore)
- [frontend/.dockerignore](file://frontend/.dockerignore)
- [frontend/next.config.mjs](file://frontend/next.config.mjs)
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
10. [Appendices](#appendices)

## Introduction
This document provides comprehensive deployment and operations guidance for SawtQari using Docker Compose to orchestrate PostgreSQL, the FastAPI backend, and the Next.js frontend. It covers container configuration, persistent volumes, health checks, dependency ordering, environment variables, security best practices, monitoring and logging, backup and recovery procedures for both the database and FAISS indices, scaling considerations, load balancing strategies, performance optimization techniques, troubleshooting, and operational maintenance.

## Project Structure
SawtQari is organized into three primary services:
- PostgreSQL service for relational data persistence
- Backend service (FastAPI + Uvicorn) providing REST endpoints and business logic
- Frontend service (Next.js standalone server) serving the UI and proxying API calls

```mermaid
graph TB
subgraph "Compose Services"
PG["PostgreSQL"]
BE["Backend (FastAPI/Uvicorn)"]
FE["Frontend (Next.js)"]
end
subgraph "Volumes"
VPG["postgres_data"]
VFAISS["faiss_index"]
end
FE --> |"HTTP :3000 -> :8000"| BE
BE --> |"Async DB via asyncpg"| PG
BE --> |"Persist index files"| VFAISS
PG --> |"Persistent storage"| VPG
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)

## Core Components
- Postgres image with healthcheck and named volume for data persistence
- Backend built from Python runtime, running migrations at startup and exposing port 8000
- Frontend built as a Node standalone server, exposing port 3000
- Health endpoint under /api/health and root /health for probes
- Environment-driven configuration via settings and compose variables

Key responsibilities:
- Configuration: centralized settings loaded from environment
- Database: async engine and session management
- Migrations: Alembic executed before starting the app server
- Health: liveness and database connectivity probe

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)

## Architecture Overview
The system follows a simple three-tier architecture orchestrated by Docker Compose. The frontend communicates with the backend over HTTP; the backend connects asynchronously to PostgreSQL and persists FAISS index files on a shared volume.

```mermaid
sequenceDiagram
participant Client as "Browser"
participant FE as "Frontend ( : 3000)"
participant BE as "Backend ( : 8000)"
participant DB as "PostgreSQL"
Client->>FE : GET / (UI)
FE-->>Client : Static assets + JS
Client->>BE : GET /api/health
BE->>DB : SELECT 1 (async)
DB-->>BE : OK
BE-->>Client : {"status" : "ok","database" : "ok"}
```

**Diagram sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Detailed Component Analysis

### Docker Compose Orchestration
- Service definitions: postgres, backend, frontend
- Dependency ordering: backend waits for postgres healthy; frontend waits for backend
- Health check: pg_isready against configured user and database
- Ports: backend 8000, frontend 3000
- Volumes: postgres_data for DB, faiss_index for vector index files

Operational notes:
- Use .env file or environment overrides for secrets and URLs
- Ensure correct hostnames inside compose network (e.g., postgres, backend)
- Keep image versions pinned for reproducibility

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

### Backend Container
- Base image: Python slim
- Dependencies installed from requirements.txt
- Exposes port 8000
- Default command runs Uvicorn; compose overrides to run migrations first

Configuration:
- Settings loaded from environment via pydantic-settings
- CORS configured for frontend origin(s)
- Database URL provided via DATABASE_URL

Migration strategy:
- Alembic env reads DATABASE_URL from environment
- Migration runs once at startup via compose command

Logging:
- Alembic logs to stderr with console handler
- Application logs can be extended with structured logging (recommendation below)

**Section sources**
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [backend/alembic.ini:1-39](file://backend/alembic.ini#L1-L39)

### Frontend Container
- Multi-stage build: builder stage installs dependencies and builds Next.js
- Standalone output mode reduces runtime footprint
- NEXT_PUBLIC_API_URL injected at build time for client-side fetches
- INTERNAL_API_URL used for server-side requests within compose network

Security:
- Do not bake secrets into images; use runtime env only
- Restrict allowed origins in backend CORS

**Section sources**
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)
- [frontend/next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)

### Health Endpoints and Probes
- Root /health and /api/health return status and database connectivity
- Useful for Kubernetes liveness/readiness or Docker healthchecks
- Always returns a response even if DB is down to avoid false negatives

```mermaid
flowchart TD
Start(["Request /health"]) --> CheckDB["Attempt DB connection"]
CheckDB --> DBOK{"Connection OK?"}
DBOK --> |Yes| ReturnOK["Return {status:'ok', database:'ok'}"]
DBOK --> |No| ReturnError["Return {status:'ok', database:'error'}"]
```

**Diagram sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)

### Volume Management and Persistence
- postgres_data: stores PostgreSQL data directory
- faiss_index: stores FAISS index files for vector search
- Ensure backups target these volumes or their mounted paths

Best practices:
- Back up volumes regularly
- Validate integrity after restore
- Version index files per model version to support safe rollbacks

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [database.md:89-108](file://database.md#L89-L108)

### Environment Variables and Configuration
Recommended variables:
- POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB
- DATABASE_URL
- NEXT_PUBLIC_API_URL (build-time)
- INTERNAL_API_URL (runtime)
- CORS origins and other app settings via settings module

Security:
- Store secrets in .env or secret manager
- Avoid committing sensitive values
- Rotate credentials periodically

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

### Security Considerations for Production
- Pin base images and dependencies
- Run containers with minimal privileges
- Enable TLS termination at reverse proxy (e.g., Nginx/Traefik)
- Restrict CORS to trusted origins
- Use strong database credentials and least-privilege users
- Scan images for vulnerabilities regularly

[No sources needed since this section provides general guidance]

### Monitoring and Logging Strategy
- Structured logging: adopt JSON logs for backend and collect via log aggregator
- Metrics: expose application metrics (requests, latency, errors) via Prometheus-compatible endpoint
- Health checks: leverage /health for liveness and readiness
- Centralized logging: ship logs to ELK/Loki/Cloud logging

Recommendations:
- Add request ID propagation across services
- Log key events: migration start/end, DB connection failures, index rebuilds

[No sources needed since this section provides general guidance]

### Backup and Recovery Procedures
Database:
- Use pg_dump for logical backups
- Schedule periodic backups and retain multiple versions
- Test restore procedures regularly

FAISS indices:
- Back up the faiss_index volume contents
- Maintain one index per model_version
- Rebuild index periodically to reconcile with DB state

Recovery steps:
- Restore DB dump to a fresh instance
- Restore FAISS index files to the same structure
- Verify health endpoint and perform sample queries

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [database.md:89-108](file://database.md#L89-L108)

### Scaling and Load Balancing
Horizontal scaling:
- Scale backend replicas behind a reverse proxy/load balancer
- Ensure stateless backend instances; persist indexes on shared storage or external object store
- Use sticky sessions only if necessary (prefer stateless design)

Database scaling:
- Read replicas for read-heavy workloads
- Connection pooling via PgBouncer in front of PostgreSQL

Frontend scaling:
- Stateless static server; scale horizontally easily

[No sources needed since this section provides general guidance]

### Performance Optimization Techniques
- Enable connection pooling for asyncpg
- Tune PostgreSQL parameters (shared_buffers, effective_cache_size, work_mem)
- Cache frequent queries at application level where appropriate
- Optimize FAISS index type and parameters based on dataset size
- Use gzip/brotli compression at reverse proxy

[No sources needed since this section provides general guidance]

## Dependency Analysis
Service dependencies and initialization order are defined in docker-compose.yml:
- backend depends_on postgres with condition service_healthy
- frontend depends_on backend
- Health checks ensure readiness before dependent services start

```mermaid
graph LR
PG["postgres"] --> |healthy| BE["backend"]
BE --> |started| FE["frontend"]
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Performance Considerations
- Use production-grade WSGI/ASGI tuning for Uvicorn workers and threads
- Configure Next.js standalone server with appropriate memory limits
- Monitor DB query latency and adjust indexes accordingly
- Profile FAISS index build/search times and tune k-values

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection failures: verify DATABASE_URL, credentials, and network reachability
- Migration errors: inspect Alembic logs and ensure models are imported correctly
- CORS errors: confirm frontend origin matches backend CORS settings
- Health endpoint failing: check DB connectivity and service logs
- FAISS index missing: ensure volume mount path exists and permissions are correct

Debugging steps:
- Inspect container logs via docker logs
- Exec into containers to validate environment variables
- Test connectivity between services using curl inside containers

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

## Conclusion
SawtQari’s Docker-based deployment leverages clear separation of concerns, robust health checks, and persistent volumes to deliver a reliable single-machine setup. By following the outlined configuration, security, monitoring, backup, and scaling recommendations, operators can maintain a stable and performant production environment.

## Appendices

### Operational Maintenance Checklist
- Regularly rotate secrets and update .env securely
- Update base images and dependencies with security patches
- Validate backups and test restores quarterly
- Monitor resource usage and set alerts for anomalies
- Review logs for errors and warnings weekly

[No sources needed since this section provides general guidance]