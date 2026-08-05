# System Architecture

<cite>
**Referenced Files in This Document**
- [architecture.md](file://architecture.md)
- [docker-compose.yml](file://docker-compose.yml)
- [api.md](file://api.md)
- [database.md](file://database.md)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/app/models/__init__.py](file://backend/app/models/__init__.py)
- [backend/app/models/qari.py](file://backend/app/models/qari.py)
- [backend/app/models/dataset.py](file://backend/app/models/dataset.py)
- [backend/app/models/embedding.py](file://backend/app/models/embedding.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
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

## Introduction
SawtQari is a modular monolithic system for Quran reciter (qari) speaker recognition. It combines a Next.js frontend, a FastAPI backend, and an ML layer that uses SpeechBrain ECAPA-TDNN to generate speaker embeddings. Data persistence is handled by PostgreSQL, while FAISS provides fast vector similarity search. The system is designed for personal use on a single machine via Docker Compose, with clear separation between UI, API, async workers, and ML operations.

## Project Structure
The repository is organized into three main layers:
- Frontend (Next.js): UI, client-side state, and server-side fetch calls to the backend.
- Backend (FastAPI): REST endpoints, validation, orchestration of services and workers, and database access.
- ML Layer: Isolated embedding model interface used by backend services.

```mermaid
graph TB
subgraph "Frontend"
FE["Next.js App<br/>page.tsx, api.ts"]
end
subgraph "Backend"
BE["FastAPI App<br/>main.py, health.py"]
CFG["Config<br/>config.py"]
DBM["DB Access<br/>database.py"]
MODELS["Models<br/>models/*"]
end
subgraph "Data & ML"
PG["PostgreSQL"]
FAISS["FAISS Index"]
ML["ML Layer<br/>ECAPA-TDNN wrapper"]
end
FE --> |REST /api| BE
BE --> DBM
DBM --> PG
BE --> FAISS
BE --> ML
```

**Diagram sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

**Section sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Core Components
- Frontend (Next.js): Provides dashboard, qari CRUD, dataset upload, microphone recording, and recognition results display. No critical state persisted on the client; all source-of-truth lives in the backend.
- FastAPI (API layer): Thin route handlers delegating business logic to services and async tasks to workers. Input validation via Pydantic. Exposes REST endpoints documented in api.md.
- Dataset Worker: Background pipeline for dataset uploads (convert, normalize, quality checks, VAD segmentation, embedding generation, FAISS indexing, metadata persistence).
- Recognition Service: Processes microphone or YouTube audio, generates embeddings per segment, queries FAISS, performs voting, and returns top candidates plus confidence.
- ML Layer: Encapsulates SpeechBrain ECAPA-TDNN with a simple embed() interface, isolating model details from the rest of the system.
- FAISS + PostgreSQL: PostgreSQL stores metadata (qari, datasets, segments, history, config), while FAISS stores vectors per active model version for fast similarity search.

**Section sources**
- [architecture.md:35-150](file://architecture.md#L35-L150)
- [api.md:1-159](file://api.md#L1-L159)
- [database.md:1-110](file://database.md#L1-L110)

## Architecture Overview
The system follows a modular monolith pattern orchestrated via Docker Compose. The frontend communicates with the backend over REST. The backend orchestrates ML operations and database access, while worker processes handle long-running tasks asynchronously.

```mermaid
sequenceDiagram
participant FE as "Frontend (Next.js)"
participant BE as "FastAPI (API)"
participant W as "Worker (Async)"
participant ML as "ML Layer"
participant FAI as "FAISS"
participant DB as "PostgreSQL"
FE->>BE : POST /datasets (multipart audio)
BE-->>FE : 202 Accepted {id,status="pending"}
W->>W : Convert, Normalize, Validate
W->>W : VAD Segmentation
W->>ML : embed(audio_segment)
ML-->>W : embedding vector
W->>FAI : add_with_ids(vector, faiss_id)
W->>DB : persist segments + embeddings metadata
W-->>FE : Status updates (polling)
FE->>BE : POST /recognition/microphone (audio blob)
BE->>ML : embed(input_segments)
ML-->>BE : embeddings
BE->>FAI : search(query_vector, k=5)
FAI-->>BE : top-k ids + scores
BE->>DB : resolve qari details
BE-->>FE : result + top5 + confidence
```

**Diagram sources**
- [api.md:41-118](file://api.md#L41-L118)
- [architecture.md:71-118](file://architecture.md#L71-L118)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)

## Detailed Component Analysis

### FastAPI Application and Health Endpoint
- The FastAPI app registers CORS middleware and includes routers under /api. A dedicated health endpoint verifies liveness and database connectivity.
- Configuration is centralized via pydantic-settings, including database URL, CORS origins, and FAISS index directory.

```mermaid
classDiagram
class FastAPIApp {
+title : string
+version : string
+add_middleware(CORS)
+include_router(router, prefix="/api")
}
class HealthRouter {
+get("/health") dict
}
class Settings {
+app_name : string
+database_url : string
+cors_origins : string[]
+faiss_index_dir : string
}
class DatabaseModule {
+engine
+SessionLocal
+Base
+get_db() AsyncIterator
}
FastAPIApp --> HealthRouter : "includes"
FastAPIApp --> Settings : "uses"
HealthRouter --> DatabaseModule : "checks DB"
```

**Diagram sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

**Section sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

### Data Models and Relationships
Core entities include Qari, Dataset, DatasetSegment, Embedding, RecognitionHistory, UploadLog, and AppConfig. Relationships ensure cascade deletes and denormalization for performance where needed.

```mermaid
erDiagram
QARI {
uuid id PK
varchar name
varchar name_arabic
varchar country
varchar category
text photo_url
timestamptz created_at
timestamptz updated_at
}
DATASET {
uuid id PK
uuid qari_id FK
varchar name
enum status
int segment_count
timestamptz uploaded_at
timestamptz processed_at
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
varchar model_version
bigint faiss_id
boolean is_active
timestamptz created_at
}
RECOGNITION_HISTORY {
uuid id PK
enum mode
text input_reference
uuid result_qari_id
float confidence
jsonb top5_json
varchar model_version
timestamptz created_at
}
UPLOAD_LOG {
uuid id PK
uuid dataset_id FK
varchar step
enum status
text message
timestamptz logged_at
}
APP_CONFIG {
varchar key PK
text value
timestamptz updated_at
}
QARI ||--o{ DATASET : "has many"
DATASET ||--o{ DATASET_SEGMENT : "has many"
DATASET_SEGMENT ||--o{ EMBEDDING : "produces"
QARI ||--o{ RECOGNITION_HISTORY : "results"
DATASET ||--o{ UPLOAD_LOG : "logs"
```

**Diagram sources**
- [backend/app/models/qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [backend/app/models/dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [backend/app/models/embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [database.md:1-110](file://database.md#L1-L110)

**Section sources**
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)
- [backend/app/models/qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [backend/app/models/dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [backend/app/models/embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [database.md:1-110](file://database.md#L1-L110)

### Frontend Integration and Health Check Flow
The frontend uses a server-side fetch helper to call the backend health endpoint during server rendering, displaying connection status for both API and database.

```mermaid
sequenceDiagram
participant FE as "Next.js page.tsx"
participant API as "lib/api.ts getHealth()"
participant BE as "FastAPI /api/health"
participant DB as "PostgreSQL"
FE->>API : getHealth()
API->>BE : GET /api/health
BE->>DB : SELECT 1
DB-->>BE : OK
BE-->>API : {status : "ok", database : "ok"}
API-->>FE : HealthResponse
FE->>FE : Render status cards
```

**Diagram sources**
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)

**Section sources**
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)

### Dataset Upload Pipeline (Worker)
The worker executes a multi-step pipeline for dataset processing, ensuring robustness and traceability.

```mermaid
flowchart TD
Start(["Start Upload Job"]) --> CreateRecord["Create dataset record<br/>status=pending"]
CreateRecord --> Convert["Convert to WAV"]
Convert --> Normalize["Normalize audio"]
Normalize --> QualityCheck{"Quality valid?<br/>duration/silence/duplicates"}
QualityCheck --> |No| Fail["Set status=failed<br/>log failure_reason"]
QualityCheck --> |Yes| VAD["VAD segmentation"]
VAD --> EmbedGen["Generate embeddings per segment"]
EmbedGen --> SaveFAISS["Save embeddings to FAISS<br/>per model_version"]
SaveFAISS --> PersistMeta["Persist segments + embeddings metadata"]
PersistMeta --> Cleanup["Delete raw audio files"]
Cleanup --> Done["Update status=done"]
Fail --> End(["End"])
Done --> End
```

**Diagram sources**
- [architecture.md:71-118](file://architecture.md#L71-L118)
- [api.md:41-66](file://api.md#L41-L66)
- [database.md:88-105](file://database.md#L88-L105)

**Section sources**
- [architecture.md:71-118](file://architecture.md#L71-L118)
- [api.md:41-66](file://api.md#L41-L66)
- [database.md:88-105](file://database.md#L88-L105)

### Recognition Flows (Microphone and YouTube)
Recognition supports two modes: real-time microphone input and asynchronous YouTube processing.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant BE as "FastAPI"
participant ML as "ML Layer"
participant FAI as "FAISS"
participant DB as "PostgreSQL"
Note over FE,BE : Microphone Mode
FE->>BE : POST /recognition/microphone (audio blob)
BE->>ML : embed(input_segments)
ML-->>BE : embeddings
BE->>FAI : search(query_vector, k=5)
FAI-->>BE : top-k ids + scores
BE->>DB : resolve qari details
BE-->>FE : result + top5 + confidence
Note over FE,BE : YouTube Mode
FE->>BE : POST /recognition/youtube {url}
BE-->>FE : 202 {job_id,status="downloading"}
FE->>BE : GET /recognition/youtube/{job_id} (polling)
BE->>BE : Download audio, convert, normalize
BE->>ML : embed(sampled segments)
ML-->>BE : embeddings
BE->>FAI : search(query_vector, k=5)
FAI-->>BE : top-k ids + scores
BE->>DB : persist history
BE-->>FE : status "done" with result
```

**Diagram sources**
- [api.md:69-118](file://api.md#L69-L118)
- [architecture.md:90-118](file://architecture.md#L90-L118)

**Section sources**
- [api.md:69-118](file://api.md#L69-L118)
- [architecture.md:90-118](file://architecture.md#L90-L118)

### Deployment Strategy with Docker Compose
The system deploys as multiple containers: frontend (Next.js), backend (FastAPI), worker (async jobs), and postgres (persistent data). FAISS index files are persisted via a volume.

```mermaid
graph TB
subgraph "Compose Services"
FE["frontend:3000"]
BE["backend:8000"]
WK["worker:task-runner"]
PG["postgres:5432"]
end
subgraph "Volumes"
PD["postgres_data"]
FI["faiss_index"]
end
FE --> BE
BE --> PG
WK --> BE
WK --> PG
BE --> FI
PG --> PD
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [architecture.md:122-136](file://architecture.md#L122-L136)

## Dependency Analysis
- Frontend depends on backend REST endpoints defined in api.md.
- Backend depends on configuration (config.py), database access (database.py), models (models/*), and external services (FAISS, optional Redis for queues).
- ML layer is isolated behind a simple interface to minimize coupling.

```mermaid
graph LR
FE["frontend/lib/api.ts"] --> BE_API["backend/app/api/*"]
BE_API --> BE_MAIN["backend/app/main.py"]
BE_MAIN --> CFG["backend/app/core/config.py"]
BE_MAIN --> DBM["backend/app/core/database.py"]
DBM --> MODELS["backend/app/models/*"]
BE_API --> FAISS["FAISS Index"]
BE_API --> ML["ML Layer"]
```

**Diagram sources**
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)

**Section sources**
- [api.md:1-159](file://api.md#L1-L159)
- [architecture.md:1-150](file://architecture.md#L1-L150)

## Performance Considerations
- FAISS Index Design: Use IndexFlatIP for personal scale; one index per model_version; load fully into memory at startup.
- Database: Leverage denormalized fields (e.g., qari_id in embedding) for faster voting without joins.
- Asynchronous Processing: Offload heavy tasks (dataset upload, YouTube download) to workers to keep API responsive.
- Caching: Avoid client-side caching for health checks; rely on server-side minimal logging and structured JSON logs.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health Check: Use GET /api/health to verify API and database connectivity. Errors return consistent JSON error codes per api.md conventions.
- Dataset Upload Logs: Query /datasets/{id}/logs to inspect preprocessing steps and failures.
- Recognition History: Review /recognition/history for past results, confidence levels, and model versions used.
- Common Issues:
  - Database connection errors: Verify DATABASE_URL and container networking.
  - FAISS index mismatch: Ensure model_version matches active index file.
  - Long-running jobs: Monitor worker logs and job status polling endpoints.

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [api.md:149-159](file://api.md#L149-L159)
- [database.md:59-76](file://database.md#L59-L76)

## Conclusion
SawtQari’s modular monolithic architecture cleanly separates concerns across frontend, backend, ML, and data layers. Docker Compose enables straightforward deployment for personal use while maintaining scalability boundaries. Clear API contracts, asynchronous workers, and isolated ML interfaces support maintainability and future enhancements. Observability and security are kept proportional to the target environment, focusing on essential logging, audit trails, and lightweight protections.

[No sources needed since this section summarizes without analyzing specific files]