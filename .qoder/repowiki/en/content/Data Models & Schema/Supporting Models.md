# Supporting Models

<cite>
**Referenced Files in This Document**
- [recognition.py](file://backend/app/models/recognition.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [app_config.py](file://backend/app/models/app_config.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [qari.py](file://backend/app/models/qari.py)
- [database.py](file://backend/app/core/database.py)
- [config.py](file://backend/app/core/config.py)
- [__init__.py](file://backend/app/models/__init__.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)
- [api.ts](file://frontend/lib/api.ts)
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

## Introduction
This document provides detailed documentation for SawtQari’s supporting data models that underpin system operations and analytics:
- RecognitionHistory: audit trail for recognition events, confidence scoring, result tracking, and query patterns for recognition analytics.
- UploadLog: per-step audit trail for dataset upload pipeline progress, error tracking, and performance metrics collection.
- AppConfig: key-value application settings, feature flags, and runtime configuration management.

These models are implemented with SQLAlchemy on PostgreSQL and integrated into the FastAPI backend. They enable robust observability, configurability, and analytics across recognition and upload workflows.

## Project Structure
The supporting models reside under backend/app/models and are registered via a central package init. The database layer is configured in core/database.py, while runtime configuration defaults live in core/config.py. Alembic migrations define the schema and seed initial app_config values. Frontend code consumes related APIs to display upload logs.

```mermaid
graph TB
subgraph "Backend Models"
A["RecognitionHistory<br/>recognition.py"]
B["UploadLog<br/>upload_log.py"]
C["AppConfig<br/>app_config.py"]
D["Dataset<br/>dataset.py"]
E["Qari<br/>qari.py"]
end
subgraph "Core"
F["Base & Session<br/>database.py"]
G["Settings<br/>config.py"]
end
subgraph "Migrations"
H["Alembic Initial Schema<br/>0001_initial_schema.py"]
end
subgraph "Frontend"
I["API Client<br/>api.ts"]
end
A --> F
B --> F
C --> F
D --> F
E --> F
H --> A
H --> B
H --> C
I --> B
```

**Diagram sources**
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [dataset.py:24-51](file://backend/app/models/dataset.py#L24-L51)
- [qari.py:25-42](file://backend/app/models/qari.py#L25-L42)
- [database.py:13-21](file://backend/app/core/database.py#L13-L21)
- [config.py:4-24](file://backend/app/core/config.py#L4-L24)
- [0001_initial_schema.py:120-189](file://backend/alembic/versions/0001_initial_schema.py#L120-L189)
- [api.ts:121-124](file://frontend/lib/api.ts#L121-L124)

**Section sources**
- [__init__.py:1-21](file://backend/app/models/__init__.py#L1-L21)
- [database.md:48-88](file://database.md#L48-L88)

## Core Components
- RecognitionHistory: Captures each recognition event with mode, input reference, matched qari (nullable), confidence score, top-5 candidate snapshot, model version, and timestamp. Used for audit trails and analytics.
- UploadLog: Records per-step status during dataset upload processing (e.g., convert, vad, embedding, save_faiss). Includes message and timestamp for error tracking and performance monitoring.
- AppConfig: Key-value store for runtime-configurable settings such as confidence thresholds, active model version, and YouTube sampling duration. Updated timestamps track changes.

Key usage patterns:
- RecognitionHistory supports analytics queries by mode, model_version, confidence distribution, and top-5 candidates.
- UploadLog enables step-level diagnostics and failure analysis per dataset.
- AppConfig allows dynamic tuning without redeployments.

**Section sources**
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [database.md:48-88](file://database.md#L48-L88)

## Architecture Overview
The supporting models integrate with the broader system:
- RecognitionHistory links to Qari for result attribution and stores rich metadata for analytics.
- UploadLog links to Dataset to trace upload pipeline steps and errors.
- AppConfig provides runtime configuration consumed by services and workers.

```mermaid
classDiagram
class Base {
+DeclarativeBase
}
class Qari {
+UUID id
+string name
+string name_arabic
+string country
+QariCategory category
+string photo_url
+datetime created_at
+datetime updated_at
}
class Dataset {
+UUID id
+UUID qari_id
+string name
+DatasetStatus status
+int segment_count
+datetime uploaded_at
+datetime processed_at
+string failure_reason
+string audio_hash
}
class RecognitionHistory {
+UUID id
+RecognitionMode mode
+string input_reference
+UUID result_qari_id
+float confidence
+JSONB top5_json
+string model_version
+datetime created_at
}
class UploadLog {
+UUID id
+UUID dataset_id
+string step
+UploadLogStatus status
+string message
+datetime logged_at
}
class AppConfig {
+string key
+string value
+datetime updated_at
}
Qari <|-- RecognitionHistory : "result_qari_id FK"
Dataset <|-- UploadLog : "dataset_id FK"
Base <|-- Qari
Base <|-- Dataset
Base <|-- RecognitionHistory
Base <|-- UploadLog
Base <|-- AppConfig
```

**Diagram sources**
- [qari.py:25-42](file://backend/app/models/qari.py#L25-L42)
- [dataset.py:24-51](file://backend/app/models/dataset.py#L24-L51)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [database.py:13-21](file://backend/app/core/database.py#L13-L21)

## Detailed Component Analysis

### RecognitionHistory Model
Purpose:
- Audit trail for recognition events across microphone and YouTube modes.
- Confidence scoring and top-5 candidate snapshots for analytics and calibration.
- Query patterns support performance evaluation by mode, model_version, and confidence thresholds.

Field specifications and validation rules:
- id: UUID primary key, auto-generated.
- mode: Enum “microphone” or “youtube”.
- input_reference: Optional text (YouTube URL when applicable).
- result_qari_id: Nullable UUID foreign key to Qari; set to NULL if no match found.
- confidence: Float score indicating recognition confidence.
- top5_json: JSONB snapshot of top-5 candidates at recognition time.
- model_version: String identifying the model used for this recognition.
- created_at: Timestamp with timezone, server default now.

Usage patterns:
- Record every recognition attempt with mode, input_reference, confidence, top-5 snapshot, and model_version.
- Use result_qari_id to attribute successful matches; null indicates no match.
- Analyze confidence distributions and top-5 accuracy by mode and model_version.

Integration points:
- Links to Qari via result_qari_id for result attribution.
- Supports analytics queries for recognition performance and calibration.

```mermaid
flowchart TD
Start(["Recognition Event"]) --> Capture["Capture mode and input_reference"]
Capture --> Process["Run recognition with model_version"]
Process --> Score{"Confidence >= threshold?"}
Score --> |Yes| Match["Set result_qari_id and confidence"]
Score --> |No| NoMatch["Set result_qari_id = NULL and confidence"]
Match --> Snapshot["Record top5_json snapshot"]
NoMatch --> Snapshot
Snapshot --> Persist["Persist RecognitionHistory row"]
Persist --> End(["Done"])
```

**Diagram sources**
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [database.md:48-58](file://database.md#L48-L58)

**Section sources**
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [database.md:48-58](file://database.md#L48-L58)

### UploadLog Model
Purpose:
- Step-level audit trail for dataset upload pipeline (convert, normalize, validate, vad, embedding, save_faiss).
- Error tracking and performance metrics collection per step.

Field specifications and validation rules:
- id: UUID primary key, auto-generated.
- dataset_id: UUID foreign key to Dataset; cascade delete on dataset removal.
- step: String describing the pipeline step.
- status: Enum “success” or “failed”.
- message: Optional text for error details or informational messages.
- logged_at: Timestamp with timezone, server default now.

Usage patterns:
- Create an UploadLog entry for each pipeline step with status and optional message.
- Query logs by dataset_id ordered by logged_at to reconstruct pipeline execution.
- Monitor failures and durations to optimize pipeline performance.

Integration points:
- Linked to Dataset via dataset_id; relationship back_populates logs.
- Consumed by API endpoints to expose upload progress and diagnostics.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "Backend API"
participant DB as "Database"
participant Pipeline as "Upload Pipeline"
FE->>API : GET /datasets/{id}/logs
API->>DB : Select UploadLog WHERE dataset_id = {id} ORDER BY logged_at
DB-->>API : List of UploadLog rows
API-->>FE : UploadLogList items
Note over Pipeline,DB : Each pipeline step writes UploadLog(step,status,message)
```

**Diagram sources**
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)
- [dataset.py:44-51](file://backend/app/models/dataset.py#L44-L51)
- [api.ts:121-124](file://frontend/lib/api.ts#L121-L124)

**Section sources**
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)
- [dataset.py:44-51](file://backend/app/models/dataset.py#L44-L51)
- [api.ts:121-124](file://frontend/lib/api.ts#L121-L124)

### AppConfig Model
Purpose:
- Key-value store for runtime-configurable settings, feature flags, and thresholds.
- Avoids hardcoding critical parameters like confidence thresholds and model versions.

Field specifications and validation rules:
- key: Primary key string (up to 100 characters). Examples include confidence_threshold_high, confidence_threshold_medium, active_model_version, youtube_sampling_duration_seconds.
- value: Text value for the setting.
- updated_at: Timestamp with timezone, automatically updated on change.

Usage patterns:
- Seed default values via migration (e.g., confidence thresholds and active model version).
- Update keys dynamically to tune behavior without redeployment.
- Read settings at runtime to configure recognition thresholds and features.

Integration points:
- Migrations seed initial config values.
- Services and workers read AppConfig to apply runtime settings.

```mermaid
flowchart TD
Init(["Service Startup"]) --> LoadCfg["Load AppConfig key-value pairs"]
LoadCfg --> Apply["Apply thresholds and flags"]
Apply --> Runtime["Runtime uses tuned settings"]
Runtime --> Update{"Config changed?"}
Update --> |Yes| Refresh["Refresh from AppConfig"]
Update --> |No| Idle["Continue operation"]
Refresh --> Runtime
```

**Diagram sources**
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [0001_initial_schema.py:176-189](file://backend/alembic/versions/0001_initial_schema.py#L176-L189)

**Section sources**
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [0001_initial_schema.py:176-189](file://backend/alembic/versions/0001_initial_schema.py#L176-L189)

## Dependency Analysis
Model relationships and dependencies:
- RecognitionHistory depends on Qari via result_qari_id (nullable foreign key).
- UploadLog depends on Dataset via dataset_id (foreign key with cascade delete).
- All models inherit from Base defined in database.py.
- AppConfig is independent but consumed by services for runtime configuration.

```mermaid
graph LR
Qari["Qari"] --> RH["RecognitionHistory"]
Dataset["Dataset"] --> UL["UploadLog"]
Base["Base"] --> Qari
Base --> Dataset
Base --> RH
Base --> UL
Base --> AC["AppConfig"]
```

**Diagram sources**
- [qari.py:25-42](file://backend/app/models/qari.py#L25-L42)
- [dataset.py:24-51](file://backend/app/models/dataset.py#L24-L51)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [database.py:13-21](file://backend/app/core/database.py#L13-L21)

**Section sources**
- [database.md:80-85](file://database.md#L80-L85)

## Performance Considerations
- RecognitionHistory:
  - Indexing strategies: consider indexes on mode, model_version, and created_at for analytics queries.
  - Top-5 JSONB snapshots may grow; ensure appropriate storage and retrieval efficiency.
- UploadLog:
  - Frequent inserts per pipeline step; batch logging where possible.
  - Query patterns typically filter by dataset_id and order by logged_at; index dataset_id and logged_at.
- AppConfig:
  - Small table; frequent reads; cache at service startup or use short TTL caching.
  - Updates should be infrequent; consider write throttling and audit logging.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- RecognitionHistory:
  - Missing result_qari_id: Verify recognition logic sets null when no match; check confidence thresholds from AppConfig.
  - Empty top5_json: Ensure snapshot generation runs before persisting.
- UploadLog:
  - Failed steps: Inspect message field for error details; correlate with pipeline logs.
  - Stalled pipelines: Check missing log entries; ensure each step writes a log record.
- AppConfig:
  - Incorrect thresholds: Validate keys exist and values are numeric where expected; refresh runtime settings.

Operational checks:
- Health endpoint verifies database connectivity; use to confirm backend readiness.
- Frontend API client retrieves upload logs; ensure correct dataset_id and endpoint paths.

**Section sources**
- [health.py:9-19](file://backend/app/api/health.py#L9-L19)
- [api.ts:121-124](file://frontend/lib/api.ts#L121-L124)
- [database.md:48-88](file://database.md#L48-L88)

## Conclusion
The supporting models—RecognitionHistory, UploadLog, and AppConfig—provide essential infrastructure for auditability, observability, and configurability in SawtQari. They enable robust analytics for recognition performance, transparent upload pipeline monitoring, and dynamic runtime configuration. Proper indexing, consistent logging, and careful configuration management will ensure reliable and scalable system operations.

[No sources needed since this section summarizes without analyzing specific files]