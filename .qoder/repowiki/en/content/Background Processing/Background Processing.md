# Background Processing

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [health.py](file://backend/app/api/health.py)
- [config.py](file://backend/app/core/config.py)
- [database.py](file://backend/app/core/database.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [qari.py](file://backend/app/models/qari.py)
- [__init__.py (workers)](file://backend/app/workers/__init__.py)
- [__init__.py (models)](file://backend/app/models/__init__.py)
- [__init__.py (services)](file://backend/app/services/__init__.py)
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
This document explains the background processing system for long-running dataset tasks in SawtQari. It covers the asynchronous job architecture, worker implementation concepts, queue management, and task execution patterns. It also details the dataset processing pipeline stages (audio upload, format validation, VAD segmentation, embedding generation, quality checks), progress tracking, status updates, error handling, retry mechanisms, resource cleanup, monitoring, communication between main application and workers, message queuing strategies, and scaling considerations.

The current codebase provides the foundational models, configuration, database layer, and API scaffolding. The worker and services layers are marked as placeholders to be implemented in upcoming phases.

## Project Structure
At a high level:
- FastAPI application entrypoint registers middleware and routers.
- Core configuration and async database session management are centralized.
- Domain models define datasets, segments, embeddings, qari entities, and audit logs.
- Workers and services packages are reserved for future implementation of background jobs and business logic.

```mermaid
graph TB
subgraph "FastAPI App"
Main["main.py"]
Health["api/health.py"]
end
subgraph "Core"
Config["core/config.py"]
DB["core/database.py"]
end
subgraph "Models"
Qari["models/qari.py"]
Dataset["models/dataset.py"]
Embedding["models/embedding.py"]
UploadLog["models/upload_log.py"]
end
subgraph "Workers & Services"
Workers["app/workers/__init__.py"]
Services["app/services/__init__.py"]
end
Main --> Health
Main --> Config
Health --> DB
Config --> DB
Dataset --> Qari
Embedding --> Dataset
UploadLog --> Dataset
Workers -. "placeholder" .-> Services
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [qari.py:1-42](file://backend/app/models/qari.py#L1-L42)
- [dataset.py:1-64](file://backend/app/models/dataset.py#L1-L64)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)
- [__init__.py (workers):1-2](file://backend/app/workers/__init__.py#L1-L2)
- [__init__.py (services):1-2](file://backend/app/services/__init__.py#L1-L2)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [__init__.py (models):1-21](file://backend/app/models/__init__.py#L1-L21)

## Core Components
- Application entrypoint: Initializes FastAPI, configures CORS, and includes routers.
- Health endpoint: Provides liveness probe and database connectivity check.
- Configuration: Centralized settings including database URL, CORS origins, and FAISS index directory.
- Database: Async SQLAlchemy engine and session factory; Base model class for declarative ORM.
- Models:
  - Qari: Entity representing reciters with categories and metadata.
  - Dataset and DatasetSegment: Represent uploaded audio sets and segmented parts, with lifecycle statuses.
  - Embedding: Metadata for vector embeddings stored in FAISS, linked to segments and qari.
  - UploadLog: Audit trail per pipeline step with success/failure status and messages.

These components form the foundation for background processing:
- Dataset status transitions drive job lifecycle.
- UploadLog records each stage’s outcome for observability.
- Embedding metadata supports FAISS indexing and retrieval.

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [qari.py:1-42](file://backend/app/models/qari.py#L1-L42)
- [dataset.py:1-64](file://backend/app/models/dataset.py#L1-L64)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)

## Architecture Overview
Background processing in SawtQari is designed around an asynchronous job architecture:
- The FastAPI app accepts requests and enqueues jobs into a durable queue.
- Worker processes consume jobs from the queue and execute long-running tasks.
- Each job corresponds to a Dataset entity and progresses through defined pipeline stages.
- Progress and outcomes are persisted via Dataset status fields and UploadLog entries.
- Embedding generation writes metadata to the database while vectors are stored in FAISS indexes.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI App"
participant Queue as "Job Queue"
participant Worker as "Worker Process"
participant DB as "PostgreSQL"
participant FS as "Filesystem / FAISS"
Client->>API : "POST /datasets (upload)"
API->>DB : "Create Dataset (status=pending)"
API->>Queue : "Enqueue job {dataset_id}"
API-->>Client : "202 Accepted"
Worker->>Queue : "Dequeue job"
Worker->>DB : "Update status=processing"
Worker->>FS : "Validate audio format"
Worker->>DB : "Log step 'validate' (success/failed)"
Worker->>FS : "VAD segmentation"
Worker->>DB : "Persist segments, log step 'vad'"
Worker->>FS : "Generate embeddings"
Worker->>DB : "Persist embedding metadata, log step 'embedding'"
Worker->>DB : "Quality checks, log step 'quality'"
Worker->>DB : "Update status=done or failed"
Worker-->>Queue : "Acknowledge job"
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [dataset.py:17-41](file://backend/app/models/dataset.py#L17-L41)
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)

## Detailed Component Analysis

### Dataset Lifecycle and Status Transitions
Dataset entities track lifecycle states: pending, processing, done, failed. Segment counts and timestamps record progress. Failure reasons are captured for diagnostics.

```mermaid
stateDiagram-v2
[*] --> Pending
Pending --> Processing : "job started"
Processing --> Done : "all steps succeeded"
Processing --> Failed : "error occurred"
Failed --> Pending : "retry scheduled"
Done --> [*]
```

**Diagram sources**
- [dataset.py:17-41](file://backend/app/models/dataset.py#L17-L41)

**Section sources**
- [dataset.py:17-41](file://backend/app/models/dataset.py#L17-L41)

### Upload Log and Audit Trail
Each pipeline step is recorded with status and message, enabling granular visibility and debugging.

```mermaid
classDiagram
class UploadLog {
+uuid id
+uuid dataset_id
+string step
+UploadLogStatus status
+string message
+datetime logged_at
}
class Dataset {
+uuid id
+string name
+DatasetStatus status
+int segment_count
+datetime uploaded_at
+datetime processed_at
+string failure_reason
}
UploadLog --> Dataset : "belongs to"
```

**Diagram sources**
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)
- [dataset.py:24-41](file://backend/app/models/dataset.py#L24-L41)

**Section sources**
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)

### Embedding Metadata and FAISS Integration
Embedding rows store metadata linking segments to FAISS indices by model version. A unique integer ID maps UUIDs for FAISS IndexIDMap.

```mermaid
erDiagram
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
datetime created_at
}
DATASET_SEGMENT ||--o{ EMBEDDING : "has"
```

**Diagram sources**
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [dataset.py:53-64](file://backend/app/models/dataset.py#L53-L64)

**Section sources**
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)

### Pipeline Flowchart
The dataset processing pipeline includes validation, segmentation, embedding generation, and quality checks.

```mermaid
flowchart TD
Start(["Start Job"]) --> Validate["Validate Audio Format"]
Validate --> Valid{"Valid?"}
Valid --> |No| FailStep["Log failure and mark dataset failed"]
Valid --> |Yes| Segment["VAD Segmentation"]
Segment --> PersistSeg["Persist Segments"]
PersistSeg --> Embed["Generate Embeddings"]
Embed --> PersistEmb["Persist Embedding Metadata"]
PersistEmb --> Quality["Quality Checks"]
Quality --> Success{"All checks passed?"}
Success --> |Yes| MarkDone["Mark dataset done"]
Success --> |No| MarkFailed["Mark dataset failed with reason"]
FailStep --> End(["End"])
MarkDone --> End
MarkFailed --> End
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

### Worker Implementation Concept
Workers will dequeue jobs, update dataset status to processing, execute pipeline steps, log results, and finalize status. They must handle retries, timeouts, and resource cleanup.

```mermaid
classDiagram
class Worker {
+process_job(dataset_id) void
-validate_audio(path) bool
-segment_audio(path) Segment[]
-generate_embeddings(segments) Embedding[]
-quality_check(embeddings) bool
-update_status(dataset_id, status) void
-log_step(dataset_id, step, status, message) void
}
class Queue {
+enqueue(job) void
+dequeue() Job
+ack(job_id) void
}
Worker --> Queue : "consumes"
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

**Section sources**
- [__init__.py (workers):1-2](file://backend/app/workers/__init__.py#L1-L2)

### Services Layer Concept
Services encapsulate business logic for audio processing, embedding generation, voting, and FAISS operations.

```mermaid
classDiagram
class AudioService {
+validate(file_path) bool
+segment(file_path) Segment[]
}
class EmbeddingService {
+generate(segments) Embedding[]
+save_to_faiss(model_version, vectors) void
}
class QualityService {
+check(embeddings) bool
}
class ServiceOrchestrator {
+run_pipeline(dataset_id) void
}
ServiceOrchestrator --> AudioService : "uses"
ServiceOrchestrator --> EmbeddingService : "uses"
ServiceOrchestrator --> QualityService : "uses"
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

**Section sources**
- [__init__.py (services):1-2](file://backend/app/services/__init__.py#L1-L2)

## Dependency Analysis
Key dependencies:
- FastAPI app depends on configuration and routers.
- Health endpoint depends on database engine for connectivity checks.
- Models depend on Base and relationships among entities.
- Workers and services are placeholders awaiting implementation.

```mermaid
graph TB
Main["main.py"] --> Health["api/health.py"]
Main --> Config["core/config.py"]
Health --> DB["core/database.py"]
Config --> DB
Dataset["models/dataset.py"] --> Qari["models/qari.py"]
Embedding["models/embedding.py"] --> Dataset
UploadLog["models/upload_log.py"] --> Dataset
Workers["app/workers/__init__.py"] -. "future" .-> Services["app/services/__init__.py"]
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [dataset.py:1-64](file://backend/app/models/dataset.py#L1-L64)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-30)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-37)
- [__init__.py (workers):1-2](file://backend/app/workers/__init__.py#L1-L2)
- [__init__.py (services):1-2](file://backend/app/services/__init__.py#L1-L2)

**Section sources**
- [__init__.py (models):1-21](file://backend/app/models/__init__.py#L1-L21)

## Performance Considerations
- Use async I/O for database operations and file reads/writes to avoid blocking the event loop.
- Implement batched writes for embedding metadata to reduce transaction overhead.
- Partition FAISS indexes by model version to limit index size and improve search performance.
- Scale workers horizontally based on queue depth and CPU/GPU utilization.
- Apply backpressure and rate limiting to prevent overwhelming storage or GPU resources.
- Cache frequently accessed configurations and model paths to minimize startup latency.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection failures: Check health endpoint and ensure PostgreSQL is reachable.
- Invalid audio formats: Review upload logs for validation failures and correct file types.
- Segmentation errors: Inspect VAD logs and adjust thresholds if necessary.
- Embedding generation failures: Verify model availability and memory constraints; retry with reduced batch sizes.
- Quality check failures: Analyze metrics and re-run problematic segments.
- Retry strategy: Implement exponential backoff with maximum attempts; persist retry counts and last error messages.
- Resource cleanup: Ensure temporary files are deleted after processing; close file handles and release GPU memory.

**Section sources**
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)

## Conclusion
SawtQari’s background processing system is structured around robust data models and clear lifecycle states. While worker and service implementations are pending, the schema and configuration provide a solid foundation for scalable, observable, and resilient asynchronous job processing. Future work should focus on implementing the worker queue, orchestrating pipeline stages, and integrating FAISS for efficient similarity searches.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Communication patterns: Use a durable message queue (e.g., Redis, RabbitMQ, or Kafka) to decouple API from workers.
- Monitoring: Expose metrics for queue length, job durations, success/failure rates, and resource usage.
- Scaling: Deploy multiple worker instances behind a load balancer; partition queues by dataset category or qari to balance load.
- Security: Validate inputs, sanitize file uploads, and restrict access to sensitive endpoints.

[No sources needed since this section provides general guidance]