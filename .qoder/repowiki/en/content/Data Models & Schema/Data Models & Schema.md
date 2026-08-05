# Data Models & Schema

<cite>
**Referenced Files in This Document**
- [database.md](file://database.md)
- [architecture.md](file://architecture.md)
- [api.md](file://api.md)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/app/models/__init__.py](file://backend/app/models/__init__.py)
- [backend/app/models/qari.py](file://backend/app/models/qari.py)
- [backend/app/models/dataset.py](file://backend/app/models/dataset.py)
- [backend/app/models/embedding.py](file://backend/app/models/embedding.py)
- [backend/app/models/recognition.py](file://backend/app/models/recognition.py)
- [backend/app/models/upload_log.py](file://backend/app/models/upload_log.py)
- [backend/app/models/app_config.py](file://backend/app/models/app_config.py)
- [backend/alembic/versions/0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)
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
This document provides a comprehensive data model and schema reference for SawtQari’s PostgreSQL database, covering entities Qari profiles, Dataset collections, Embedding vectors, RecognitionHistory records, and supporting models (UploadLog and AppConfig). It details field definitions, types, keys, indexes, constraints, validation rules, lifecycle states, relationships, data access patterns, caching strategies, performance considerations, retention/archival policies, Alembic migration strategy, security and privacy requirements, and access control mechanisms.

## Project Structure
The data layer is implemented with SQLAlchemy models and Alembic migrations:
- Declarative base and async session management are defined centrally.
- Each domain entity has its own model file under app/models.
- The initial schema migration defines all tables, enums, indexes, and seed configuration.

```mermaid
graph TB
subgraph "Backend Core"
DB["SQLAlchemy Base<br/>AsyncSession"]
end
subgraph "Models"
M_Q["Qari"]
M_D["Dataset / DatasetSegment"]
M_E["Embedding"]
M_R["RecognitionHistory"]
M_U["UploadLog"]
M_C["AppConfig"]
end
subgraph "Migration"
A001["Alembic 0001_initial_schema"]
end
DB --> M_Q
DB --> M_D
DB --> M_E
DB --> M_R
DB --> M_U
DB --> M_C
A001 --> DB
```

**Diagram sources**
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)
- [backend/alembic/versions/0001_initial_schema.py:1-203](file://backend/alembic/versions/0001_initial_schema.py#L1-L203)

**Section sources**
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [backend/app/models/__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)
- [backend/alembic/versions/0001_initial_schema.py:1-203](file://backend/alembic/versions/0001_initial_schema.py#L1-L203)

## Core Components
- Qari: Personal profile of a reciter with name fields (Latin and Arabic), country, category, photo URL, and timestamps.
- Dataset: An uploaded audio collection belonging to a Qari, with lifecycle status and segment count.
- DatasetSegment: Time-bounded segments derived from VAD within a dataset.
- Embedding: Metadata for vector embeddings stored in FAISS; includes denormalized qari_id and model_version for fast voting/search.
- RecognitionHistory: Records of recognition results including mode, confidence, top candidates snapshot, and model version.
- UploadLog: Audit trail per upload pipeline step.
- AppConfig: Key-value store for runtime-configurable settings such as thresholds and active model version.

Key relationships:
- Qari 1..N Dataset
- Dataset 1..N DatasetSegment
- DatasetSegment 1..N Embedding
- Qari 1..N RecognitionHistory
- Dataset 1..N UploadLog

Indexes and constraints:
- Primary keys: UUIDs for most entities; AppConfig uses key as PK.
- Foreign keys enforce referential integrity with cascade or set-null semantics where appropriate.
- Enumerations constrain status and mode values at the database level.
- Indexes optimize queries on foreign keys, status, and timestamps.

**Section sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [backend/app/models/dataset.py:17-62](file://backend/app/models/dataset.py#L17-L62)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [backend/app/models/recognition.py:12-31](file://backend/app/models/recognition.py#L12-L31)
- [backend/app/models/upload_log.py:16-37](file://backend/app/models/upload_log.py#L16-37)
- [backend/app/models/app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [backend/alembic/versions/0001_initial_schema.py:22-190](file://backend/alembic/versions/0001_initial_schema.py#L22-L190)

## Architecture Overview
PostgreSQL stores metadata and relational data; FAISS stores vector indices per model version. The application uses async SQLAlchemy sessions and exposes REST endpoints that orchestrate processing and retrieval.

```mermaid
graph TB
FE["Frontend (Next.js)"]
API["FastAPI (REST)"]
Worker["Dataset Worker"]
ML["ML Layer (ECAPA-TDNN)"]
PG["PostgreSQL"]
FAISS["FAISS Index (per model_version)"]
FE --> API
API --> Worker
Worker --> ML
Worker --> PG
Worker --> FAISS
API --> PG
API --> FAISS
```

**Diagram sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)
- [api.md:1-159](file://api.md#L1-L159)

## Detailed Component Analysis

### Entity Relationship Diagram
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
bigint faiss_id UK
boolean is_active
timestamptz created_at
}
RECOGNITION_HISTORY {
uuid id PK
enum mode
text input_reference
uuid result_qari_id FK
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
QARI ||--o{ DATASET : "owns"
DATASET ||--o{ DATASET_SEGMENT : "contains"
DATASET_SEGMENT ||--o{ EMBEDDING : "has"
QARI ||--o{ RECOGNITION_HISTORY : "results"
DATASET ||--o{ UPLOAD_LOG : "logs"
```

**Diagram sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [backend/app/models/dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [backend/app/models/recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [backend/app/models/upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-37)
- [backend/app/models/app_config.py:9-23](file://backend/app/models/app_config.py#L9-23)
- [backend/alembic/versions/0001_initial_schema.py:30-174](file://backend/alembic/versions/0001_initial_schema.py#L30-L174)

### Qari Profile
- Purpose: Stores identity and basic attributes for each reciter.
- Fields:
  - id: UUID primary key, auto-generated.
  - name: Latin name (required).
  - name_arabic: Arabic script name (optional).
  - country: Country code/name (optional).
  - category: Category string (optional; future ENUM).
  - photo_url: Optional URL to profile image.
  - created_at, updated_at: Timestamps with timezone; updated_at updates on row change.
- Relationships: One-to-many with Dataset; cascading deletes ensure cleanup.
- Validation: Name required; optional fields allow nulls.
- Lifecycle: No explicit state transitions; creation timestamp recorded automatically.

**Section sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [database.md:5-16](file://database.md#L5-L16)

### Dataset Collections
- Purpose: Represents an uploaded audio dataset linked to a Qari.
- Fields:
  - id: UUID primary key.
  - qari_id: Foreign key to Qari with CASCADE delete.
  - name: Dataset name (required).
  - status: Enum constrained to pending, processing, done, failed.
  - segment_count: Number of VAD-derived segments.
  - uploaded_at: Upload timestamp.
  - processed_at: Completion timestamp (nullable).
  - failure_reason: Failure details (nullable).
- Relationships:
  - One-to-many with DatasetSegment (cascade delete).
  - One-to-many with UploadLog (cascade delete).
- Lifecycle states:
  - pending: Initial state after upload.
  - processing: Pipeline running.
  - done: Successfully processed.
  - failed: Processing error occurred; reason captured.
- Indexes: On qari_id and status for efficient filtering and listing.

**Section sources**
- [backend/app/models/dataset.py:24-49](file://backend/app/models/dataset.py#L24-L49)
- [backend/alembic/versions/0001_initial_schema.py:52-74](file://backend/alembic/versions/0001_initial_schema.py#L52-L74)
- [database.md:17-28](file://database.md#L17-L28)

### Dataset Segments
- Purpose: Time-bounded segments produced by Voice Activity Detection (VAD).
- Fields:
  - id: UUID primary key.
  - dataset_id: Foreign key to Dataset with CASCADE delete.
  - duration_seconds: Segment length.
  - order_index: Order within the original dataset.
- Relationships: One-to-many with Embedding.
- Indexes: On dataset_id for segment retrieval.

**Section sources**
- [backend/app/models/dataset.py:51-62](file://backend/app/models/dataset.py#L51-L62)
- [backend/alembic/versions/0001_initial_schema.py:76-88](file://backend/alembic/versions/0001_initial_schema.py#L76-L88)
- [database.md:29-36](file://database.md#L29-L36)

### Embedding Vectors
- Purpose: Metadata for embedding vectors stored in FAISS; supports fast similarity search and voting.
- Fields:
  - id: UUID primary key; maps to FAISS IndexIDMap via integer mapping.
  - segment_id: Foreign key to DatasetSegment with CASCADE delete.
  - qari_id: Denormalized foreign key to Qari for fast voting without joins.
  - model_version: Required; separates FAISS index files per model.
  - faiss_id: Unique BigInteger used as ID in FAISS IndexIDMap.
  - is_active: Soft-delete flag; false when removed from FAISS.
  - created_at: Creation timestamp.
- Constraints:
  - faiss_id unique across embeddings.
  - model_version mandatory to isolate indices.
- Indexes: On qari_id and model_version for query optimization.

**Section sources**
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [backend/alembic/versions/0001_initial_schema.py:90-118](file://backend/alembic/versions/0001_initial_schema.py#L90-L118)
- [database.md:37-46](file://database.md#L37-L46)

### Recognition History
- Purpose: Records recognition outcomes for microphone and YouTube modes.
- Fields:
  - id: UUID primary key.
  - mode: Enum microphone or youtube.
  - input_reference: Optional URL (YouTube) or empty for microphone.
  - result_qari_id: Nullable foreign key to Qari; null if no match found.
  - confidence: Confidence score.
  - top5_json: JSONB snapshot of top-5 candidates at recognition time.
  - model_version: Model used for this recognition.
  - created_at: Timestamp.
- Indexes: On created_at for history pagination and filtering.

**Section sources**
- [backend/app/models/recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [backend/alembic/versions/0001_initial_schema.py:120-141](file://backend/alembic/versions/0001_initial_schema.py#L120-L141)
- [database.md:47-57](file://database.md#L47-L57)

### Upload Log
- Purpose: Audit trail for each step in the dataset upload pipeline.
- Fields:
  - id: UUID primary key.
  - dataset_id: Foreign key to Dataset with CASCADE delete.
  - step: Step identifier (e.g., convert, vad, embedding, save_faiss).
  - status: Enum success or failed.
  - message: Optional message describing outcome.
  - logged_at: Timestamp.
- Indexes: On dataset_id for per-dataset log retrieval.

**Section sources**
- [backend/app/models/upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-37)
- [backend/alembic/versions/0001_initial_schema.py:143-162](file://backend/alembic/versions/0001_initial_schema.py#L143-L162)
- [database.md:59-67](file://database.md#L59-L67)

### App Config
- Purpose: Key-value store for configurable settings like thresholds and active model version.
- Fields:
  - key: Primary key (string).
  - value: Text value.
  - updated_at: Timestamp updated on changes.
- Seeded defaults include confidence thresholds, active model version, and YouTube sampling duration.

**Section sources**
- [backend/app/models/app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [backend/alembic/versions/0001_initial_schema.py:164-189](file://backend/alembic/versions/0001_initial_schema.py#L164-L189)
- [database.md:69-76](file://database.md#L69-L76)

## Dependency Analysis
Relationships and constraints define how data flows through the system:
- Qari owns multiple Datasets; deleting a Qari cascades to related datasets and their segments and embeddings.
- Dataset contains multiple segments; deletion cascades to segments and embeddings.
- Embeddings reference both segment and qari; model_version isolates FAISS indices.
- RecognitionHistory references Qari but allows null results; deletion sets null rather than cascade.
- UploadLog references Dataset; deletion cascades logs.

```mermaid
classDiagram
class Qari {
+uuid id
+string name
+string name_arabic
+string country
+string category
+string photo_url
+datetime created_at
+datetime updated_at
}
class Dataset {
+uuid id
+uuid qari_id
+string name
+enum status
+int segment_count
+datetime uploaded_at
+datetime processed_at
+text failure_reason
}
class DatasetSegment {
+uuid id
+uuid dataset_id
+float duration_seconds
+int order_index
}
class Embedding {
+uuid id
+uuid segment_id
+uuid qari_id
+string model_version
+bigint faiss_id
+boolean is_active
+datetime created_at
}
class RecognitionHistory {
+uuid id
+enum mode
+text input_reference
+uuid result_qari_id
+float confidence
+jsonb top5_json
+string model_version
+datetime created_at
}
class UploadLog {
+uuid id
+uuid dataset_id
+string step
+enum status
+text message
+datetime logged_at
}
class AppConfig {
+string key
+string value
+datetime updated_at
}
Qari "1" --> "many" Dataset : "owns"
Dataset "1" --> "many" DatasetSegment : "contains"
DatasetSegment "1" --> "many" Embedding : "has"
Qari "1" --> "many" RecognitionHistory : "results"
Dataset "1" --> "many" UploadLog : "logs"
```

**Diagram sources**
- [backend/app/models/qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [backend/app/models/dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [backend/app/models/recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [backend/app/models/upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-37)
- [backend/app/models/app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)

**Section sources**
- [backend/alembic/versions/0001_initial_schema.py:30-174](file://backend/alembic/versions/0001_initial_schema.py#L30-L174)

## Performance Considerations
- Indexing:
  - dataset.qari_id and dataset.status for efficient listing and filtering.
  - embedding.qari_id and embedding.model_version for fast voting and index isolation.
  - recognition_history.created_at for history pagination.
  - upload_log.dataset_id for per-dataset audit retrieval.
- FAISS design:
  - One index per model_version using IndexFlatIP (inner product after normalization).
  - Index loaded into memory at startup due to personal-scale data.
  - Insert/remove operations use faiss_id mapped from UUIDs.
- Query patterns:
  - Voting leverages denormalized qari_id in Embedding to avoid joins.
  - Top-K searches return faiss_id then join to PostgreSQL for details.
- Caching:
  - AppConfig values can be cached in-memory between requests to reduce DB reads.
  - FAISS index remains in memory; rebuild periodically to reconcile with PostgreSQL state.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Dataset stuck in processing:
  - Check upload_log entries for failures; inspect failure_reason in dataset.
  - Validate audio quality and duration; re-upload if necessary.
- Missing embeddings:
  - Verify embedding.is_active and faiss_id uniqueness.
  - Rebuild FAISS index if drift detected between PostgreSQL and FAISS.
- Recognition returns null qari:
  - Ensure confidence threshold configured in app_config; adjust thresholds if needed.
  - Confirm embeddings exist for the target model_version.
- Slow history queries:
  - Use created_at index; paginate appropriately.

**Section sources**
- [backend/alembic/versions/0001_initial_schema.py:52-162](file://backend/alembic/versions/0001_initial_schema.py#L52-L162)
- [database.md:88-105](file://database.md#L88-L105)
- [api.md:149-159](file://api.md#L149-L159)

## Conclusion
SawtQari’s data model balances relational integrity with high-performance similarity search by separating metadata (PostgreSQL) and vectors (FAISS). Enums and indexes enforce constraints and optimize queries. Lifecycle states and audit logs provide clear operational visibility. Alembic migrations ensure schema evolution is controlled and repeatable. Security and privacy considerations are addressed through minimal exposure and careful handling of personal information.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Data Validation Rules and Business Rules
- Qari:
  - name required; optional fields nullable.
  - category currently string; may become ENUM later.
- Dataset:
  - status must follow lifecycle: pending → processing → done or failed.
  - segment_count reflects VAD output; updated during processing.
  - failure_reason populated when status=failed.
- DatasetSegment:
  - order_index preserves original sequence; duration_seconds measured.
- Embedding:
  - model_version required; ensures separate FAISS indices.
  - faiss_id unique; maps to FAISS IndexIDMap.
  - is_active enables soft-deletion without breaking referential integrity.
- RecognitionHistory:
  - mode restricted to microphone/youtube.
  - result_qari_id nullable; null indicates no match.
  - top5_json captures candidate snapshot for analysis.
- UploadLog:
  - step identifies pipeline stage; status indicates success/failure.
- AppConfig:
  - Keys include confidence thresholds, active model version, YouTube sampling duration.

**Section sources**
- [backend/app/models/dataset.py:17-49](file://backend/app/models/dataset.py#L17-L49)
- [backend/app/models/embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [backend/app/models/recognition.py:12-31](file://backend/app/models/recognition.py#L12-L31)
- [backend/app/models/upload_log.py:16-37](file://backend/app/models/upload_log.py#L16-37)
- [backend/app/models/app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [database.md:17-76](file://database.md#L17-L76)

### Data Access Patterns and Similarity Search Flow
```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Service as "Recognition Service"
participant FAISS as "FAISS Index"
participant DB as "PostgreSQL"
Client->>API : POST /recognition/microphone (audio)
API->>Service : preprocess + segment + embed
Service->>FAISS : search(query_vector, k=topK)
FAISS-->>Service : faiss_ids + scores
Service->>DB : lookup qari details by faiss_id mapping
DB-->>Service : qari info
Service->>Service : voting + top5 aggregation
Service->>DB : insert RecognitionHistory
Service-->>API : result + top5 + model_version
API-->>Client : response JSON
```

**Diagram sources**
- [architecture.md:90-118](file://architecture.md#L90-L118)
- [api.md:71-104](file://api.md#L71-L104)
- [database.md:88-105](file://database.md#L88-L105)

### Retention Policies and Archival Rules
- RecognitionHistory:
  - Keep indefinitely for analytics; consider partitioning by created_at for large volumes.
- UploadLog:
  - Retain for debugging; archive old logs based on dataset lifecycle.
- Embeddings:
  - Soft-delete via is_active; remove from FAISS index; keep metadata for audit.
- Datasets:
  - Delete on request; cascade removes segments and embeddings; ensure FAISS cleanup.
- Qari:
  - Deletion cascades to datasets and related data; confirm destructive action in UI.

[No sources needed since this section provides general guidance]

### Migration Strategy Using Alembic
- All schema changes must go through Alembic migrations.
- Initial migration creates tables, enums, indexes, and seeds AppConfig.
- Future migrations should handle:
  - Adding new columns or constraints.
  - Changing category from string to ENUM.
  - Adjusting thresholds in AppConfig via data migrations.
- Downgrade path provided for rollback safety.

**Section sources**
- [backend/alembic/versions/0001_initial_schema.py:1-203](file://backend/alembic/versions/0001_initial_schema.py#L1-L203)
- [database.md:108-110](file://database.md#L108-L110)

### Security, Privacy, and Access Control
- Personal Information:
  - Arabic names and personal details stored in Qari table; restrict access to authorized users.
- Authentication:
  - For personal use, simple password protection or session token recommended if exposed externally.
- Rate Limiting:
  - Apply lightweight rate limiting on recognition endpoints to prevent abuse.
- Exposure:
  - Do not expose FAISS index files or direct DB connections; only through API.
- Data Minimization:
  - Avoid storing unnecessary sensitive data; keep only what is required for functionality.

**Section sources**
- [architecture.md:146-150](file://architecture.md#L146-L150)
- [api.md:149-159](file://api.md#L149-L159)