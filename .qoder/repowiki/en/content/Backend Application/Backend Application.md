# Backend Application

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/core/config.py)
- [database.py](file://backend/app/core/database.py)
- [health.py](file://backend/app/api/health.py)
- [__init__.py (models)](file://backend/app/models/__init__.py)
- [app_config.py](file://backend/app/models/app_config.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [qari.py](file://backend/app/models/qari.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [env.py](file://backend/alembic/env.py)
- [test_health.py](file://backend/tests/test_health.py)
- [pyproject.toml](file://backend/pyproject.toml)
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
This document provides comprehensive documentation for the SawtQari backend application built with FastAPI. It covers application initialization, middleware configuration (including CORS), route organization, environment-based settings with Pydantic validation, the database layer using SQLAlchemy ORM (async engine, session management, and connection pooling), health check endpoints, error handling patterns, logging strategies, performance optimization techniques, examples for creating new endpoints and integrating external services, security considerations, authentication patterns, and API versioning strategies.

## Project Structure
The backend is organized into clear layers:
- Application entrypoint and middleware setup
- Configuration via Pydantic Settings
- Database layer with async SQLAlchemy engine and session factory
- API routers for endpoints
- SQLAlchemy models representing domain entities
- Alembic configuration for migrations
- Tests for critical endpoints

```mermaid
graph TB
A["FastAPI App<br/>main.py"] --> B["CORS Middleware<br/>main.py"]
A --> C["Health Router<br/>api/health.py"]
A --> D["Settings (Pydantic)<br/>core/config.py"]
A --> E["DB Engine & Session<br/>core/database.py"]
E --> F["SQLAlchemy Models<br/>models/*"]
G["Alembic Env<br/>alembic/env.py"] --> E
H["Tests<br/>tests/test_health.py"] --> A
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [pyproject.toml:1-20](file://backend/pyproject.toml#L1-L20)

## Core Components
- Application initialization and routing:
  - FastAPI app instance creation with title from settings
  - CORS middleware configured from settings
  - Health router included under both /api and root for Docker probes
- Configuration management:
  - Single source of truth via Pydantic BaseSettings
  - Environment file support (.env) and extra fields ignored
  - Configurable values include app name, database URL, CORS origins, FAISS index directory
- Database layer:
  - Async SQLAlchemy engine with pool_pre_ping enabled
  - Async session factory with expire_on_commit disabled
  - Declarative base class for all models
  - Dependency function to yield a per-request AsyncSession
- Health endpoint:
  - Liveness probe that also checks database connectivity
  - Returns status ok/error without leaking stack traces

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

## Architecture Overview
The system follows a layered architecture:
- Presentation layer: FastAPI routes exposing REST endpoints
- Service layer: Business logic (to be implemented in services/)
- Data access layer: SQLAlchemy ORM with async engine and sessions
- Configuration: Pydantic Settings loaded from environment variables and .env
- Migrations: Alembic driven by env.py reading DATABASE_URL from environment

```mermaid
graph TB
subgraph "API Layer"
R1["Health Router<br/>/api/health, /health"]
end
subgraph "Core"
CFG["Settings<br/>core/config.py"]
DB["Engine & Session<br/>core/database.py"]
end
subgraph "Data Layer"
M1["Models<br/>models/*"]
end
subgraph "Migrations"
AL["Alembic Env<br/>alembic/env.py"]
end
R1 --> DB
DB --> M1
CFG --> DB
AL --> DB
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)

## Detailed Component Analysis

### Application Initialization and Middleware
- The FastAPI app is created with a title sourced from settings
- CORS middleware is added with allow_origins from settings, credentials allowed, and wildcard methods/headers
- Health router is mounted under both /api and root paths for convenience and Docker healthchecks

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant CORS as "CORS Middleware"
participant Router as "Health Router"
participant DB as "Database Engine"
Client->>App : GET /health or GET /api/health
App->>CORS : Validate origin and headers
CORS-->>App : Allow request
App->>Router : Dispatch to health()
Router->>DB : Execute SELECT 1
DB-->>Router : Success or Exception
Router-->>Client : {status, database}
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

### Configuration Management with Pydantic Settings
- Settings class defines typed fields with defaults
- model_config loads from .env and ignores extra keys
- Fields include app_name, database_url, cors_origins, faiss_index_dir
- A singleton settings instance is exposed for import across modules

```mermaid
flowchart TD
Start(["Import Settings"]) --> LoadEnv["Load .env and OS env"]
LoadEnv --> Validate["Validate types and defaults"]
Validate --> Export["Expose 'settings' singleton"]
Export --> UseInApp["Use in main.py and database.py"]
```

**Diagram sources**
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)

**Section sources**
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)

### Database Layer: SQLAlchemy ORM Setup and Session Management
- Async engine created with pool_pre_ping enabled for robust connections
- Async session factory configured with expire_on_commit=False to avoid lazy reloads
- Declarative Base defined for model registration
- get_db dependency yields an AsyncSession per request, ensuring proper lifecycle

```mermaid
classDiagram
class Engine {
+create_async_engine(url, echo, pool_pre_ping)
}
class SessionFactory {
+async_sessionmaker(engine, class_, expire_on_commit)
}
class Base {
<<DeclarativeBase>>
}
class GetDB {
+get_db() AsyncIterator[AsyncSession]
}
Engine --> SessionFactory : "creates"
Base <|-- Models : "inherits"
GetDB --> SessionFactory : "uses"
```

**Diagram sources**
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

**Section sources**
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

### Health Check Endpoint
- Provides liveness probe and database connectivity check
- Uses raw SQL text("SELECT 1") against the engine
- Catches exceptions to ensure probe always returns a response
- Returns a JSON object with status and database field indicating connectivity

```mermaid
flowchart TD
Entry(["GET /health or /api/health"]) --> TryConnect["Try connect and execute SELECT 1"]
TryConnect --> Connected{"Connection OK?"}
Connected --> |Yes| ReturnOK["Return {status: ok, database: ok}"]
Connected --> |No| ReturnError["Return {status: ok, database: error}"]
```

**Diagram sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

### Models and Relationships
- AppConfig: key-value store for runtime-configurable settings
- Qari: entity for qari metadata
- Dataset and DatasetSegment: dataset upload pipeline entities with relationships
- Embedding: metadata for vector embeddings stored in FAISS
- RecognitionHistory: records recognition results and top candidates
- UploadLog: audit trail for upload pipeline steps

```mermaid
erDiagram
APP_CONFIG {
string key PK
text value
timestamp updated_at
}
QARI {
uuid id PK
string name
string name_arabic
string country
string category
string photo_url
timestamp created_at
timestamp updated_at
}
DATASET {
uuid id PK
uuid qari_id FK
string name
enum status
int segment_count
timestamp uploaded_at
timestamp processed_at
text failure_reason
}
DATASET_SEGMENT {
uuid id PK
uuid dataset_id FK
float duration_seconds
int order_index
}
EMBEDDING {
uuid id PK
uuid segment_id FK
uuid qari_id FK
string model_version
bigint faiss_id UK
boolean is_active
timestamp created_at
}
RECOGNITION_HISTORY {
uuid id PK
enum mode
text input_reference
uuid result_qari_id FK
float confidence
jsonb top5_json
string model_version
timestamp created_at
}
UPLOAD_LOG {
uuid id PK
uuid dataset_id FK
string step
enum status
text message
timestamp logged_at
}
QARI ||--o{ DATASET : "has many"
DATASET ||--o{ DATASET_SEGMENT : "contains"
DATASET_SEGMENT ||--o{ EMBEDDING : "produces"
DATASET ||--o{ UPLOAD_LOG : "logs"
```

**Diagram sources**
- [app_config.py:1-23](file://backend/app/models/app_config.py#L1-L23)
- [qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)

**Section sources**
- [__init__.py (models):1-21](file://backend/app/models/__init__.py#L1-L21)
- [app_config.py:1-23](file://backend/app/models/app_config.py#L1-L23)
- [qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)

### Alembic Migration Configuration
- Reads DATABASE_URL from environment and sets sqlalchemy.url
- Imports models to register them in metadata
- Supports offline and online migration modes
- Uses NullPool for async migrations

```mermaid
flowchart TD
Start(["Alembic Run"]) --> ReadEnv["Read DATABASE_URL"]
ReadEnv --> SetConfig["Set sqlalchemy.url"]
SetConfig --> ImportModels["Import models to register metadata"]
ImportModels --> Mode{"Offline or Online?"}
Mode --> |Offline| Offline["Configure literal binds and run_migrations_offline"]
Mode --> |Online| Online["Create async engine and run_async_migrations"]
Offline --> End(["Done"])
Online --> End
```

**Diagram sources**
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)

**Section sources**
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)

### Testing Health Endpoints
- Test client verifies /health and /api/health return expected status codes and bodies
- Ensures database field is either ok or error

```mermaid
sequenceDiagram
participant Test as "TestClient"
participant App as "FastAPI App"
participant Router as "Health Router"
Test->>App : GET /health
App-->>Test : 200 OK with body
Test->>App : GET /api/health
App-->>Test : 200 OK with body
```

**Diagram sources**
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

**Section sources**
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)

## Dependency Analysis
- main.py depends on:
  - FastAPI and CORSMiddleware
  - health router
  - settings from config
- core/database.py depends on:
  - SQLAlchemy async components
  - settings from config
- alembic/env.py depends on:
  - SQLAlchemy async engine creation
  - models package to register metadata
- tests depend on:
  - FastAPI TestClient
  - app instance from main.py

```mermaid
graph LR
Main["main.py"] --> Health["api/health.py"]
Main --> Config["core/config.py"]
Main --> DB["core/database.py"]
DB --> Config
Alembic["alembic/env.py"] --> DB
Alembic --> Models["models/__init__.py"]
Tests["tests/test_health.py"] --> Main
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [__init__.py (models):1-21](file://backend/app/models/__init__.py#L1-L21)
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [__init__.py (models):1-21](file://backend/app/models/__init__.py#L1-L21)
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)

## Performance Considerations
- Connection pooling:
  - pool_pre_ping ensures stale connections are detected and refreshed
  - Consider tuning pool size and max overflow based on workload
- Async I/O:
  - All DB operations use async engine and sessions to avoid blocking
- Query efficiency:
  - Denormalized embedding metadata reduces joins for fast voting queries
- Model loading:
  - Importing models package registers metadata once at startup
- Logging:
  - Keep echo=False in production to reduce noise; enable structured logging if needed

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health endpoint always responds even if DB is down; check database field for error state
- Ensure DATABASE_URL is correctly set in environment or .env
- Verify CORS origins match frontend origin to avoid preflight failures
- For migration issues, confirm alembic.env reads DATABASE_URL and models are imported
- Use test suite to validate endpoints behavior locally

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [test_health.py:1-20](file://backend/tests/test_health.py#L1-L20)

## Conclusion
The SawtQari backend is structured around FastAPI with clear separation of concerns: configuration via Pydantic Settings, async SQLAlchemy ORM for data access, and modular routers for endpoints. The health endpoint provides robust liveness and DB connectivity checks. Alembic supports schema evolution. Future enhancements should include service-layer business logic, authentication, rate limiting, structured logging, and comprehensive testing.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Creating New Endpoints
- Create a new router module under app/api/
- Define endpoints with appropriate HTTP methods and response schemas
- Include the router in main.py under a versioned prefix (e.g., /api/v1)
- Use dependencies like get_db for database access

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)

### Implementing Business Logic
- Place reusable logic in app/services/
- Inject dependencies such as database sessions and external clients
- Keep endpoints thin and delegate to services

[No sources needed since this section provides general guidance]

### Integrating External Services
- Add configuration for external endpoints in settings
- Use HTTP clients (e.g., httpx) with retry and timeout policies
- Handle errors gracefully and log relevant context

[No sources needed since this section provides general guidance]

### Security Considerations
- Validate and sanitize inputs using Pydantic schemas
- Restrict CORS origins to trusted domains
- Implement authentication and authorization before accessing protected routes
- Use HTTPS in production and secure secrets via environment variables

[No sources needed since this section provides general guidance]

### Authentication Patterns
- Consider JWT-based authentication for stateless APIs
- Implement middleware to verify tokens and inject user context
- Protect sensitive endpoints with role-based access control

[No sources needed since this section provides general guidance]

### API Versioning Strategies
- Prefix routes with version (e.g., /api/v1)
- Maintain backward compatibility where possible
- Deprecate old versions gradually with clear migration paths

[No sources needed since this section provides general guidance]