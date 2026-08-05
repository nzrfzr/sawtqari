# Machine Learning Layer

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [health.py](file://backend/app/api/health.py)
- [config.py](file://backend/app/core/config.py)
- [database.py](file://backend/app/core/database.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [qari.py](file://backend/app/models/qari.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [app_config.py](file://backend/app/models/app_config.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [0001_initial_schema.py](file://backend/alembic/versions/0001_initial_schema.py)
- [PRD.md](file://PRD.md)
- [planning.md](file://planning.md)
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
This document explains the machine learning layer for speaker recognition in SawtQari. It covers:
- Speaker recognition architecture using SpeechBrain’s ECAPA-TDNN model to generate voice embeddings
- Embedding generation and storage with FAISS IndexIDMap, organized per model version
- Confidence scoring and Top-5 candidate retrieval
- Voice Activity Detection (VAD), audio quality validation, and preprocessing pipelines
- Model versioning strategy, index management per model version, and migration approaches
- FAISS index optimization, performance tuning for large-scale similarity search, and memory management
- Model training considerations, evaluation metrics, and continuous improvement strategies
- Guidance on integrating new models and expanding recognition capabilities

The system targets personal-scale usage (dozens to hundreds of reciters, tens of thousands of embeddings) and is designed to run on a single machine without complex cloud infrastructure.

## Project Structure
The backend is a FastAPI application with SQLAlchemy models for metadata, Alembic migrations, and configuration via environment and runtime settings. The ML layer integrates with SpeechBrain for embedding extraction and FAISS for vector search.

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>main.py"]
B["Health API<br/>api/health.py"]
C["Config<br/>core/config.py"]
D["DB Engine & Session<br/>core/database.py"]
E["Models<br/>models/*.py"]
end
subgraph "ML Layer"
F["SpeechBrain ECAPA-TDNN"]
G["FAISS IndexIDMap<br/>per model_version"]
end
subgraph "Storage"
H["PostgreSQL<br/>metadata"]
I["FAISS Index Files<br/>./data/faiss"]
end
A --> B
A --> C
A --> D
A --> E
A --> F
F --> G
G --> I
E --> H
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)

## Core Components
- Qari: Represents a reciter identity with name, Arabic name, country, category, and photo URL.
- Dataset and DatasetSegment: Represent uploaded audio collections and their segments used for embedding.
- Embedding: Stores metadata for each vector, including mapping to FAISS ID and model version; vectors live in FAISS.
- RecognitionHistory: Records recognition results, confidence, Top-5 candidates, mode, input reference, and model version.
- AppConfig: Key-value store for runtime-configurable parameters such as confidence thresholds and active model version.
- UploadLog: Audit trail for upload pipeline steps.

Key responsibilities:
- Metadata persistence in PostgreSQL
- Versioned indexing in FAISS
- Recognition result tracking and auditability

**Section sources**
- [qari.py:1-34](file://backend/app/models/qari.py#L1-L34)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)
- [app_config.py:1-23](file://backend/app/models/app_config.py#L1-L23)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)

## Architecture Overview
The ML pipeline consists of two main flows: dataset ingestion (embedding generation) and recognition (query processing).

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Worker as "Background Worker"
participant VAD as "Voice Activity Detection"
participant Model as "ECAPA-TDNN"
participant FAISS as "FAISS IndexIDMap"
participant DB as "PostgreSQL"
Note over Client,DB : Dataset Ingestion Flow
Client->>API : Upload audio
API->>Worker : Enqueue job
Worker->>VAD : Segment audio into speech regions
VAD-->>Worker : Segments
Worker->>Model : Generate embeddings per segment
Model-->>Worker : Embeddings
Worker->>FAISS : Add vectors with IDs
Worker->>DB : Persist embedding metadata + logs
Worker-->>API : Job status updates
API-->>Client : Dashboard visibility
Note over Client,DB : Recognition Flow
Client->>API : Submit query (microphone or YouTube)
API->>Model : Generate query embedding
Model-->>API : Query embedding
API->>FAISS : Search top-K by similarity
FAISS-->>API : Candidate IDs + distances
API->>DB : Resolve qari metadata, compute voting
API-->>Client : Top-5 candidates + confidence
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [dataset.py:1-62](file://backend/app/models/dataset.py#L1-L62)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)
- [PRD.md:65-117](file://PRD.md#L65-L117)

## Detailed Component Analysis

### Speaker Recognition Architecture (ECAPA-TDNN + FAISS)
- Model: SpeechBrain ECAPA-TDNN pretrained for speaker verification/embedding.
- Embedding Generation: Each audio segment produces a fixed-dimensional vector.
- Vector Storage: FAISS IndexIDMap stores vectors with explicit integer IDs mapped to PostgreSQL rows.
- Versioning: Separate FAISS indices per model_version; metadata includes model_version.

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
+string failure_reason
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
+bool is_active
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
class AppConfig {
+string key PK
+string value
+datetime updated_at
}
Qari ||--o{ Dataset : "has many"
Dataset ||--o{ DatasetSegment : "contains"
DatasetSegment ||--o{ Embedding : "produces"
RecognitionHistory --> Qari : "references"
```

**Diagram sources**
- [qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)

**Section sources**
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)

### Embedding Generation Process
Steps:
1. Audio normalization and conversion to WAV
2. Quality validation (duration, silence ratio, duplicate detection)
3. Voice Activity Detection (VAD) to segment speech regions
4. ECAPA-TDNN embedding extraction per segment
5. Store vectors in FAISS with unique integer IDs
6. Persist embedding metadata in PostgreSQL with model_version and active flag
7. Log pipeline steps and update dataset status

```mermaid
flowchart TD
Start(["Start Upload"]) --> Convert["Convert to WAV"]
Convert --> Normalize["Normalize Audio"]
Normalize --> Validate["Quality Validation<br/>Duration, Silence Ratio, Duplicate Check"]
Validate --> Vad["Voice Activity Detection (VAD)"]
Vad --> Segments["Create Segments"]
Segments --> Embed["Generate Embeddings (ECAPA-TDNN)"]
Embed --> FaissAdd["Add to FAISS IndexIDMap"]
FaissAdd --> PersistMeta["Persist Metadata in PostgreSQL"]
PersistMeta --> LogStep["Log Step Status"]
LogStep --> End(["Dataset Done"])
```

**Diagram sources**
- [PRD.md:65-117](file://PRD.md#L65-L117)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)

**Section sources**
- [PRD.md:65-117](file://PRD.md#L65-L117)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)

### Vector Similarity Search and Confidence Scoring
- FAISS IndexIDMap supports fast nearest neighbor search with explicit IDs.
- Search returns top-K candidates with distances/similarities.
- Confidence scoring uses configurable thresholds:
  - High confidence: ≥95%
  - Medium confidence: 85–94%
  - Low confidence: <85% (no match)
- Voting across multiple segments aggregates candidate scores to produce final Top-5 list.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Model as "ECAPA-TDNN"
participant FAISS as "FAISS IndexIDMap"
participant DB as "PostgreSQL"
Client->>API : Recognition request
API->>Model : Generate query embedding
Model-->>API : Query vector
API->>FAISS : search(query_vector, k=TopK)
FAISS-->>API : [(faiss_id, distance)]
API->>DB : Resolve qari metadata by faiss_id
API->>API : Compute confidence thresholds
API->>API : Aggregate votes across segments
API-->>Client : Top-5 candidates + confidence
```

**Diagram sources**
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [PRD.md:195-203](file://PRD.md#L195-L203)

**Section sources**
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [PRD.md:195-203](file://PRD.md#L195-L203)

### Model Versioning Strategy and Index Management
- Each embedding row includes model_version to support multiple model generations.
- FAISS indices are separated per model_version (e.g., ecapa-tdnn-v1).
- Active model version is stored in AppConfig and can be changed without downtime.
- Migration approach:
  - Build new index with new model in parallel
  - Validate accuracy and thresholds
  - Switch active_model_version in AppConfig
  - Optionally rebuild full index periodically to ensure consistency

```mermaid
flowchart TD
A["Current Active Model: v1"] --> B["Train/Load New Model: v2"]
B --> C["Rebuild FAISS Index for v2"]
C --> D["Validate Accuracy & Thresholds"]
D --> E{"Validation Pass?"}
E --> |Yes| F["Update active_model_version to v2"]
E --> |No| G["Rollback / Retrain v2"]
F --> H["Monitor & Periodic Rebuild"]
```

**Diagram sources**
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [PRD.md:161-170](file://PRD.md#L161-L170)

**Section sources**
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [PRD.md:161-170](file://PRD.md#L161-L170)

### Voice Activity Detection (VAD) and Preprocessing
- VAD segments audio into speech regions to improve embedding quality.
- Preprocessing includes normalization, format conversion, and quality checks.
- Minimum duration and silence ratio thresholds help filter low-quality inputs.
- Duplicate detection prevents redundant uploads.

```mermaid
flowchart TD
Input["Raw Audio"] --> Normalize["Normalize & Convert"]
Normalize --> QualityCheck["Quality Checks<br/>Duration, Silence Ratio, Duplication"]
QualityCheck --> Vad["VAD Segmentation"]
Vad --> Output["Segments Ready for Embedding"]
```

**Diagram sources**
- [PRD.md:65-117](file://PRD.md#L65-L117)

**Section sources**
- [PRD.md:65-117](file://PRD.md#L65-L117)

### Data Models and Schema
- Tables: qari, dataset, dataset_segment, embedding, recognition_history, app_config, upload_log.
- Embedding table maps FAISS IDs and enforces uniqueness; model_version separates indices.
- Recognition history captures mode, confidence, Top-5 candidates, and model version.

```mermaid
erDiagram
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
bool is_active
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
APP_CONFIG {
string key PK
string value
timestamp updated_at
}
UPLOAD_LOG {
uuid id PK
uuid dataset_id FK
string step
enum status
text message
timestamp logged_at
}
QARI ||--o{ DATASET : "owns"
DATASET ||--o{ DATASET_SEGMENT : "contains"
DATASET_SEGMENT ||--o{ EMBEDDING : "produces"
RECOGNITION_HISTORY ||--|| QARI : "references"
```

**Diagram sources**
- [qari.py:15-34](file://backend/app/models/qari.py#L15-L34)
- [dataset.py:24-62](file://backend/app/models/dataset.py#L24-L62)
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [app_config.py:9-23](file://backend/app/models/app_config.py#L9-L23)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)

**Section sources**
- [0001_initial_schema.py:104-202](file://backend/alembic/versions/0001_initial_schema.py#L104-L202)

## Dependency Analysis
- FastAPI app initializes CORS and includes routers.
- Configuration provides database URL, CORS origins, and FAISS index directory.
- Database engine and session factory enable async queries.
- Models define relationships and constraints.
- Migrations create tables and seed default config values.

```mermaid
graph TB
Main["main.py"] --> Health["api/health.py"]
Main --> Config["core/config.py"]
Main --> DB["core/database.py"]
DB --> Models["models/*"]
Models --> Alembic["alembic/versions/*"]
```

**Diagram sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [0001_initial_schema.py:104-202](file://backend/alembic/versions/0001_initial_schema.py#L104-L202)

**Section sources**
- [main.py:1-21](file://backend/app/main.py#L1-L21)
- [config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [0001_initial_schema.py:104-202](file://backend/alembic/versions/0001_initial_schema.py#L104-L202)

## Performance Considerations
- FAISS IndexIDMap enables efficient nearest neighbor search with explicit ID mapping.
- For personal scale (tens to hundreds of qari, tens of thousands of embeddings), CPU execution is sufficient.
- Memory management:
  - Keep FAISS index in memory during operation; reload from disk if needed.
  - Use periodic full rebuilds to maintain consistency and mitigate drift.
- Optimization tips:
  - Tune k (top-K) based on desired recall vs latency.
  - Batch embedding generation to reduce overhead.
  - Monitor FAISS index size and adjust memory allocation accordingly.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health check endpoint verifies database connectivity and service liveness.
- Upload logs track each pipeline step with status and messages for debugging.
- Common issues:
  - Database connection errors: check database_url and network access.
  - FAISS index not found: verify index directory and model_version.
  - Low confidence results: review thresholds and dataset quality.

**Section sources**
- [health.py:9-19](file://backend/app/api/health.py#L9-L19)
- [upload_log.py:21-37](file://backend/app/models/upload_log.py#L21-L37)

## Conclusion
The machine learning layer in SawtQari combines SpeechBrain’s ECAPA-TDNN for robust speaker embeddings with FAISS for scalable similarity search. The design emphasizes model versioning, clear separation of concerns, and operational simplicity for personal-scale deployments. With configurable thresholds, comprehensive logging, and structured data models, the system supports continuous improvement and easy integration of new models.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Integration Guidelines for New Models
- Load new model and validate on test set
- Build separate FAISS index with new model_version
- Run parallel validation against existing index
- Update active_model_version in AppConfig after validation
- Monitor recognition quality and adjust thresholds as needed

[No sources needed since this section provides general guidance]

### Evaluation Metrics and Continuous Improvement
- Track accuracy on held-out test sets
- Monitor confidence distribution and threshold effectiveness
- Collect user feedback and false positive/negative cases
- Fine-tune ECAPA-TDNN on domain-specific data if needed

[No sources needed since this section provides general guidance]