# Health Endpoints

<cite>
**Referenced Files in This Document**
- [health.py](file://backend/app/api/health.py)
- [main.py](file://backend/app/main.py)
- [database.py](file://backend/app/core/database.py)
- [config.py](file://backend/app/core/config.py)
- [api.md](file://api.md)
- [test_health.py](file://backend/tests/test_health.py)
- [api.ts](file://frontend/lib/api.ts)
- [index.ts](file://frontend/types/index.ts)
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
This document provides API documentation for the health check endpoints that expose system status information. The primary endpoint is GET /health, which returns a lightweight JSON payload indicating overall service liveness and database connectivity. It is designed to be used by frontend applications and infrastructure tools (e.g., Docker healthchecks, orchestrators, monitoring systems) to verify availability and basic operational readiness.

## Project Structure
The health endpoint is implemented as a FastAPI router and mounted at two paths:
- Root path: /health (for convenience and Docker health checks)
- API prefix: /api/health (consistent with other API routes)

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>app/main.py"]
B["Health Router<br/>app/api/health.py"]
C["Database Engine<br/>app/core/database.py"]
end
A --> B
B --> C
```

**Diagram sources**
- [main.py:24-27](file://backend/app/main.py#L24-L27)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

**Section sources**
- [main.py:24-27](file://backend/app/main.py#L24-L27)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

## Core Components
- Health Endpoint: GET /health returns a JSON object with fields indicating application status and database connectivity.
- Database Connectivity Check: The endpoint attempts a lightweight query to validate the database connection.
- Dual Mounting: The same router is included under both root (/health) and API prefix (/api/health).

Key behaviors:
- Always responds with HTTP 200, even if the database is unreachable; the response body reflects database status.
- Returns a minimal payload suitable for frequent polling or liveness probes.

**Section sources**
- [health.py:9-18](file://backend/app/api/health.py#L9-L18)
- [main.py:24-27](file://backend/app/main.py#L24-L27)

## Architecture Overview
The health endpoint performs a simple liveness probe and database connectivity check. It does not perform heavy operations and avoids leaking internal errors to clients.

```mermaid
sequenceDiagram
participant Client as "Client"
participant FastAPI as "FastAPI App"
participant HealthRouter as "Health Router"
participant DBEngine as "SQLAlchemy Async Engine"
Client->>FastAPI : GET /health or GET /api/health
FastAPI->>HealthRouter : Route request
HealthRouter->>DBEngine : Connect and execute SELECT 1
DBEngine-->>HealthRouter : Success or Exception
HealthRouter-->>FastAPI : {"status" : "ok", "database" : "ok|error"}
FastAPI-->>Client : 200 OK + JSON body
```

**Diagram sources**
- [health.py:9-18](file://backend/app/api/health.py#L9-L18)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [main.py:24-27](file://backend/app/main.py#L24-L27)

## Detailed Component Analysis

### GET /health
- Method: GET
- Paths:
  - /health
  - /api/health
- Purpose: Liveness probe and database connectivity check.
- Request: None required.
- Response:
  - HTTP Status Code: 200 (always)
  - Body Schema:
    - status: string — always "ok"
    - database: string — "ok" when database connection succeeds, "error" otherwise
- Example Responses:
  - Successful: { "status": "ok", "database": "ok" }
  - Database error: { "status": "ok", "database": "error" }
- Error Handling:
  - No HTTP error codes are returned for database failures; instead, the response body indicates database status.
  - Internal exceptions are caught and do not leak stack traces.

Usage examples:
- Frontend connectivity check:
  - Call GET /health on app startup or periodically to verify backend availability.
  - If database field is "error", display a degraded state message while still allowing UI interactions.
- Infrastructure monitoring:
  - Use /health as a Docker healthcheck or orchestrator liveness probe.
  - Polling interval can be moderate (e.g., every 10–30 seconds) due to its lightweight nature.

Frontend integration:
- The frontend exposes a getHealth function that calls /health and expects a HealthResponse type.
- The HealthResponse type includes status and database fields.

**Section sources**
- [health.py:9-18](file://backend/app/api/health.py#L9-L18)
- [test_health.py:8-13](file://backend/tests/test_health.py#L8-L13)
- [test_health.py:16-19](file://backend/tests/test_health.py#L16-L19)
- [api.ts:49-52](file://frontend/lib/api.ts#L49-L52)
- [index.ts:3-6](file://frontend/types/index.ts#L3-L6)

### Additional Health-Related Information
- Base URL for API endpoints: /api
- The health endpoint is also available at root /health for ease of use in container healthchecks.
- Error envelope convention applies to other endpoints; however, /health intentionally returns 200 and uses body fields to indicate status.

**Section sources**
- [api.md:3](file://api.md#L3)
- [api.md:8-10](file://api.md#L8-L10)
- [main.py:24-27](file://backend/app/main.py#L24-L27)

## Dependency Analysis
The health endpoint depends on:
- FastAPI router for route definition and request handling.
- SQLAlchemy async engine for database connectivity verification.
- Configuration settings for database URL and pool parameters.

```mermaid
classDiagram
class HealthRouter {
+get("/health") dict
}
class DatabaseEngine {
+connect()
+execute(text("SELECT 1"))
}
class Settings {
+database_url : str
+pool_pre_ping : bool
}
HealthRouter --> DatabaseEngine : "uses"
DatabaseEngine --> Settings : "configured by"
```

**Diagram sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [config.py:1-24](file://backend/app/core/config.py#L1-L24)

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [config.py:1-24](file://backend/app/core/config.py#L1-L24)

## Performance Considerations
- Lightweight operation: The endpoint executes a minimal SQL query ("SELECT 1") to verify connectivity without loading heavy resources.
- Non-blocking: Uses asynchronous database engine to avoid blocking requests.
- Pool pre-ping: Enabled to ensure connection validity before use, reducing failed queries.
- Recommended polling intervals:
  - Frontend: 10–30 seconds for connectivity checks.
  - Infrastructure: 5–15 seconds for liveness/readiness probes.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connectivity failures:
  - Symptom: database field in response is "error".
  - Action: Verify database URL configuration and network reachability.
  - Logs: Server-side logs will contain details; client should not receive stack traces.
- Unexpected HTTP errors:
  - The /health endpoint always returns 200; any non-200 responses likely originate from middleware or misconfiguration.
- CORS issues:
  - Ensure allowed origins include the frontend origin.

Validation references:
- Tests assert 200 status and expected response fields for both /health and /api/health.

**Section sources**
- [test_health.py:8-13](file://backend/tests/test_health.py#L8-L13)
- [test_health.py:16-19](file://backend/tests/test_health.py#L16-L19)
- [config.py:14-17](file://backend/app/core/config.py#L14-L17)

## Conclusion
The GET /health endpoint provides a reliable and lightweight mechanism for verifying application liveness and database connectivity. It is designed for frequent polling by both frontend applications and infrastructure components. The response schema is minimal and predictable, ensuring easy integration and robust monitoring strategies.

[No sources needed since this section summarizes without analyzing specific files]