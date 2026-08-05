# FastAPI Application Setup

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/core/config.py)
- [health.py](file://backend/app/api/health.py)
- [database.py](file://backend/app/core/database.py)
- [Dockerfile](file://backend/Dockerfile)
- [requirements.txt](file://backend/requirements.txt)
- [test_health.py](file://backend/tests/test_health.py)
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
This document explains how the FastAPI backend is initialized and configured, focusing on:
- Creating the FastAPI application with title and version
- Configuring CORS middleware
- Including routers for health endpoints under both /api prefix and root path (for Docker health checks)
- Structuring startup and dependency injection patterns
- Error handling and logging considerations
- Performance optimization techniques specific to FastAPI applications

The backend uses Uvicorn as the ASGI server and Pydantic Settings for configuration management.

## Project Structure
The relevant backend files for application setup are organized as follows:
- Application entry point and middleware registration live in the main module
- Configuration is centralized using a settings class
- Health endpoint logic is defined in a dedicated router
- Database engine and session factory are configured for async SQLAlchemy usage
- The Docker image runs the app via Uvicorn

```mermaid
graph TB
A["app/main.py<br/>FastAPI app + CORS + routers"] --> B["app/api/health.py<br/>Health router"]
A --> C["app/core/config.py<br/>Settings"]
B --> D["app/core/database.py<br/>Async engine + session"]
E["Dockerfile<br/>uvicorn command"] --> A
F["requirements.txt<br/>dependencies"] --> A
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [requirements.txt:1-7](file://backend/requirements.txt#L1-L7)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [requirements.txt:1-7](file://backend/requirements.txt#L1-L7)

## Core Components
- FastAPI instance creation with title from settings and fixed version string
- CORS middleware configured with origins, credentials, methods, and headers
- Router inclusion for health endpoints at both /api/health and /health
- Async database engine and session factory for health probe
- Uvicorn server invocation in Docker

Key responsibilities:
- Centralized configuration via a settings object
- Minimal, robust health check that validates DB connectivity without leaking errors
- Clear separation between app bootstrap and route definitions

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)

## Architecture Overview
The application bootstraps by importing dependencies, creating the FastAPI app, adding CORS middleware, and including routers. The health endpoint performs an async database ping to report DB status.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Uvicorn as "Uvicorn Server"
participant App as "FastAPI App"
participant HealthRouter as "Health Router"
participant DB as "AsyncEngine"
Client->>Uvicorn : HTTP GET /health or /api/health
Uvicorn->>App : Route dispatch
App->>HealthRouter : Invoke handler
HealthRouter->>DB : Connect and execute SELECT 1
DB-->>HealthRouter : Success or Exception
HealthRouter-->>App : {status, database}
App-->>Client : 200 OK JSON
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)

## Detailed Component Analysis

### FastAPI Application Entry Point
- Creates the FastAPI instance with title sourced from settings and a fixed version
- Adds CORS middleware with configurable origins, credentials enabled, wildcard methods and headers
- Includes the health router twice:
  - Under /api prefix for API documentation and client usage
  - At root path for Docker health checks and convenience

Practical implications:
- Title appears in OpenAPI docs and responses metadata
- CORS allows cross-origin requests from configured origins with credentials
- Dual routing ensures compatibility with different clients and orchestration tools

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)

#### Class and Module Relationships
```mermaid
classDiagram
class FastAPI_App {
+title : string
+version : string
+add_middleware(middleware)
+include_router(router, prefix)
}
class CORSMiddleware {
+allow_origins : list
+allow_credentials : bool
+allow_methods : list
+allow_headers : list
}
class HealthRouter {
+get("/health")
}
class Settings {
+app_name : string
+cors_origins : list
}
FastAPI_App --> CORSMiddleware : "adds"
FastAPI_App --> HealthRouter : "includes"
FastAPI_App --> Settings : "reads"
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

### CORS Middleware Configuration
- allow_origins: loaded from settings; defaults to a single origin
- allow_credentials: enabled to support cookies and authorization headers
- allow_methods: set to wildcard to accept all HTTP methods
- allow_headers: set to wildcard to accept all headers

Best practices:
- Restrict allow_origins to known domains in production
- Keep allow_credentials true only when necessary
- Narrow down methods and headers if possible for security

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)

### Health Endpoint Router
- Defines a GET /health endpoint returning a JSON body with status and database fields
- Performs an async connection and executes a simple query to validate DB connectivity
- Catches exceptions to ensure the endpoint always returns a response without stack traces

Behavioral notes:
- Returns {"status": "ok", "database": "ok"} when DB is reachable
- Returns {"status": "ok", "database": "error"} when DB is unreachable
- Always responds with 200 to satisfy liveness probes

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

#### Health Check Flow
```mermaid
flowchart TD
Start(["GET /health"]) --> Connect["Connect to DB asynchronously"]
Connect --> Query["Execute SELECT 1"]
Query --> Result{"Query success?"}
Result --> |Yes| SetDBOK["Set database = 'ok'"]
Result --> |No| SetDBErr["Set database = 'error'"]
SetDBOK --> Return["Return {status:'ok', database}"]
SetDBErr --> Return
Return --> End(["Response 200"])
```

**Diagram sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

### Database Engine and Session Factory
- Creates an async SQLAlchemy engine with connection pre-ping enabled
- Provides a session factory bound to the engine
- Exposes a dependency function to yield sessions per request

Operational details:
- pool_pre_ping improves resilience by verifying connections before use
- expire_on_commit=False avoids unnecessary reloads after commits
- get_db yields a session within an async context manager

**Section sources**
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

### Configuration Management
- Uses a Pydantic Settings class with env_file=".env" and extra="ignore"
- Defaults include app name, database URL, CORS origins, and index directory
- Settings are imported and used by the app and database modules

Configuration tips:
- Override values via environment variables or .env file
- Keep secrets out of source control; rely on runtime env injection

**Section sources**
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)

### Docker Startup
- Base image uses Python slim variant
- Installs dependencies from requirements.txt
- Copies application code and exposes port 8000
- Runs Uvicorn serving app.main:app on 0.0.0.0:8000

Deployment notes:
- Ensure environment variables are provided at container runtime
- Use healthcheck endpoints (/health or /api/health) for orchestration

**Section sources**
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [requirements.txt:1-7](file://backend/requirements.txt#L1-L7)

### Testing Patterns
- TestClient is used to assert both /health and /api/health return expected responses
- Validates status codes and JSON structure

Testing guidance:
- Add tests for new routers following the same pattern
- Mock external services where appropriate

**Section sources**
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)

## Dependency Analysis
The application’s runtime dependencies include FastAPI, Uvicorn, SQLAlchemy async drivers, asyncpg, Alembic, and Pydantic Settings. The main module depends on config and routers; the health router depends on the database engine.

```mermaid
graph LR
Main["app/main.py"] --> Config["app/core/config.py"]
Main --> Health["app/api/health.py"]
Health --> DB["app/core/database.py"]
DB --> Config
Docker["Dockerfile"] --> Main
Deps["requirements.txt"] --> Main
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [requirements.txt:1-7](file://backend/requirements.txt#L1-L7)

**Section sources**
- [requirements.txt:1-7](file://backend/requirements.txt#L1-L7)

## Performance Considerations
- Use async endpoints and async database operations to handle concurrent requests efficiently
- Enable connection pre-ping to avoid stale connections
- Keep middleware minimal and efficient; CORS adds overhead but is necessary for cross-origin access
- Prefer structured logging and level filtering to reduce I/O cost
- Avoid heavy work in request handlers; offload long-running tasks to background workers
- Tune Uvicorn workers based on CPU cores and workload characteristics

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- CORS errors: verify allow_origins includes the client’s origin and that credentials are required
- Health endpoint failing: ensure database_url is correct and the database is reachable
- Port conflicts: confirm Uvicorn binds to the intended host and port in Docker
- Environment misconfiguration: validate .env or runtime environment variables for settings

Debugging steps:
- Inspect logs from Uvicorn for startup and request errors
- Test endpoints locally with curl or a browser
- Validate database connectivity outside the app using the same connection parameters

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [Dockerfile:1-13](file://backend/Dockerfile#L1-L13)

## Conclusion
The FastAPI application is initialized with a clear separation of concerns: configuration, middleware, routers, and database utilities. The health endpoint provides reliable liveness checks for both API consumers and orchestration systems. By following the patterns shown here, you can add new routers, configure middleware, and optimize performance while maintaining robust error handling and maintainable structure.

[No sources needed since this section summarizes without analyzing specific files]