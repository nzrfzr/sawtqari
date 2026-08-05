# API Reference

<cite>
**Referenced Files in This Document**
- [api.md](file://api.md)
- [main.py](file://backend/app/main.py)
- [health.py](file://backend/app/api/health.py)
- [config.py](file://backend/app/core/config.py)
- [database.py](file://backend/app/core/database.py)
- [qari.py](file://backend/app/models/qari.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [app_config.py](file://backend/app/models/app_config.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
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
This document provides a comprehensive REST API reference for SawtQari, covering health checks, Qari management, dataset processing, recognition services, history, dashboard, and configuration. It specifies HTTP methods, URL patterns, request/response schemas, authentication approach, error conventions, pagination, versioning, rate limiting guidance, client implementation tips, security considerations, input validation, output sanitization, and migration/backwards compatibility notes.

Base URL (development): http://localhost:8000/api
Format: JSON; timestamps are ISO 8601.

**Section sources**
- [api.md:1-5](file://api.md#L1-L5)
- [main.py:1-21](file://backend/app/main.py#L1-L21)

## Project Structure
The backend is a FastAPI application with modular routers and SQLAlchemy models. The health endpoint is exposed under both /api/health and /health for Docker probes. Configuration is centralized via environment-driven settings.

```mermaid
graph TB
A["FastAPI App<br/>main.py"] --> B["Health Router<br/>/api/health + /health"]
A --> C["Config Settings<br/>settings object"]
A --> D["Database Engine<br/>async engine/session"]
B --> E["DB Liveness Check<br/>SELECT 1"]
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

## Core Components
- Health: liveness probe and database connectivity check.
- Qari: CRUD operations with search and pagination.
- Dataset: upload, async processing, status polling, logs, deletion.
- Recognition: microphone and YouTube-based speaker recognition with async job handling.
- History: query recognition results with filters and pagination.
- Dashboard: summary metrics.
- Config: read/write runtime-configurable keys.

**Section sources**
- [api.md:1-159](file://api.md#L1-L159)

## Architecture Overview
High-level flow: clients call FastAPI endpoints; business logic interacts with PostgreSQL for metadata and FAISS for vector similarity. Asynchronous jobs handle long-running tasks like YouTube downloads and audio processing.

```mermaid
graph TB
Client["Client"] --> API["FastAPI Endpoints"]
API --> DB["PostgreSQL"]
API --> FAISS["FAISS Index (per model_version)"]
API --> Jobs["Async Workers/Jobs"]
Jobs --> DB
Jobs --> FAISS
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

## Detailed Component Analysis

### Health
- GET /health
  - Purpose: Liveness probe and database connectivity check.
  - Response: { "status": "ok", "database": "ok" | "error" }
  - Notes: Always returns 200; errors are logged server-side without leaking stack traces.

Example response
{
  "status": "ok",
  "database": "ok"
}

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [main.py:17-21](file://backend/app/main.py#L17-L21)

### Qari Management
- GET /qari
  - Query params: search, category, country, page, page_size
  - Response: { items: [...], total, page, page_size }
  - Each item includes id, name, name_arabic, country, category, photo_url.

- POST /qari
  - Request body: { name, name_arabic, country, category, photo_url }
  - Response: 201 Created with full qari object including id.

- GET /qari/{id}
  - Returns qari detail plus summary counts for datasets and embeddings.

- PUT /qari/{id}
  - Partial update allowed for any subset of fields.

- DELETE /qari/{id}
  - Cascading delete removes related datasets and embeddings.
  - Warning: destructive and irreversible; frontend should confirm before calling.

Notes
- Pagination uses page and page_size.
- Search supports filtering by text and category/country.

**Section sources**
- [api.md:13-38](file://api.md#L13-L38)
- [qari.py:1-34](file://backend/app/models/qari.py#L1-L34)

### Dataset Processing
- GET /qari/{qari_id}/datasets
  - Response: { items: [{ id, name, status, segment_count, uploaded_at }] }

- POST /qari/{qari_id}/datasets
  - Content-Type: multipart/form-data
  - Fields: file (audio), name (string)
  - Response: 202 Accepted { id, status: "pending" }
  - Processing is asynchronous; poll status via the next endpoint.

- GET /datasets/{id}
  - Response: { id, qari_id, name, status, segment_count, uploaded_at, processed_at, failure_reason }
  - Status values: pending, processing, done, failed.

- DELETE /datasets/{id}
  - Performs soft-delete on embeddings and removes IDs from FAISS index.
  - Response: 204 No Content.

- GET /datasets/{id}/logs
  - Returns upload_log entries for debugging preprocessing steps.

Notes
- Segment count reflects VAD segmentation results.
- Failure reason is populated when status=failed.

**Section sources**
- [api.md:41-66](file://api.md#L41-L66)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)

### Recognition Services
- POST /recognition/microphone
  - Content-Type: multipart/form-data
  - Field: audio (blob, recommended duration 15–20 seconds)
  - Response: 200 OK with result and top-5 candidates.
  - If confidence < threshold (default 85%), result.qari_id is null; UI should show “Voice not found” message (not an HTTP error).

- POST /recognition/youtube
  - Request body: { url }
  - Response: 202 Accepted { job_id, status: "downloading" }
  - Long-running download/processing handled asynchronously.

- GET /recognition/youtube/{job_id}
  - Polling endpoint for job status.
  - Response: { job_id, status, progress_stage }
  - Final status "done" returns the same body as /recognition/microphone.

Response schema highlights
- result: { qari_id, name, category, confidence, confidence_label }
- top5: array of { rank, qari_id, name, score, matched_segments }
- model_version: string
- history_id: uuid

Notes
- Confidence thresholds and active model version are configurable via /config.

**Section sources**
- [api.md:69-104](file://api.md#L69-L104)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)

### History
- GET /recognition/history
  - Query params: mode, date_from, date_to, page, page_size
  - Response: { items: [{ id, mode, result_name, confidence, created_at }], total }

Notes
- Supports filtering by mode and date range.
- Pagination via page and page_size.

**Section sources**
- [api.md:107-114](file://api.md#L107-L114)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)

### Dashboard
- GET /dashboard/summary
  - Response: { total_qari, total_dataset, total_embedding, total_recognition, datasets_processing }

Notes
- Aggregates key metrics for monitoring and overview.

**Section sources**
- [api.md:117-128](file://api.md#L117-L128)

### Configuration
- GET /config
  - Response: { confidence_threshold_high, confidence_threshold_medium, active_model_version, youtube_sampling_duration_seconds }

- PUT /config
  - Update one or more keys defined in app_config table.
  - Used to calibrate thresholds and model version without redeploying.

Notes
- Keys map to runtime behavior such as confidence labeling and YouTube sampling duration.

**Section sources**
- [api.md:132-146](file://api.md#L132-L146)
- [app_config.py:1-23](file://backend/app/models/app_config.py#L1-L23)

### Error Conventions
- Format: { error: { code, message } }
- Common codes: DATASET_TOO_SHORT and others defined consistently in backend.
- Status codes:
  - 400: Input validation failure (including dataset quality checks)
  - 404: Resource not found
  - 422: Invalid request format
  - 500: Unexpected error (do not leak stack traces; log server-side)

**Section sources**
- [api.md:149-159](file://api.md#L149-L159)

## Dependency Analysis
The API depends on PostgreSQL for metadata and FAISS for vector similarity. Models define relationships and constraints that drive data integrity and cascade behaviors.

```mermaid
erDiagram
QARI ||--o{ DATASET : "has many"
DATASET ||--o{ DATASET_SEGMENT : "has many"
DATASET_SEGMENT ||--o{ EMBEDDING : "has many"
QARI ||--o{ RECOGNITION_HISTORY : "has many"
DATASET ||--o{ UPLOAD_LOG : "has many"
```

**Diagram sources**
- [qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)
- [database.md:79-84](file://database.md#L79-L84)

**Section sources**
- [database.md:1-110](file://database.md#L1-L110)

## Performance Considerations
- FAISS indexing strategy:
  - Use IndexFlatIP with IndexIDMap for personal-scale datasets.
  - Maintain separate index files per model_version to ensure backward compatibility during transitions.
- Memory loading:
  - Load full index into memory at startup due to small scale.
- Rebuild maintenance:
  - Periodic rebuilds reconcile PostgreSQL and FAISS state.
- Asynchronous processing:
  - Offload long-running tasks (YouTube download, audio processing) to workers; use polling endpoints.

**Section sources**
- [database.md:88-105](file://database.md#L88-L105)

## Troubleshooting Guide
- Health check failures:
  - Database connection issues will set database status to "error" while still returning 200.
- Dataset processing:
  - Inspect /datasets/{id}/logs to trace pipeline steps (convert, vad, embedding, save_faiss).
  - Check failure_reason when status=failed.
- Recognition results:
  - If confidence below threshold, result.qari_id is null; verify thresholds via /config.
- FAISS consistency:
  - Ensure embeddings are marked inactive and removed from FAISS upon dataset deletion.

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)
- [database.md:96-101](file://database.md#L96-L101)

## Conclusion
SawtQari’s API provides robust endpoints for managing Qaris, processing audio datasets, performing speaker recognition, and maintaining operational insights through history and dashboard endpoints. Configuration is dynamic, enabling calibration without redeployment. Adhering to the documented error conventions, pagination patterns, and security best practices ensures reliable integration.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Authentication and Security
- Authentication: Not specified in current endpoints; consider adding token-based auth (e.g., JWT) for protected routes.
- CORS: Configured via settings.cors_origins; restrict origins in production.
- Input validation: Enforce content types and field constraints; return 422 for invalid formats.
- Output sanitization: Avoid leaking internal details; standardize error responses.

**Section sources**
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [main.py:9-15](file://backend/app/main.py#L9-L15)
- [api.md:149-159](file://api.md#L149-L159)

### Rate Limiting and Versioning
- Rate limiting: Not implemented; consider middleware or gateway-level throttling for production.
- Versioning: Base URL remains /api; consider prefixing endpoints with /v1 when introducing breaking changes.

[No sources needed since this section provides general guidance]

### Migration and Backwards Compatibility
- Schema migrations: Use Alembic for all schema changes.
- FAISS index versioning: Keep separate index files per model_version; avoid overwriting existing indexes during transitions.
- Soft deletes: Mark embeddings inactive rather than hard-deleting to maintain index stability.

**Section sources**
- [database.md:108-110](file://database.md#L108-L110)
- [database.md:88-105](file://database.md#L88-L105)

### Client Implementation Guidelines
- Use multipart/form-data for uploads; validate audio length client-side.
- Implement polling for async jobs (/recognition/youtube/{job_id}) with exponential backoff.
- Handle confidence thresholds gracefully; treat low-confidence matches as non-matches in UI.
- Respect pagination parameters (page, page_size) and total counts.

[No sources needed since this section provides general guidance]

### Example Workflows

#### Upload Audio and Process Dataset
```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant DB as "PostgreSQL"
participant Worker as "Worker"
participant FAISS as "FAISS"
Client->>API : POST /qari/{qari_id}/datasets (multipart)
API->>DB : Create dataset record (status=pending)
API-->>Client : 202 { id, status }
Worker->>DB : Read dataset
Worker->>Worker : Convert/VAD/Embedding
Worker->>FAISS : Add vectors with IDs
Worker->>DB : Update status=done, segment_count
Client->>API : GET /datasets/{id}
API-->>Client : { status, segment_count, ... }
```

**Diagram sources**
- [api.md:41-66](file://api.md#L41-L66)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [database.md:88-105](file://database.md#L88-L105)

#### Perform Speaker Recognition (Microphone)
```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant DB as "PostgreSQL"
participant FAISS as "FAISS"
Client->>API : POST /recognition/microphone (multipart audio)
API->>FAISS : Search top-k vectors
FAISS-->>API : faiss_ids + scores
API->>DB : Resolve qari details
API-->>Client : { result, top5, model_version, history_id }
```

**Diagram sources**
- [api.md:69-89](file://api.md#L69-L89)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)
- [database.md:88-105](file://database.md#L88-L105)

#### YouTube Recognition Job
```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Worker as "Worker"
participant DB as "PostgreSQL"
participant FAISS as "FAISS"
Client->>API : POST /recognition/youtube { url }
API->>DB : Create job record (status=downloading)
API-->>Client : 202 { job_id, status }
Worker->>Worker : Download audio
Worker->>Worker : Process segments
Worker->>FAISS : Generate embedding
Worker->>DB : Update status=done
Client->>API : GET /recognition/youtube/{job_id}
API-->>Client : { status, progress_stage } or final result if done
```

**Diagram sources**
- [api.md:92-104](file://api.md#L92-L104)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)