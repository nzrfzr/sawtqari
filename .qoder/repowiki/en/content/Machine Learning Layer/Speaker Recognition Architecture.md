# Speaker Recognition Architecture

<cite>
**Referenced Files in This Document**
- [architecture.md](file://architecture.md)
- [api.md](file://api.md)
- [database.md](file://database.md)
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/core/config.py)
- [audio.py](file://backend/app/services/audio.py)
- [upload.py](file://backend/app/workers/upload.py)
- [datasets.py](file://backend/app/api/datasets.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [embedding.py](file://backend/app/models/embedding.py)
- [qari.py](file://backend/app/models/qari.py)
- [recognition.py](file://backend/app/models/recognition.py)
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
This document explains the speaker recognition architecture for SawtQari, focusing on how Quran reciter (Qari) identification is achieved using an ECAPA-TDNN model from SpeechBrain to generate voice embeddings. It details the embedding generation pipeline (audio preprocessing, feature extraction, and vector representation), confidence scoring algorithms, voting across multiple segments, and the relationships between Qari profiles, dataset segments, and generated embeddings. It also covers model loading, memory management, performance optimization, integration with the application’s API layer, and storage/retrieval of recognition results.

## Project Structure
SawtQari follows a modular monolith deployed via Docker Compose:
- Frontend (Next.js) handles UI and user interactions.
- Backend (FastAPI) exposes REST endpoints and orchestrates business logic.
- A worker processes uploads asynchronously.
- An ML layer encapsulates SpeechBrain ECAPA-TDNN for embedding generation.
- FAISS provides fast similarity search; PostgreSQL stores metadata and history.

```mermaid
graph TB
FE["Frontend (Next.js)"] --> API["FastAPI (API Layer)"]
API --> Worker["Dataset Worker"]
API --> Recog["Recognition Service"]
Recog --> ML["ML Layer (SpeechBrain ECAPA-TDNN)"]
Worker --> ML
ML --> FAISS["FAISS Index (per model_version)"]
Worker --> DB["PostgreSQL"]
API --> DB
Recog --> DB
```

**Diagram sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)

**Section sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)

## Core Components
- Audio preprocessing and segmentation: Converts audio formats, normalizes peaks, validates quality, and segments speech using energy-based VAD.
- Embedding generation: Uses SpeechBrain ECAPA-TDNN to produce fixed-dimensional vectors per segment.
- Vector indexing: FAISS index per active model version for fast similarity search.
- Confidence scoring and voting: Aggregates per-segment matches into a final Qari decision with Top-5 candidates.
- Data models: Qari, Dataset, DatasetSegment, Embedding, RecognitionHistory store metadata and results.

Key responsibilities:
- FastAPI routes orchestrate requests and delegate to services/workers.
- Worker runs upload pipeline and logs steps.
- Recognition service generates embeddings, queries FAISS, applies voting, and persists results.

**Section sources**
- [audio.py:1-206](file://backend/app/services/audio.py#L1-L206)
- [upload.py:1-151](file://backend/app/workers/upload.py#L1-L151)
- [datasets.py:1-110](file://backend/app/api/datasets.py#L1-L110)
- [dataset.py:1-64](file://backend/app/models/dataset.py#L1-L64)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [qari.py:1-42](file://backend/app/models/qari.py#L1-L42)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)

## Architecture Overview
The system integrates audio processing, ML embedding generation, vector search, and result aggregation:

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Worker as "Upload Worker"
participant Audio as "Audio Pipeline"
participant ML as "ECAPA-TDNN"
participant FAISS as "FAISS Index"
participant DB as "PostgreSQL"
Client->>API : POST /qari/{id}/datasets (multipart)
API->>DB : Create Dataset (status=pending)
API-->>Client : 202 Accepted {id, status}
API->>Worker : BackgroundTask process_dataset(id)
Worker->>Audio : convert_to_wav, normalize, assess_quality
Audio-->>Worker : samples + quality metrics
Worker->>Audio : detect_segments(samples)
Audio-->>Worker : list of segments
Worker->>ML : embed(segment_audio) per segment
ML-->>Worker : embedding vectors
Worker->>FAISS : add_with_ids(vectors, faiss_id)
Worker->>DB : persist segments + embeddings metadata
Worker-->>API : Done (status=done)
```

**Diagram sources**
- [datasets.py:47-78](file://backend/app/api/datasets.py#L47-L78)
- [upload.py:44-151](file://backend/app/workers/upload.py#L44-L151)
- [audio.py:57-206](file://backend/app/services/audio.py#L57-L206)
- [database.md:89-106](file://database.md#L89-L106)

**Section sources**
- [architecture.md:71-118](file://architecture.md#L71-L118)
- [api.md:48-66](file://api.md#L48-L66)

## Detailed Component Analysis

### Audio Preprocessing and Segmentation
Responsibilities:
- Convert various audio formats to WAV at 16kHz mono PCM.
- Normalize peak amplitude to avoid clipping and ensure consistent input scale.
- Validate duration and silence ratio; compute a coarse hash for duplicate detection.
- Segment audio into voiced regions using energy-based VAD with configurable thresholds.

Key functions and behaviors:
- Conversion uses ffmpeg asynchronously; errors are raised as structured API errors.
- RMS-based frame computation drives both quality assessment and VAD segmentation.
- Segments are split to respect minimum/maximum durations and ordered sequentially.

```mermaid
flowchart TD
Start(["Start"]) --> Convert["Convert to WAV (ffmpeg)"]
Convert --> Load["Load WAV samples"]
Load --> Normalize["Normalize peak amplitude"]
Normalize --> Assess["Assess quality (duration, silence ratio, hash)"]
Assess --> VAD["Detect segments via energy-based VAD"]
VAD --> Split["Split long segments to max duration"]
Split --> End(["Segments ready"])
```

**Diagram sources**
- [audio.py:57-206](file://backend/app/services/audio.py#L57-L206)

**Section sources**
- [audio.py:1-206](file://backend/app/services/audio.py#L1-L206)

### Embedding Generation with ECAPA-TDNN
Integration points:
- The ML layer wraps SpeechBrain ECAPA-TDNN to produce fixed-dimensional embeddings per audio segment.
- Each embedding is associated with a model_version to isolate indexes and enable safe upgrades.
- Embeddings are stored in FAISS with explicit IDs mapped to database rows.

Design notes:
- One FAISS index per model_version ensures compatibility during transitions.
- Embedding metadata includes qari_id denormalization for fast voting without joins.

```mermaid
classDiagram
class EmbeddingModel {
+embed(audio_segment, sample_rate) ndarray
+version() string
}
class Embedding {
+uuid id
+uuid segment_id
+uuid qari_id
+string model_version
+int faiss_id
+bool is_active
+datetime created_at
}
EmbeddingModel --> Embedding : "produces vectors stored under"
```

**Diagram sources**
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [architecture.md:53-63](file://architecture.md#L53-L63)

**Section sources**
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [architecture.md:53-63](file://architecture.md#L53-L63)

### FAISS Indexing and Search
Index design:
- Flat inner product index suitable for personal-scale datasets (tens of thousands).
- ID mapping via integer IDs aligned with embedding rows; one file per model_version.
- Operations include insert, remove (soft-delete), rebuild, and search returning top-K matches.

Search flow:
- Query vector from input segment → FAISS returns faiss_id and scores → join to PostgreSQL for Qari details.

```mermaid
flowchart TD
QV["Query Vector"] --> Search["index.search(k=5)"]
Search --> Results{"faiss_id + scores"}
Results --> Join["Join to PostgreSQL for Qari info"]
Join --> TopK["Top-K candidates"]
```

**Diagram sources**
- [database.md:89-106](file://database.md#L89-L106)

**Section sources**
- [database.md:89-106](file://database.md#L89-L106)

### Confidence Scoring and Voting Mechanism
Concept:
- For each input segment, FAISS returns candidate Qaris with similarity scores.
- Scores are aggregated across segments (e.g., weighted vote by segment length or count) to determine the final Qari and confidence.
- Top-5 candidates are recorded alongside matched segment counts for transparency.

Operational behavior:
- If final confidence falls below configured threshold, result_qari_id is null and UI shows “not found” message.
- Thresholds are configurable via app_config keys.

```mermaid
flowchart TD
SegEmbeddings["Per-segment embeddings"] --> FAISS["FAISS top-K per segment"]
FAISS --> Aggregate["Aggregate scores across segments"]
Aggregate --> Threshold{"Confidence >= threshold?"}
Threshold --> |Yes| Final["Select best Qari + confidence"]
Threshold --> |No| NullResult["result_qari_id = null"]
Final --> Record["Record Top-5 snapshot"]
NullResult --> Record
```

**Diagram sources**
- [api.md:71-90](file://api.md#L71-L90)
- [database.md:70-77](file://database.md#L70-L77)

**Section sources**
- [api.md:71-90](file://api.md#L71-L90)
- [database.md:70-77](file://database.md#L70-L77)

### Data Models and Relationships
Entities:
- Qari: profile with name, Arabic name, country, category, photo URL.
- Dataset: collection of audio recordings linked to a Qari, with status tracking.
- DatasetSegment: time-bounded slices derived from VAD.
- Embedding: vector metadata tied to a segment, Qari, and model_version.
- RecognitionHistory: records of recognition outcomes including confidence and Top-5 snapshots.

Relationships:
- Qari has many Datasets; Dataset has many Segments; Segment has one Embedding.
- RecognitionHistory references Qari and stores model_version used.

```mermaid
erDiagram
QARI {
uuid id PK
string name
string name_arabic
string country
enum category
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
string audio_hash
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
int faiss_id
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
QARI ||--o{ DATASET : "has many"
DATASET ||--o{ DATASET_SEGMENT : "contains"
DATASET_SEGMENT ||--|| EMBEDDING : "maps to"
QARI ||--o{ RECOGNITION_HISTORY : "results reference"
```

**Diagram sources**
- [qari.py:25-42](file://backend/app/models/qari.py#L25-L42)
- [dataset.py:24-64](file://backend/app/models/dataset.py#L24-L64)
- [embedding.py:11-30](file://backend/app/models/embedding.py#L11-L30)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)

**Section sources**
- [qari.py:1-42](file://backend/app/models/qari.py#L1-L42)
- [dataset.py:1-64](file://backend/app/models/dataset.py#L1-L64)
- [embedding.py:1-30](file://backend/app/models/embedding.py#L1-L30)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)

### Upload Pipeline Orchestration
Steps:
- Accept multipart upload, create Dataset record, save raw file temporarily.
- Convert to WAV, normalize, validate quality, detect duplicates via hash.
- Perform VAD segmentation, persist segments, stub embedding step (Fase 2).
- Clean up temporary files and set status to done.

```mermaid
sequenceDiagram
participant API as "Datasets Router"
participant Worker as "Upload Worker"
participant Audio as "Audio Pipeline"
participant DB as "PostgreSQL"
API->>DB : Insert Dataset (pending)
API-->>Client : 202 Accepted
API->>Worker : BackgroundTask(process_dataset)
Worker->>Audio : convert_to_wav
Worker->>Audio : load_wav + normalize_peak
Worker->>Audio : assess_quality + compute_audio_hash
Worker->>DB : Check duplicate by audio_hash
Worker->>Audio : detect_segments
Worker->>DB : Persist segments + update counts
Worker->>DB : Log steps (convert, normalize, validate, vad)
Worker->>DB : Set status=done
Worker-->>API : Cleanup temp files
```

**Diagram sources**
- [datasets.py:47-78](file://backend/app/api/datasets.py#L47-L78)
- [upload.py:44-151](file://backend/app/workers/upload.py#L44-L151)
- [audio.py:57-206](file://backend/app/services/audio.py#L57-L206)

**Section sources**
- [datasets.py:1-110](file://backend/app/api/datasets.py#L1-L110)
- [upload.py:1-151](file://backend/app/workers/upload.py#L1-L151)

### Recognition Flow (Microphone and YouTube)
Microphone:
- Receive audio blob, preprocess lightly, segment via VAD, generate embeddings per segment, query FAISS, aggregate votes, persist history.

YouTube:
- Async job downloads audio, samples segments if needed, then same pipeline as microphone.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Recognition Endpoint"
participant ML as "ECAPA-TDNN"
participant FAISS as "FAISS Index"
participant DB as "PostgreSQL"
Client->>API : POST /recognition/microphone (audio)
API->>ML : embed per segment
ML-->>API : vectors
API->>FAISS : search top-K per segment
FAISS-->>API : ids + scores
API->>API : Vote aggregation + confidence
API->>DB : Save RecognitionHistory
API-->>Client : Result + Top-5
```

**Diagram sources**
- [api.md:71-104](file://api.md#L71-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

**Section sources**
- [api.md:71-104](file://api.md#L71-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

## Dependency Analysis
Component coupling:
- FastAPI depends on routers for datasets and health; error handlers centralize responses.
- Worker depends on audio pipeline and database session; it does not contain ML logic directly but calls ML in Fase 2.
- ML layer is isolated to simplify swapping models; only interface matters.
- FAISS index is keyed by model_version; database holds metadata and history.

```mermaid
graph TB
Main["main.py"] --> Datasets["datasets.py"]
Main --> Health["health.py"]
Datasets --> Worker["upload.py"]
Worker --> Audio["audio.py"]
Worker --> DB["PostgreSQL"]
Recog["Recognition Service"] --> ML["ECAPA-TDNN"]
Recog --> FAISS["FAISS"]
Recog --> DB
```

**Diagram sources**
- [main.py:1-30](file://backend/app/main.py#L1-L30)
- [datasets.py:1-110](file://backend/app/api/datasets.py#L1-L110)
- [upload.py:1-151](file://backend/app/workers/upload.py#L1-L151)
- [audio.py:1-206](file://backend/app/services/audio.py#L1-L206)

**Section sources**
- [main.py:1-30](file://backend/app/main.py#L1-L30)
- [datasets.py:1-110](file://backend/app/api/datasets.py#L1-L110)
- [upload.py:1-151](file://backend/app/workers/upload.py#L1-L151)
- [audio.py:1-206](file://backend/app/services/audio.py#L1-L206)

## Performance Considerations
- Model loading: Load ECAPA-TDNN once at startup; reuse across requests to avoid repeated initialization overhead.
- Memory management: Keep FAISS index fully in memory for personal-scale data; periodically rebuild index to reconcile with DB state.
- Audio processing: Use efficient numpy operations for RMS frames and sliding windows; minimize disk I/O by streaming where possible.
- Concurrency: Offload heavy tasks to background workers; use async I/O for DB and subprocesses.
- Index strategy: Flat IP index is sufficient for tens of thousands of vectors; consider approximate methods only when scaling significantly.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing ffmpeg: Ensure ffmpeg is installed; conversion will fail otherwise.
- Unsupported audio format: Validate file extension against allowed set before upload.
- Too short or too silent audio: Adjust thresholds or re-record; quality checks enforce minimum duration and silence ratio.
- Duplicate audio detected: Hash collision indicates similar content; consider different recording conditions.
- No segments detected: VAD may need tuning; check silence gap and RMS thresholds.
- FAISS mismatch: Rebuild index from active embeddings to reconcile with DB state.

Operational tips:
- Inspect upload logs per dataset to trace failures.
- Monitor recognition_history for confidence trends and adjust thresholds via app_config.

**Section sources**
- [audio.py:48-55](file://backend/app/services/audio.py#L48-L55)
- [audio.py:119-145](file://backend/app/services/audio.py#L119-L145)
- [upload.py:141-151](file://backend/app/workers/upload.py#L141-L151)
- [database.md:100-106](file://database.md#L100-L106)

## Conclusion
SawtQari’s speaker recognition architecture combines robust audio preprocessing, SpeechBrain ECAPA-TDNN embeddings, and FAISS-based similarity search to identify Quran reciters accurately. The modular design isolates ML concerns, enables easy model swaps, and supports scalable indexing strategies. Confidence scoring and voting across segments provide reliable decisions, while PostgreSQL maintains comprehensive metadata and history. With careful memory management and performance tuning, the system delivers responsive recognition for personal-scale deployments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Configuration: Settings such as confidence thresholds and active model version are managed via app_config for runtime calibration.
- Deployment: Docker Compose defines services for frontend, backend, worker, and PostgreSQL; FAISS index persisted on volume.

**Section sources**
- [config.py:1-24](file://backend/app/core/config.py#L1-L24)
- [architecture.md:122-150](file://architecture.md#L122-L150)