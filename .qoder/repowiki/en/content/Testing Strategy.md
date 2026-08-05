# Testing Strategy

<cite>
**Referenced Files in This Document**
- [backend/tests/test_health.py](file://backend/tests/test_health.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/pyproject.toml](file://backend/pyproject.toml)
- [backend/requirements-dev.txt](file://backend/requirements-dev.txt)
- [frontend/package.json](file://frontend/package.json)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [frontend/types/index.ts](file://frontend/types/index.ts)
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
This document defines the testing strategy for SawtQari, covering both backend and frontend. It explains unit and integration testing patterns, test infrastructure setup, data management, continuous integration practices, and guidelines for writing effective tests. It also includes guidance for mocking external dependencies such as FAISS and database connections, maintaining coverage, and performance testing considerations for ML operations and database queries.

## Project Structure
The repository is organized into a FastAPI backend and a Next.js frontend:
- Backend:
  - API endpoints under app/api
  - Core configuration and database utilities under app/core
  - Tests under backend/tests
  - Pytest configured via pyproject.toml and dev requirements
- Frontend:
  - Next.js application pages and components
  - API client utility for server-side fetch calls
  - TypeScript types for API responses

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>app/main.py"]
B["Health Router<br/>app/api/health.py"]
C["Config<br/>app/core/config.py"]
D["Database Utils<br/>app/core/database.py"]
E["Tests<br/>backend/tests/test_health.py"]
end
subgraph "Frontend"
F["Next Page<br/>app/page.tsx"]
G["API Client<br/>lib/api.ts"]
H["Types<br/>types/index.ts"]
end
A --> B
B --> D
A --> C
E --> A
F --> G
G --> H
F --> A
```

**Diagram sources**
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/tests/test_health.py](file://backend/tests/test_health.py)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [frontend/types/index.ts](file://frontend/types/index.ts)

**Section sources**
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/tests/test_health.py](file://backend/tests/test_health.py)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [frontend/types/index.ts](file://frontend/types/index.ts)

## Core Components
- FastAPI application with CORS middleware and health router included under /api and root for Docker probes.
- Health endpoint checks liveness and database connectivity using an async engine connection.
- Configuration via pydantic-settings with environment file support and defaults for database URL, CORS origins, and FAISS index directory.
- Async SQLAlchemy engine and session factory for database access.
- Frontend page that performs a server-side health check and displays status cards for API and database.
- API client utility that fetches health from the backend and returns typed response.

Key implementation references:
- Application assembly and router inclusion: [backend/app/main.py](file://backend/app/main.py)
- Health endpoint logic: [backend/app/api/health.py](file://backend/app/api/health.py)
- Settings and defaults: [backend/app/core/config.py](file://backend/app/core/config.py)
- Database engine and session: [backend/app/core/database.py](file://backend/app/core/database.py)
- Frontend page and status display: [frontend/app/page.tsx](file://frontend/app/page.tsx)
- API client function: [frontend/lib/api.ts](file://frontend/lib/api.ts)
- Types for API response: [frontend/types/index.ts](file://frontend/types/index.ts)

**Section sources**
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [frontend/types/index.ts](file://frontend/types/index.ts)

## Architecture Overview
The system exposes a health endpoint at both /api/health and /health. The frontend performs a server-side fetch to /api/health and renders status indicators based on the response.

```mermaid
sequenceDiagram
participant FE as "Frontend Page<br/>app/page.tsx"
participant API as "API Client<br/>lib/api.ts"
participant BE as "FastAPI App<br/>app/main.py"
participant HR as "Health Router<br/>app/api/health.py"
participant DB as "SQLAlchemy Engine<br/>app/core/database.py"
FE->>API : getHealth()
API->>BE : GET /api/health
BE->>HR : route request
HR->>DB : connect + SELECT 1
DB-->>HR : success or error
HR-->>BE : {status, database}
BE-->>API : JSON response
API-->>FE : HealthResponse
FE->>FE : render StatusCards
```

**Diagram sources**
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)

## Detailed Component Analysis

### Backend Unit Testing (pytest)
- Test client usage: Use FastAPI’s TestClient to call endpoints synchronously in tests.
- Assertions: Validate HTTP status codes and JSON body fields.
- Current example: Health endpoint assertions for both /health and /api/health.

Recommended patterns:
- Isolate tests from real databases by overriding settings.database_url to point to an in-memory SQLite or a test PostgreSQL instance.
- Use fixtures to create and tear down test sessions and indexes.
- Mock external services like FAISS when needed.

References:
- Test file structure and assertions: [backend/tests/test_health.py](file://backend/tests/test_health.py)
- Pytest configuration (asyncio mode): [backend/pyproject.toml](file://backend/pyproject.toml)
- Dev dependencies including pytest and httpx: [backend/requirements-dev.txt](file://backend/requirements-dev.txt)

**Section sources**
- [backend/tests/test_health.py](file://backend/tests/test_health.py)
- [backend/pyproject.toml](file://backend/pyproject.toml)
- [backend/requirements-dev.txt](file://backend/requirements-dev.txt)

### Backend Integration Testing
- End-to-end flow: Start the FastAPI app with TestClient and assert behavior across routers and database interactions.
- Database testing: Use a dedicated test database or an in-memory SQLite; ensure migrations are applied before running tests if models change schema.
- Concurrency: Leverage asyncio_mode auto to run async tests seamlessly.

References:
- Health endpoint integration behavior: [backend/app/api/health.py](file://backend/app/api/health.py)
- Engine and session setup: [backend/app/core/database.py](file://backend/app/core/database.py)

**Section sources**
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)

### Frontend Testing Methodologies
- Component testing: Use React Testing Library to render components and assert UI states and accessibility attributes.
- API integration testing: Mock fetch or use a test harness to simulate backend responses for server-side functions like getHealth.
- User interaction testing: Simulate clicks and verify state changes (e.g., theme toggle).

Current codebase notes:
- The frontend uses Next.js server components to call getHealth during rendering.
- For component tests, wrap components in appropriate providers and mock environment variables (INTERNAL_API_URL).

References:
- Page component and status rendering: [frontend/app/page.tsx](file://frontend/app/page.tsx)
- API client function: [frontend/lib/api.ts](file://frontend/lib/api.ts)
- Types for API response: [frontend/types/index.ts](file://frontend/types/index.ts)
- Package scripts and dependencies: [frontend/package.json](file://frontend/package.json)

**Section sources**
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [frontend/types/index.ts](file://frontend/types/index.ts)
- [frontend/package.json](file://frontend/package.json)

### Test Data Management
- Backend:
  - Use fixtures to seed minimal datasets required for tests.
  - Prefer transactional rollback or separate test databases to avoid cross-test contamination.
- Frontend:
  - Use test doubles for API responses and environment variables.
  - Keep fixtures small and deterministic.

[No sources needed since this section provides general guidance]

### Continuous Integration Practices
- Backend:
  - Install dev dependencies and run pytest with asyncio auto mode.
  - Optionally run linting tools (ruff) and type checking if added later.
- Frontend:
  - Install dependencies and run build/lint scripts defined in package.json.
  - Add a test runner (e.g., Jest/Vitest) once tests are implemented.

References:
- Backend pytest config and dev deps: [backend/pyproject.toml](file://backend/pyproject.toml), [backend/requirements-dev.txt](file://backend/requirements-dev.txt)
- Frontend scripts: [frontend/package.json](file://frontend/package.json)

**Section sources**
- [backend/pyproject.toml](file://backend/pyproject.toml)
- [backend/requirements-dev.txt](file://backend/requirements-dev.txt)
- [frontend/package.json](file://frontend/package.json)

### Guidelines for Writing Effective Tests
- Backend:
  - Keep tests focused on one behavior per test case.
  - Assert both status codes and payload shapes.
  - Mock external dependencies (FAISS, network calls) to isolate unit tests.
- Frontend:
  - Render components in isolation and assert visible text and aria attributes.
  - Mock fetch or API clients for predictable responses.
  - Simulate user interactions and verify state updates.

[No sources needed since this section provides general guidance]

### Mocking External Dependencies
- FAISS:
  - Create a stub class or module that mimics FAISS index methods used by your service layer.
  - Inject mocks via dependency injection or patching.
- Database:
  - Override settings.database_url to a test database.
  - Use SQLAlchemy’s async session in tests to insert and rollback data.

References:
- Settings for database URL and FAISS index dir: [backend/app/core/config.py](file://backend/app/core/config.py)
- Engine and session creation: [backend/app/core/database.py](file://backend/app/core/database.py)

**Section sources**
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)

### Maintaining Test Coverage
- Backend:
  - Use pytest-cov to measure coverage; target core modules like api, core, and services.
  - Exclude third-party code and generated files.
- Frontend:
  - Once a test runner is added, configure coverage thresholds for critical components and utilities.

[No sources needed since this section provides general guidance]

### Performance Testing Considerations
- ML operations (FAISS):
  - Benchmark index construction and query latency with realistic dataset sizes.
  - Profile memory usage and consider batching strategies.
- Database queries:
  - Measure query times under load; add indexes where necessary.
  - Use connection pooling parameters and monitor pool utilization.

[No sources needed since this section provides general guidance]

### Example Test Scenarios
- Audio processing workflow:
  - Validate preprocessing steps with synthetic audio inputs.
  - Assert embeddings match expected dimensions and ranges.
- Speaker recognition workflow:
  - Mock FAISS index to return known nearest neighbors.
  - Verify confidence thresholds and result formatting.

[No sources needed since this section provides general guidance]

## Dependency Analysis
The following diagram shows key runtime dependencies between backend components and how tests interact with them.

```mermaid
graph LR
T["TestClient<br/>tests/test_health.py"] --> M["FastAPI App<br/>app/main.py"]
M --> R["Health Router<br/>app/api/health.py"]
R --> D["SQLAlchemy Engine<br/>app/core/database.py"]
M --> C["Settings<br/>app/core/config.py"]
```

**Diagram sources**
- [backend/tests/test_health.py](file://backend/tests/test_health.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)

**Section sources**
- [backend/tests/test_health.py](file://backend/tests/test_health.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)

## Performance Considerations
- Backend:
  - Ensure database connections are reused efficiently via async sessions.
  - Avoid blocking I/O in request handlers; offload heavy tasks to workers if needed.
- Frontend:
  - Minimize re-renders and keep server-side fetches efficient.
  - Cache responses where appropriate to reduce backend load.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Health endpoint returns database error:
  - Verify database URL in settings and ensure the database is reachable.
  - Check engine connection parameters and pool settings.
- Frontend cannot reach backend:
  - Confirm INTERNAL_API_URL or default localhost:8000 is correct.
  - Ensure CORS allows the frontend origin.

References:
- Health endpoint error handling: [backend/app/api/health.py](file://backend/app/api/health.py)
- CORS configuration: [backend/app/main.py](file://backend/app/main.py)
- Settings for CORS and database URL: [backend/app/core/config.py](file://backend/app/core/config.py)
- Frontend API client error path: [frontend/lib/api.ts](file://frontend/lib/api.ts)

**Section sources**
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)

## Conclusion
This testing strategy outlines a robust approach for validating both backend and frontend functionality in SawtQari. By leveraging pytest for backend unit and integration tests, adopting React Testing Library for frontend component and interaction tests, and establishing clear patterns for mocking and data management, the project can maintain high reliability and performance. Continuous integration and performance testing further ensure stability under real-world conditions.

## Appendices

### Backend Test Setup Checklist
- Install dev dependencies: [backend/requirements-dev.txt](file://backend/requirements-dev.txt)
- Configure pytest asyncio mode: [backend/pyproject.toml](file://backend/pyproject.toml)
- Use TestClient for endpoint tests: [backend/tests/test_health.py](file://backend/tests/test_health.py)

**Section sources**
- [backend/requirements-dev.txt](file://backend/requirements-dev.txt)
- [backend/pyproject.toml](file://backend/pyproject.toml)
- [backend/tests/test_health.py](file://backend/tests/test_health.py)

### Frontend Test Setup Checklist
- Add a test runner (Jest/Vitest) and React Testing Library.
- Mock fetch or API client for server-side functions.
- Set up environment variables for API URLs.

**Section sources**
- [frontend/package.json](file://frontend/package.json)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)