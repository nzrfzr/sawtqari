# Project Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [PRD.md](file://PRD.md)
- [architecture.md](file://architecture.md)
- [database.md](file://database.md)
- [api.md](file://api.md)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/models/qari.py](file://backend/app/models/qari.py)
- [backend/app/models/dataset.py](file://backend/app/models/dataset.py)
- [backend/app/models/embedding.py](file://backend/app/models/embedding.py)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
- [frontend/components/ThemeToggle.tsx](file://frontend/components/ThemeToggle.tsx)
- [frontend/lib/api.ts](file://frontend/lib/api.ts)
- [docker-compose.yml](file://docker-compose.yml)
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
SawtQari is a personal web application for recognizing the identity of Quran reciters (Qari) from audio recordings using advanced machine learning techniques. The system ingests audio via microphone or YouTube links, extracts speaker embeddings with SpeechBrain ECAPA-TDNN, performs similarity search with FAISS, and returns a ranked Top-5 list of candidate Qari along with confidence scores. It provides an Islamic-themed UI with dark/light mode support, a dashboard for monitoring dataset processing and recognition history, and a full-stack architecture combining Next.js frontend, FastAPI backend, and ML capabilities backed by PostgreSQL for metadata and FAISS for vector storage.

Target audience includes researchers, collectors, and enthusiasts who want to organize and identify Quran recitations by voice. Key features include:
- Dashboard monitoring for total Qari, datasets, embeddings, and recognition history
- Qari management (CRUD)
- Dataset upload pipeline with quality validation, VAD segmentation, embedding generation, and FAISS indexing
- Speaker recognition for microphone and YouTube modes
- Configurable thresholds and model versioning for future ML upgrades

Technology stack:
- Frontend: Next.js (React), TypeScript, Tailwind CSS
- Backend: FastAPI (Python)
- Machine Learning: PyTorch, SpeechBrain ECAPA-TDNN
- Vector Search: FAISS (IndexFlatIP wrapped by IndexIDMap)
- Database: PostgreSQL (metadata and configuration)

**Section sources**
- [README.md:1-25](file://README.md#L1-L25)
- [PRD.md:1-30](file://PRD.md#L1-L30)
- [architecture.md:1-31](file://architecture.md#L1-L31)
- [database.md:1-20](file://database.md#L1-L20)

## Project Structure
The repository is organized into two main layers:
- frontend/: Next.js application providing the user interface, theme toggle, and API client utilities
- backend/: FastAPI application exposing REST endpoints, database models, and orchestration for async jobs and recognition services

Key directories and files:
- backend/app/main.py: FastAPI app initialization and middleware setup
- backend/app/core/config.py: Centralized settings for app name, database URL, CORS origins, and FAISS index directory
- backend/app/models: SQLAlchemy models for Qari, Dataset, Embedding, and related entities
- frontend/app/page.tsx: Home page that demonstrates health checks and status cards
- frontend/components/ThemeToggle.tsx: Dark/light mode toggle persisted in localStorage
- frontend/lib/api.ts: Client utility for calling backend health endpoint
- docker-compose.yml: Defines services for postgres, backend, and frontend with persistent volumes for data and FAISS index

```mermaid
graph TB
subgraph "Frontend"
FE_Page["Next.js Page<br/>health check & status"]
FE_Theme["Theme Toggle<br/>dark/light mode"]
FE_API["API Client<br/>getHealth()"]
end
subgraph "Backend"
BE_Main["FastAPI App<br/>CORS, routers"]
BE_Config["Settings<br/>DB, CORS, FAISS dir"]
BE_Models["SQLAlchemy Models<br/>Qari, Dataset, Embedding"]
end
subgraph "Data Layer"
DB["PostgreSQL<br/>metadata & config"]
FAISS["FAISS Index<br/>per model_version"]
end
FE_Page --> FE_API
FE_API --> BE_Main
BE_Main --> BE_Config
BE_Main --> BE_Models
BE_Models --> DB
BE_Models --> FAISS
```

**Diagram sources**
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [frontend/components/ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/models/qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [backend/app/models/dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [backend/app/models/embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [architecture.md:35-68](file://architecture.md#L35-L68)

## Core Components
- Qari Model: Represents a Quran reciter with fields for Latin name, Arabic name, country, category, and optional photo URL. Relationships cascade deletes to associated datasets and segments.
- Dataset Model: Tracks uploaded audio sets per Qari with status lifecycle (pending, processing, done, failed), segment count, timestamps, and failure reasons. Includes relationships to segments and upload logs.
- Embedding Model: Stores metadata for each audio segment’s embedding, including denormalized qari_id for fast voting, model_version for FAISS index separation, faiss_id mapping, and soft-delete flag is_active.

These models underpin the dataset processing pipeline and recognition workflows, enabling efficient queries and updates during background job execution and real-time recognition.

**Section sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [backend/app/models/dataset.py:17-62](file://backend/app/models/dataset.py#L17-L62)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)

## Architecture Overview
SawtQari follows a modular monolithic architecture deployed via Docker Compose on a single machine. The frontend communicates with the FastAPI backend over HTTP. The backend exposes thin route handlers delegating logic to services and workers. Background workers handle asynchronous dataset uploads and preprocessing. Recognition service processes microphone and YouTube inputs, generates embeddings using SpeechBrain ECAPA-TDNN, queries FAISS for similarity search, applies voting to produce Top-5 candidates, and persists results to PostgreSQL.

```mermaid
sequenceDiagram
participant User as "User"
participant FE as "Next.js Frontend"
participant BE as "FastAPI Backend"
participant Worker as "Dataset Worker"
participant ML as "ML Layer (ECAPA-TDNN)"
participant FAISS as "FAISS Index"
participant DB as "PostgreSQL"
User->>FE : Upload audio / Paste YouTube URL
FE->>BE : POST /datasets or /recognition/youtube
BE->>Worker : Enqueue job (status=pending)
Worker->>Worker : Convert WAV, normalize, validate quality
Worker->>Worker : VAD + segment audio
Worker->>ML : Generate embeddings per segment
ML-->>Worker : Embeddings + model_version
Worker->>FAISS : Add vectors with IDs
Worker->>DB : Persist metadata (dataset, segments, embeddings)
Worker-->>BE : Update status=done
BE-->>FE : Polling response with progress/status
Note over Worker,DB : Asynchronous pipeline ensures non-blocking uploads
```

**Diagram sources**
- [architecture.md:73-118](file://architecture.md#L73-L118)
- [api.md:41-66](file://api.md#L41-L66)
- [PRD.md:65-81](file://PRD.md#L65-L81)

## Detailed Component Analysis

### FastAPI Application Entry Point
The FastAPI application initializes with CORS middleware configured via centralized settings. Routers are included under /api prefix for structured endpoints and root-level /health for Docker health checks. This design keeps routing thin and delegates business logic to services and workers.

```mermaid
flowchart TD
Start(["App Startup"]) --> LoadConfig["Load Settings<br/>app_name, cors_origins, db_url, faiss_index_dir"]
LoadConfig --> InitMiddleware["Configure CORS Middleware"]
InitMiddleware --> IncludeRouters["Include Health Router at /api and /"]
IncludeRouters --> Ready(["Application Ready"])
```

**Diagram sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

**Section sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

### Frontend Health Check and Status Cards
The home page performs a server-side fetch to the backend health endpoint and displays status cards indicating connectivity to the API and database. This validates the integration between Next.js and FastAPI within Docker networking.

```mermaid
sequenceDiagram
participant FE as "Next.js Page"
participant API as "API Client"
participant BE as "FastAPI /health"
FE->>API : getHealth()
API->>BE : GET /api/health
BE-->>API : { status : "ok" }
API-->>FE : HealthResponse
FE->>FE : Render Status Cards (API OK, DB OK)
```

**Diagram sources**
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [api.md:8-10](file://api.md#L8-L10)

**Section sources**
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [frontend/lib/api.ts:1-13](file://frontend/lib/api.ts#L1-L13)

### Theme Toggle Component
The ThemeToggle component manages dark/light mode state, toggling the HTML class and persisting preference in localStorage. It provides accessible labels and titles for screen readers and maintains visual consistency across themes.

```mermaid
classDiagram
class ThemeToggle {
+state theme : "light" | "dark"
+state mounted : boolean
+toggle() : void
+render() : JSX.Element
}
class SunIcon {
+render() : SVG
}
class MoonIcon {
+render() : SVG
}
ThemeToggle --> SunIcon : "uses"
ThemeToggle --> MoonIcon : "uses"
```

**Diagram sources**
- [frontend/components/ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

**Section sources**
- [frontend/components/ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

### Data Models and Relationships
The core data models define the schema for Qari, Dataset, and Embedding entities with explicit relationships and constraints. These models enable efficient querying, cascading deletes, and denormalization for performance-critical operations like voting during recognition.

```mermaid
erDiagram
QARI {
uuid id PK
string name
string name_arabic
string country
string category
text photo_url
timestamptz created_at
timestamptz updated_at
}
DATASET {
uuid id PK
uuid qari_id FK
string name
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
string model_version
bigint faiss_id
boolean is_active
timestamptz created_at
}
QARI ||--o{ DATASET : "has many"
DATASET ||--o{ DATASET_SEGMENT : "contains"
DATASET_SEGMENT ||--o{ EMBEDDING : "generates"
```

**Diagram sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [backend/app/models/dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [database.md:5-76](file://database.md#L5-L76)

**Section sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [backend/app/models/dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [database.md:5-76](file://database.md#L5-L76)

### Dataset Processing Pipeline
The dataset upload pipeline runs asynchronously to avoid blocking requests. It converts audio to WAV, normalizes, validates quality (duration, silence ratio, duplicate detection), performs Voice Activity Detection (VAD), segments audio, generates embeddings using ECAPA-TDNN, stores vectors in FAISS, persists metadata to PostgreSQL, and cleans up raw audio files.

```mermaid
flowchart TD
Start(["Upload Audio"]) --> Convert["Convert to WAV"]
Convert --> Normalize["Normalize Audio"]
Normalize --> Validate["Validate Quality<br/>duration, silence, duplicates"]
Validate --> |Valid| VAD["Voice Activity Detection"]
Validate --> |Invalid| Fail["Set status=failed"]
VAD --> Segment["Segment Audio"]
Segment --> Embed["Generate Embeddings<br/>ECAPA-TDNN"]
Embed --> SaveFAISS["Save to FAISS<br/>with model_version"]
SaveFAISS --> SaveDB["Persist Metadata<br/>to PostgreSQL"]
SaveDB --> Cleanup["Delete Raw Audio"]
Cleanup --> Done["Update status=done"]
Fail --> End(["End"])
Done --> End
```

**Diagram sources**
- [PRD.md:65-81](file://PRD.md#L65-L81)
- [architecture.md:73-88](file://architecture.md#L73-L88)

**Section sources**
- [PRD.md:65-81](file://PRD.md#L65-L81)
- [architecture.md:73-88](file://architecture.md#L73-L88)

### Recognition Workflow
Recognition supports two modes: microphone and YouTube. Microphone mode records 15–20 seconds of audio, generates embeddings, queries FAISS, applies voting, and returns Top-5 candidates. YouTube mode downloads audio, samples long videos, processes similarly, and provides polling for progress. Results include confidence scores and labels based on configurable thresholds.

```mermaid
sequenceDiagram
participant User as "User"
participant FE as "Next.js Frontend"
participant BE as "Recognition Service"
participant ML as "ECAPA-TDNN"
participant FAISS as "FAISS Index"
participant DB as "PostgreSQL"
User->>FE : Record audio / Paste YouTube URL
FE->>BE : POST /recognition/microphone or /recognition/youtube
BE->>ML : Generate embeddings per segment
ML-->>BE : Embeddings + model_version
BE->>FAISS : Search top-K per segment
FAISS-->>BE : Candidate vectors + scores
BE->>BE : Apply voting algorithm
BE->>DB : Save recognition history
BE-->>FE : Return result + Top-5 + confidence
```

**Diagram sources**
- [PRD.md:101-131](file://PRD.md#L101-L131)
- [api.md:69-104](file://api.md#L69-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

**Section sources**
- [PRD.md:101-131](file://PRD.md#L101-L131)
- [api.md:69-104](file://api.md#L69-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

## Dependency Analysis
The system exhibits clear separation of concerns with minimal coupling between components:
- Frontend depends on backend REST API through typed client functions
- Backend depends on SQLAlchemy models and database connections
- ML layer is isolated behind a simple interface for embedding generation
- FAISS index is managed per model_version with persistence via Docker volumes
- Configuration is centralized and environment-driven

```mermaid
graph LR
FE["Frontend (Next.js)"] --> API["FastAPI Backend"]
API --> Models["SQLAlchemy Models"]
Models --> DB["PostgreSQL"]
API --> ML["SpeechBrain ECAPA-TDNN"]
ML --> FAISS["FAISS Index"]
API --> Config["Settings (env/config)"]
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [architecture.md:35-68](file://architecture.md#L35-L68)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [architecture.md:35-68](file://architecture.md#L35-L68)

## Performance Considerations
- Recognition targets <3 seconds for embedding + FAISS search in microphone mode; YouTube mode separates download time from processing time
- FAISS uses IndexFlatIP suitable for tens of thousands of vectors without approximate indexing overhead
- Index rebuilds run periodically to maintain consistency between PostgreSQL and FAISS
- Background workers ensure non-blocking uploads and processing
- Single-machine deployment avoids complex infrastructure while supporting personal-scale workloads

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Backend connectivity: Verify health endpoint responds with status ok; check CORS configuration and network settings
- Database connection: Ensure PostgreSQL is healthy and credentials match environment variables
- Dataset processing failures: Review upload logs for specific steps where processing failed (convert, vad, embedding, save_faiss)
- FAISS index consistency: Run periodic rebuild jobs if drift occurs between active embeddings and stored index
- Model version mismatches: Confirm active_model_version matches the index being queried during recognition

**Section sources**
- [api.md:149-159](file://api.md#L149-L159)
- [database.md:88-105](file://database.md#L88-L105)
- [architecture.md:140-150](file://architecture.md#L140-L150)

## Conclusion
SawtQari delivers a comprehensive solution for Quran reciter speaker recognition with a well-architected full-stack application. The combination of Next.js frontend, FastAPI backend, SpeechBrain ECAPA-TDNN for embeddings, FAISS for vector search, and PostgreSQL for metadata creates a scalable yet personal-use-friendly system. The Islamic-themed UI with dark/light mode enhances user experience, while the robust dataset processing pipeline and recognition workflows ensure accurate and timely results. The modular design facilitates future ML model upgrades and maintains operational simplicity for single-machine deployment.

[No sources needed since this section summarizes without analyzing specific files]