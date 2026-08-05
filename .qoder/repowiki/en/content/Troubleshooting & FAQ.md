# Troubleshooting & FAQ

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [docker-compose.yml](file://docker-compose.yml)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/package.json](file://frontend/package.json)
- [backend/alembic.ini](file://backend/alembic.ini)
- [backend/alembic/env.py](file://backend/alembic/env.py)
- [backend/app/models/__init__.py](file://backend/app/models/__init__.py)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
</cite>

## Table of Contents
1. Introduction
2. Project Structure
3. Core Components
4. Architecture Overview
5. Detailed Component Analysis
6. Dependency Analysis
7. Performance Considerations
8. Troubleshooting Guide
9. Conclusion
10. Appendices

## Introduction
This document provides comprehensive troubleshooting guidance and frequently asked questions for SawtQari. It focuses on resolving database connection problems, Docker container issues, ML model loading errors, FAISS index corruption, performance bottlenecks, memory issues, network connectivity problems, API endpoint debugging, background job failures, frontend-backend communication issues, error messages and resolutions, platform-specific issues, dependency conflicts, upgrade procedures, logs analysis, monitoring setup, escalation procedures, and community support resources.

The project is a personal web application for speaker recognition (identifying the qari from voice), with an Islamic-themed UI and dark/light mode. The repository includes backend (FastAPI + SQLAlchemy async), frontend (Next.js), PostgreSQL via Docker, and FAISS index persistence.

**Section sources**
- [README.md:1-25](file://README.md#L1-L25)

## Project Structure
SawtQari consists of three primary services orchestrated by Docker Compose:
- Postgres service with health checks and persistent data volume
- Backend service running FastAPI with Alembic migrations and FAISS index directory mounted
- Frontend service built with Next.js and configured to call the backend via environment variables

```mermaid
graph TB
subgraph "Docker Services"
PG["PostgreSQL<br/>postgres:16-alpine"]
BE["Backend<br/>FastAPI + Uvicorn"]
FE["Frontend<br/>Next.js Standalone"]
end
subgraph "Volumes"
VDB["postgres_data"]
VFAISS["faiss_index"]
end
FE --> |"HTTP /api"| BE
BE --> |"asyncpg"| PG
BE --> |"read/write"| VFAISS
BE --> |"depends_on healthy"| PG
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Core Components
- Backend Application: FastAPI app with CORS middleware and routers under /api and root for health probes.
- Configuration: Centralized settings using pydantic-settings with environment file support and defaults.
- Database: Async SQLAlchemy engine and session factory with pool_pre_ping enabled; models registered via package import.
- Health Endpoint: Liveness probe that also verifies database connectivity.
- Migrations: Alembic configuration and async migration runner reading DATABASE_URL from environment.
- Containers: Backend and Frontend Dockerfiles define build steps, ports, and runtime commands.

**Section sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/alembic.ini:1-40](file://backend/alembic.ini#L1-L40)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)

## Architecture Overview
The system follows a simple microservice architecture:
- Frontend serves static assets and server-side rendering, calling backend via INTERNAL_API_URL or NEXT_PUBLIC_API_URL depending on context.
- Backend exposes REST endpoints under /api and a root-level health probe.
- Database is managed by Postgres with Alembic handling schema evolution.
- FAISS index files are persisted via a named volume.

```mermaid
sequenceDiagram
participant User as "Browser"
participant FE as "Frontend Container"
participant BE as "Backend Container"
participant DB as "PostgreSQL"
User->>FE : Open App
FE->>BE : GET /api/health (server-side fetch)
BE->>DB : SELECT 1 (async)
DB-->>BE : OK
BE-->>FE : {status : "ok", database : "ok"}
FE-->>User : Render UI
```

**Diagram sources**
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

## Detailed Component Analysis

### Backend Application and CORS
- The FastAPI app initializes with title/version from settings and adds CORS middleware configured with allowed origins from settings.
- Routers are included under /api and root for health probing.

Common issues:
- CORS errors when frontend origin does not match settings.cors_origins.
- Router prefix mismatches causing 404 on expected endpoints.

Resolution steps:
- Ensure NEXT_PUBLIC_API_URL and INTERNAL_API_URL point to correct backend host/port.
- Verify settings.cors_origins includes the frontend origin used during development or production.

**Section sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-22)

### Configuration Management
- Settings are loaded from .env with extra keys ignored.
- Defaults include database_url, cors_origins, and faiss_index_dir.

Common issues:
- Missing or incorrect DATABASE_URL leading to connection failures.
- Incorrect CORS origins blocking browser requests.
- Wrong FAISS index directory path causing index load/save errors.

Resolution steps:
- Validate .env values and docker-compose environment overrides.
- Confirm port bindings and hostnames resolve within containers.

**Section sources**
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-22)

### Database Connectivity and Sessions
- Async engine created with pool_pre_ping enabled to detect stale connections.
- Session factory configured with expire_on_commit=False for long-running operations.
- Base class imported by models package to register metadata.

Common issues:
- Connection refused or authentication errors due to wrong credentials/host/port.
- Stale connections causing intermittent query failures.
- Models not registered leading to missing tables during migrations.

Resolution steps:
- Check DATABASE_URL format and credentials.
- Use health endpoint to verify DB connectivity.
- Ensure models/__init__.py imports all models before migrations run.

**Section sources**
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-21)
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-21)

### Health Endpoint and Liveness Probe
- GET /health returns status and database status; attempts SELECT 1 and catches exceptions to avoid leaking stack traces.

Common issues:
- Database status shows error while app responds ok.
- Health endpoint timing out due to slow DB or network.

Resolution steps:
- Inspect Postgres logs and network connectivity.
- Increase timeouts if necessary; ensure healthcheck intervals are appropriate.

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-19)

### Alembic Migrations
- Alembic reads DATABASE_URL from environment and configures async migrations.
- Script location set to alembic directory; logging levels configured.

Common issues:
- Migration fails due to missing env var DATABASE_URL.
- Offline mode misconfiguration preventing SQL emission.
- Model metadata not registered causing table mismatch.

Resolution steps:
- Ensure DATABASE_URL is set in environment.
- Run migrations online inside backend container where models are imported.
- Verify alembic.ini paths and log levels.

**Section sources**
- [backend/alembic.ini:1-40](file://backend/alembic.ini#L1-40)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-68)

### Docker Compose Orchestration
- Postgres image with healthcheck using pg_isready.
- Backend runs Alembic upgrade head then starts Uvicorn; mounts FAISS index volume.
- Frontend builds with NEXT_PUBLIC_API_URL and uses INTERNAL_API_URL at runtime.

Common issues:
- Service startup order causing backend to start before Postgres is healthy.
- Volume permissions preventing FAISS writes.
- Port conflicts or incorrect host mappings.

Resolution steps:
- Verify depends_on conditions and healthcheck success.
- Check volume ownership and permissions.
- Ensure no other processes bind to ports 8000/3000.

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

### Backend Dockerfile
- Uses python:3.12-slim, installs requirements, copies code, exposes 8000, runs uvicorn.

Common issues:
- Missing dependencies in requirements.txt.
- Incorrect working directory or entrypoint command.

Resolution steps:
- Rebuild image after updating requirements.
- Validate CMD arguments and host binding.

**Section sources**
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-13)

### Frontend Dockerfile
- Multi-stage build with Node 20 Alpine; sets NEXT_PUBLIC_API_URL at build time; runs standalone server.

Common issues:
- NEXT_PUBLIC_API_URL mismatch between build and runtime.
- INTERNAL_API_URL not set causing server-side fetch failures.

Resolution steps:
- Pass correct args during build and set env vars at runtime.
- Ensure server.js exists in standalone output.

**Section sources**
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-25)

### Frontend API Client
- getHealth calls SERVER_API_URL which defaults to INTERNAL_API_URL or localhost fallback.
- Throws error if response is not ok.

Common issues:
- Network unreachable or DNS resolution failure.
- Incorrect URL causing 404 or 500 responses.

Resolution steps:
- Validate INTERNAL_API_URL and NEXT_PUBLIC_API_URL.
- Check container networking and firewall rules.

**Section sources**
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)

## Dependency Analysis
Key runtime dependencies:
- Backend: FastAPI, Uvicorn, SQLAlchemy async, asyncpg, Alembic, pydantic-settings.
- Frontend: Next.js 14, React 18, TypeScript tooling.

Potential conflicts:
- Python version mismatch with required versions.
- Node version incompatibility with Next.js.

Resolution steps:
- Pin versions in requirements.txt and package.json.
- Use official images specified in Dockerfiles.

**Section sources**
- [backend/requirements.txt:1-7](file://backend/requirements.txt#L1-7)
- [frontend/package.json:1-29](file://frontend/package.json#L1-29)

## Performance Considerations
- Database pooling: pool_pre_ping helps detect stale connections; tune pool size based on workload.
- Async I/O: Ensure endpoints remain non-blocking; avoid heavy CPU tasks in request handlers.
- FAISS index: Keep index directory on fast storage; monitor disk I/O and memory usage during vector operations.
- Frontend caching: Avoid excessive client-side caching for dynamic data; use cache: "no-store" for health checks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### Database Connection Problems
Symptoms:
- Health endpoint reports database: error.
- Backend logs show connection refused or authentication errors.
- Alembic migrations fail with connection errors.

Diagnostic steps:
- Verify DATABASE_URL format and credentials in environment.
- Test connectivity from backend container using pg_isready or psql.
- Check Postgres container health status and logs.

Resolution steps:
- Correct DATABASE_URL and restart backend.
- Ensure Postgres user, password, and database name match compose environment.
- If using external DB, confirm network reachability and firewall rules.

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-19)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-68)

### Docker Container Issues
Symptoms:
- Services fail to start or crash immediately.
- Port conflicts or inability to access frontend/backend.
- Volume mount permission errors.

Diagnostic steps:
- Inspect container logs for errors.
- Check port bindings and existing processes on ports 8000/3000.
- Verify volume ownership and permissions for postgres_data and faiss_index.

Resolution steps:
- Rebuild images after changes to Dockerfiles or requirements.
- Adjust environment variables and restart services.
- Fix volume permissions or re-create volumes.

**Section sources**
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-25)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

### ML Model Loading Errors
Symptoms:
- Errors when loading ML models or embeddings.
- Missing model files or incompatible formats.
- Memory exhaustion during model initialization.

Diagnostic steps:
- Check model file paths and existence in mounted volumes.
- Validate model version compatibility with application code.
- Monitor memory usage and adjust limits if necessary.

Resolution steps:
- Ensure model artifacts are present and readable.
- Upgrade or downgrade model versions as per compatibility matrix.
- Increase container memory limits and optimize model loading strategies.

[No sources needed since this section provides general guidance]

### FAISS Index Corruption
Symptoms:
- Failures to read or write FAISS index files.
- Inconsistent search results or crashes during index operations.
- Disk space exhaustion or permission errors.

Diagnostic steps:
- Verify FAISS index directory permissions and available disk space.
- Check for partial writes or interrupted operations.
- Validate index integrity by rebuilding if necessary.

Resolution steps:
- Rebuild FAISS index from source embeddings.
- Implement checkpointing and recovery mechanisms.
- Monitor disk I/O and set alerts for low disk space.

[No sources needed since this section provides general guidance]

### Performance Bottlenecks
Symptoms:
- Slow API responses or high latency.
- High CPU or memory usage spikes.
- Database query slowdowns.

Diagnostic steps:
- Profile backend endpoints to identify slow operations.
- Monitor database query performance and add indexes if needed.
- Analyze frontend bundle size and client-side processing.

Resolution steps:
- Optimize hot paths and reduce synchronous operations.
- Tune database queries and connection pool settings.
- Implement caching strategies for frequently accessed data.

[No sources needed since this section provides general guidance]

### Memory Issues
Symptoms:
- Out-of-memory errors or frequent garbage collection pauses.
- Crashes during large data processing or model loading.

Diagnostic steps:
- Monitor memory usage trends and peak consumption.
- Identify memory leaks or inefficient data structures.
- Review container memory limits and host resources.

Resolution steps:
- Reduce batch sizes and process data incrementally.
- Optimize data structures and release references promptly.
- Adjust container resource limits and scale horizontally if needed.

[No sources needed since this section provides general guidance]

### Network Connectivity Problems
Symptoms:
- Timeouts or connection refused errors between frontend and backend.
- DNS resolution failures in containerized environments.
- Firewall or proxy blocking requests.

Diagnostic steps:
- Test network connectivity using curl or ping from containers.
- Verify DNS settings and internal service discovery.
- Check firewall rules and proxy configurations.

Resolution steps:
- Correct service URLs and ensure proper hostname resolution.
- Configure proxies and firewalls to allow traffic.
- Use health endpoints to validate connectivity.

**Section sources**
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-13)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

### API Endpoints Debugging
Symptoms:
- 404 Not Found or 500 Internal Server Error.
- CORS errors preventing browser requests.
- Unexpected response payloads.

Diagnostic steps:
- Use health endpoint to verify backend availability.
- Inspect request headers and origins for CORS compliance.
- Log request/response details in development mode.

Resolution steps:
- Update CORS settings to include frontend origins.
- Validate endpoint routes and prefixes.
- Add detailed logging and error handling in endpoints.

**Section sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-21)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-19)

### Background Job Failures
Symptoms:
- Jobs not executing or failing intermittently.
- No logs indicating job execution.
- Queue backlogs growing.

Diagnostic steps:
- Check job queue status and worker processes.
- Inspect logs for exceptions and retry policies.
- Verify dependencies and external service availability.

Resolution steps:
- Restart workers and clear failed jobs.
- Implement retry logic and dead letter queues.
- Monitor job metrics and alert on failures.

[No sources needed since this section provides general guidance]

### Frontend-Backend Communication Issues
Symptoms:
- Fetch errors or network unreachable.
- Incorrect API URLs causing 404 or 500.
- Mixed content warnings in HTTPS environments.

Diagnostic steps:
- Validate NEXT_PUBLIC_API_URL and INTERNAL_API_URL.
- Check browser console for network errors.
- Inspect server-side fetch behavior in Next.js.

Resolution steps:
- Correct API URLs and ensure consistent protocol usage.
- Handle errors gracefully in client code.
- Use reverse proxy to unify endpoints if needed.

**Section sources**
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-25)

### Error Messages and Resolutions
Common errors:
- Connection refused: Verify database host, port, and credentials.
- Authentication failed: Check username/password and database permissions.
- CORS policy blocked: Update allowed origins in settings.
- File not found: Ensure model/index files exist and are accessible.
- Permission denied: Fix volume permissions and file ownership.

Resolution steps:
- Consult relevant sections above for specific fixes.
- Enable verbose logging to capture detailed error information.
- Use health endpoints and diagnostic tools to isolate issues.

[No sources needed since this section provides general guidance]

### Frequently Asked Questions

Configuration:
- Where are environment variables defined?
  - In .env file and docker-compose.yml environment sections.
- How to change CORS origins?
  - Update settings.cors_origins in configuration.

Deployment:
- How to deploy on a single machine?
  - Use provided docker-compose.yml for local deployment.
- How to handle persistent data?
  - Use named volumes for Postgres and FAISS index.

Usage Patterns:
- How to run migrations?
  - Backend command runs alembic upgrade head on startup.
- How to access health endpoint?
  - GET /health or /api/health returns status and database health.

Platform-Specific Issues:
- Windows vs Linux line endings causing script errors?
  - Convert files to Unix line endings.
- Docker Desktop resource limits affecting performance?
  - Increase CPU and memory allocations.

Dependency Conflicts:
- Python version incompatibility?
  - Ensure Python >= 3.11 as specified in pyproject.toml.
- Node version mismatch?
  - Use Node 20 as defined in frontend Dockerfile.

Upgrade Procedures:
- How to upgrade dependencies?
  - Update requirements.txt and package.json, rebuild images.
- How to apply new database migrations?
  - Restart backend to trigger alembic upgrade head.

Logs Analysis:
- Where to find backend logs?
  - Console output from Uvicorn and Alembic.
- How to enable verbose logging?
  - Adjust log levels in alembic.ini and application settings.

Monitoring Setup:
- How to monitor service health?
  - Use health endpoint and container healthchecks.
- How to track performance metrics?
  - Integrate APM tools and collect system metrics.

Escalation Procedures:
- When to escalate complex problems?
  - After exhausting local diagnostics and reproducing issues consistently.
- Who to contact for support?
  - Refer to community channels and issue trackers.

Community Support Resources:
- Documentation links and repositories for additional help.
- Forums and discussion groups for troubleshooting assistance.

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-22)
- [backend/alembic.ini:1-40](file://backend/alembic.ini#L1-40)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-68)
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-25)
- [backend/requirements.txt:1-7](file://backend/requirements.txt#L1-7)
- [frontend/package.json:1-29](file://frontend/package.json#L1-29)

## Conclusion
This troubleshooting guide covers common issues and resolutions for SawtQari, focusing on database connectivity, Docker orchestration, ML model loading, FAISS index management, performance optimization, and operational best practices. By following the diagnostic steps and solutions outlined, users can effectively identify and resolve problems, ensuring stable and efficient operation of the application.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Logs Analysis Guide
- Backend logs: View Uvicorn output and Alembic migration logs.
- Database logs: Inspect Postgres logs for connection and query errors.
- Frontend logs: Check browser console and Next.js server logs.

### Monitoring Setup
- Health checks: Use /health endpoint for liveness and readiness probes.
- Metrics collection: Integrate Prometheus or similar tools for system metrics.
- Alerting: Configure alerts for critical errors and performance thresholds.

### Escalation Procedures
- Reproduce issues consistently and gather logs.
- Document environment details and steps taken.
- Contact maintainers or community channels with detailed reports.

### Community Support Resources
- Repository documentation and issue tracker.
- Discussion forums and chat channels for user support.

[No sources needed since this section provides general guidance]