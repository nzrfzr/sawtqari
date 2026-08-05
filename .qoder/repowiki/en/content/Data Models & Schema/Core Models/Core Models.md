# Core Models

<cite>
**Referenced Files in This Document**
- [qari.py](file://backend/app/models/qari.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [app_config.py](file://backend/app/models/app_config.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)
- [database.md](file://database.md)
- [api.md](file://api.md)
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
This document provides comprehensive data model documentation for SawtQari’s core entities: Qari, Dataset, and Embedding. It details field definitions, data types, constraints, business rules, lifecycle states, and relationships. It also explains FAISS integration for similarity search and includes examples of common CRUD operations and relationship queries across these models.

## Project Structure
The data models are implemented as SQLAlchemy ORM classes under backend/app/models. Database schema migrations are managed via Alembic. Supporting documentation describes the database design and API contracts.

```mermaid
graph TB
subgraph "Backend Models"
Q["Qari"]
D["Dataset"]
DS["DatasetSegment"]
E["Embedding"]
RH["RecognitionHistory"]
UL["UploadLog"]
AC["AppConfig"]
end
Q --> D
D --> DS
DS --> E
D --> UL
RH --> Q
```

**Diagram sources**
- [qari.py](file://backend/app/models/qari.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [app_config.py](file://backend/app/models/app_config.py)

**Section sources**
- [database.md](file://database.md)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)

## Core Components
This section summarizes the three primary entities and their key attributes, constraints, and relationships.

- Qari
  - Primary key: UUID
  - Name fields: Latin name (required), Arabic name (optional)
  - Country: optional string
  - Category: enumerated type with four values
  - Photo URL: optional string
  - Timestamps: created_at, updated_at (auto-managed)
  - Relationships: one-to-many with Dataset; cascade delete on related datasets

- Dataset
  - Primary key: UUID
  - Foreign key to Qari (cascade delete)
  - Name: dataset label
  - Status: lifecycle enum (pending → processing → done | failed)
  - Segment count: integer tracking number of segments produced by VAD
  - Timestamps: uploaded_at (auto), processed_at (nullable)
  - Failure reason: text when status is failed
  - Audio hash: optional hash for duplicate detection at upload time
  - Relationships: one-to-many with DatasetSegment and UploadLog; back-references to Qari

- Embedding
  - Primary key: UUID
  - Foreign key to DatasetSegment
  - Denormalized foreign key to Qari for fast voting queries
  - Model version: required string used to separate FAISS indexes
  - FAISS ID: unique 64-bit integer mapped from UUID for IndexIDMap
  - Active flag: soft-delete support
  - Timestamp: created_at (auto)

**Section sources**
- [qari.py](file://backend/app/models/qari.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [database.md](file://database.md)

## Architecture Overview
The core data architecture centers on a relational backbone (PostgreSQL) with an external vector index (FAISS). The embedding metadata lives in PostgreSQL while vectors are stored in FAISS per model_version. Denormalization of qari_id into embedding accelerates similarity search aggregation (voting).

```mermaid
erDiagram
QARI {
uuid id PK
varchar name
varchar name_arabic
varchar country
enum category
varchar photo_url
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
varchar audio_hash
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
QARI ||--o{ DATASET : "has many"
DATASET ||--o{ DATASET_SEGMENT : "has many"
DATASET_SEGMENT ||--o{ EMBEDDING : "has many"
QARI ||--o{ RECOGNITION_HISTORY : "has many"
DATASET ||--o{ UPLOAD_LOG : "has many"
```

**Diagram sources**
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)
- [database.md](file://database.md)

## Detailed Component Analysis

### Qari Model
- Purpose: Represents a reciter profile with identity and categorization.
- Key fields:
  - id: UUID primary key
  - name: Latin name (string)
  - name_arabic: Arabic name (string, nullable)
  - country: optional string
  - category: enumerated category
  - photo_url: optional string
  - created_at, updated_at: timestamps with server defaults and auto-update
- Relationships:
  - One-to-many with Dataset (cascade delete-orphan)
- Business rules:
  - Category must be one of the defined values
  - Arabic name is optional but supported
  - Deletion cascades to all associated datasets

```mermaid
classDiagram
class Qari {
+uuid id
+string name
+string name_arabic
+string country
+enum category
+string photo_url
+datetime created_at
+datetime updated_at
}
```

**Diagram sources**
- [qari.py](file://backend/app/models/qari.py)

**Section sources**
- [qari.py](file://backend/app/models/qari.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)

### Dataset Model
- Purpose: Tracks an uploaded audio dataset belonging to a Qari, including processing lifecycle and quality metadata.
- Key fields:
  - id: UUID primary key
  - qari_id: FK to Qari (cascade delete)
  - name: dataset label
  - status: lifecycle enum (pending, processing, done, failed)
  - segment_count: integer count of segments after VAD
  - uploaded_at: timestamp (server default)
  - processed_at: nullable timestamp set upon completion
  - failure_reason: text recorded when status is failed
  - audio_hash: optional hash for duplicate detection at upload time
- Relationships:
  - One-to-many with DatasetSegment
  - One-to-many with UploadLog
  - Back-reference to Qari
- Lifecycle and validation:
  - Starts as pending; transitions to processing during pipeline execution; ends as done or failed
  - On failure, failure_reason should be populated
  - Duplicate detection uses audio_hash at upload time

```mermaid
classDiagram
class Dataset {
+uuid id
+uuid qari_id
+string name
+enum status
+int segment_count
+datetime uploaded_at
+datetime processed_at
+text failure_reason
+string audio_hash
}
class DatasetSegment {
+uuid id
+uuid dataset_id
+float duration_seconds
+int order_index
}
class UploadLog {
+uuid id
+uuid dataset_id
+string step
+enum status
+text message
+datetime logged_at
}
Dataset "1" --> "many" DatasetSegment
Dataset "1" --> "many" UploadLog
```

**Diagram sources**
- [dataset.py](file://backend/app/models/dataset.py)
- [upload_log.py](file://backend/app/models/upload_log.py)

**Section sources**
- [dataset.py](file://backend/app/models/dataset.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [database.md](file://database.md)

### Embedding Model
- Purpose: Stores metadata for vector embeddings of audio segments, enabling similarity search via FAISS.
- Key fields:
  - id: UUID primary key
  - segment_id: FK to DatasetSegment
  - qari_id: denormalized FK to Qari for fast voting queries
  - model_version: required string separating FAISS indexes per model
  - faiss_id: unique 64-bit integer mapped to UUID for FAISS IndexIDMap
  - is_active: boolean for soft-deletion
  - created_at: timestamp (server default)
- FAISS integration:
  - Vector storage is external to PostgreSQL; metadata here links to FAISS entries
  - Index files are separated by model_version
  - Search returns faiss_id which maps back to this row for detail retrieval

```mermaid
classDiagram
class Embedding {
+uuid id
+uuid segment_id
+uuid qari_id
+string model_version
+bigint faiss_id
+boolean is_active
+datetime created_at
}
```

**Diagram sources**
- [embedding.py](file://backend/app/models/embedding.py)

**Section sources**
- [embedding.py](file://backend/app/models/embedding.py)
- [database.md](file://database.md)

### Recognition History Model
- Purpose: Records recognition results for microphone and YouTube inputs, including confidence and top candidates.
- Key fields:
  - id: UUID primary key
  - mode: enumeration (microphone, youtube)
  - input_reference: optional text (e.g., YouTube URL)
  - result_qari_id: nullable FK to Qari (SET NULL on delete)
  - confidence: float score
  - top5_json: JSONB snapshot of top-5 candidates
  - model_version: string indicating model used
  - created_at: timestamp (server default)

**Section sources**
- [recognition.py](file://backend/app/models/recognition.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)

### Upload Log Model
- Purpose: Audit trail for each step of the dataset upload pipeline.
- Key fields:
  - id: UUID primary key
  - dataset_id: FK to Dataset (cascade delete)
  - step: string describing pipeline stage (e.g., convert, vad, embedding, save_faiss)
  - status: enumeration (success, failed)
  - message: optional text
  - logged_at: timestamp (server default)

**Section sources**
- [upload_log.py](file://backend/app/models/upload_log.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)

### App Config Model
- Purpose: Simple key-value store for configurable settings such as thresholds and active model versions.
- Key fields:
  - key: primary key string
  - value: text
  - updated_at: timestamp with server default and auto-update

**Section sources**
- [app_config.py](file://backend/app/models/app_config.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)

## Dependency Analysis
The following diagram shows how the core models depend on each other through foreign keys and relationships.

```mermaid
graph LR
Q["Qari"] --> D["Dataset"]
D --> DS["DatasetSegment"]
DS --> E["Embedding"]
D --> UL["UploadLog"]
RH["RecognitionHistory"] --> Q
```

**Diagram sources**
- [qari.py](file://backend/app/models/qari.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [upload_log.py](file://backend/app/models/upload_log.py)

**Section sources**
- [database.md](file://database.md)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)

## Performance Considerations
- Denormalization: embedding.qari_id avoids joins for fast voting queries during similarity search aggregation.
- Index separation: embedding.model_version ensures FAISS indexes are isolated per model, preventing cross-contamination and enabling safe rollouts.
- Soft deletes: embedding.is_active allows logical deletion without removing rows, simplifying consistency checks and rebuilds.
- FAISS scale: For personal-scale datasets (tens of thousands of vectors), loading FAISS index fully into memory at startup is sufficient.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and strategies:
- Dataset stuck in processing:
  - Check upload logs for failures at specific steps
  - Inspect failure_reason on the dataset record
- Duplicate uploads:
  - Use audio_hash to detect duplicates at upload time
- FAISS drift:
  - Rebuild FAISS index periodically by reading active embeddings and reconstructing the index file per model_version
- Recognition not found:
  - If confidence below threshold, result_qari_id may be null; ensure frontend handles this gracefully

**Section sources**
- [dataset.py](file://backend/app/models/dataset.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [database.md](file://database.md)

## Conclusion
SawtQari’s core data models provide a robust foundation for managing reciter profiles, audio datasets, and vector embeddings. The combination of relational integrity and FAISS-based similarity search enables efficient voice identification workflows. Proper use of lifecycle states, denormalization, and soft deletes supports scalability and maintainability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Field Definitions and Constraints Summary
- Qari
  - id: UUID PK
  - name: string
  - name_arabic: string (nullable)
  - country: string (nullable)
  - category: enum
  - photo_url: string (nullable)
  - created_at, updated_at: timestamps (server-managed)
- Dataset
  - id: UUID PK
  - qari_id: FK to Qari (cascade)
  - name: string
  - status: enum (pending, processing, done, failed)
  - segment_count: integer
  - uploaded_at: timestamp (server default)
  - processed_at: timestamp (nullable)
  - failure_reason: text (nullable)
  - audio_hash: string (nullable)
- DatasetSegment
  - id: UUID PK
  - dataset_id: FK to Dataset (cascade)
  - duration_seconds: float
  - order_index: integer
- Embedding
  - id: UUID PK
  - segment_id: FK to DatasetSegment (cascade)
  - qari_id: FK to Qari (cascade)
  - model_version: string
  - faiss_id: bigint unique
  - is_active: boolean (default true)
  - created_at: timestamp (server default)
- RecognitionHistory
  - id: UUID PK
  - mode: enum
  - input_reference: text (nullable)
  - result_qari_id: FK to Qari (SET NULL)
  - confidence: float
  - top5_json: JSONB
  - model_version: string
  - created_at: timestamp (server default)
- UploadLog
  - id: UUID PK
  - dataset_id: FK to Dataset (cascade)
  - step: string
  - status: enum
  - message: text (nullable)
  - logged_at: timestamp (server default)
- AppConfig
  - key: string PK
  - value: text
  - updated_at: timestamp (server default and auto-update)

**Section sources**
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)
- [database.md](file://database.md)

### Common CRUD Operations and Relationship Queries
- Create Qari
  - POST /qari with name, name_arabic, country, category, photo_url
  - Returns created object with id
- Read Qari
  - GET /qari with filters (search, category, country) and pagination
  - GET /qari/{id} for detail including summary counts
- Update Qari
  - PUT /qari/{id} partial update allowed
- Delete Qari
  - DELETE /qari/{id} cascades to datasets and embeddings; require explicit confirmation in UI

- Create Dataset
  - POST /qari/{qari_id}/datasets with multipart form (file, name)
  - Returns 202 Accepted with id and status pending
- Read Dataset
  - GET /qari/{qari_id}/datasets list
  - GET /datasets/{id} detail including status and timestamps
- Delete Dataset
  - DELETE /datasets/{id} triggers soft-delete of embeddings and FAISS removal

- Recognition
  - POST /recognition/microphone with audio blob
  - POST /recognition/youtube with URL (async job)
  - Polling endpoint for YouTube job status

- Config
  - GET /config returns current thresholds and active model version
  - PUT /config updates one or more keys

**Section sources**
- [api.md](file://api.md)

### FAISS Integration Notes
- Index structure: IndexFlatIP wrapped with IndexIDMap
- Per-model-version index files
- Insert: add_with_ids(vector, faiss_id)
- Delete: set is_active=false and remove_ids(faiss_id)
- Rebuild: periodic cron to rebuild index from active embeddings
- Search: index.search(query_vector, k=5) returns faiss_id and scores; join to PostgreSQL for details

**Section sources**
- [database.md](file://database.md)