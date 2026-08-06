# Job Queue Management

<cite>
**Referenced Files in This Document**
- [main.py](file://backend/app/main.py)
- [config.py](file://backend/app/core/config.py)
- [dataset.py](file://backend/app/models/dataset.py)
- [upload_log.py](file://backend/app/models/upload_log.py)
- [recognition.py](file://backend/app/models/recognition.py)
- [architecture.md](file://architecture.md)
- [api.md](file://api.md)
- [requirements.txt](file://backend/requirements.txt)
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
This document explains the job queue management system for SawtQari’s background processing, focusing on asynchronous jobs for dataset processing and recognition tasks. It covers how jobs are created, queued, executed, and monitored; how status and progress are tracked; and how message queuing strategies ensure reliable execution under concurrent workloads. It also provides examples of job creation patterns, configuration options, and scaling considerations for high volumes of dataset uploads and YouTube recognition requests.

## Project Structure
The backend is a modular FastAPI application with clear separation between API routes, models, and workers. The current codebase exposes endpoints that accept jobs asynchronously and returns immediate responses (e.g., 202 Accepted), while actual processing occurs in background workers. Dataset and recognition-related data models define statuses and audit trails used by the queue system.

```mermaid
graph TB
FE["Frontend (Next.js)"] --> API["FastAPI App<br/>Routes & Middleware"]
API --> DB["PostgreSQL"]
API --> Worker["Dataset Worker<br/>(Async Jobs)"]
Worker --> ML["ML Layer<br/>(Embeddings)"]
Worker --> FAISS["FAISS Index"]
Worker --> DB
```

**Diagram sources**
- [main.py:1-30](file://backend/app/main.py#L1-L30)
- [architecture.md:1-150](file://architecture.md#L1-L150)

**Section sources**
- [main.py:1-30](file://backend/app/main.py#L1-L30)
- [architecture.md:1-150](file://architecture.md#L1-L150)

## Core Components
- FastAPI Application: Initializes middleware, error handlers, and includes routers for health, qari, and datasets.
- Configuration: Centralized settings for app name, database URL, CORS origins, upload directory, and FAISS index directory.
- Data Models:
  - Dataset: Tracks dataset lifecycle states (pending, processing, done, failed), segment counts, timestamps, failure reasons, and audio hash for duplicate detection.
  - UploadLog: Audit trail per pipeline step (convert, normalize, validate, VAD, embedding, save_faiss) with success/failure status and messages.
  - RecognitionHistory: Stores recognition results including mode, input reference, matched qari, confidence, top-5 candidates, model version, and timestamp.

These components collectively enable asynchronous job creation, persistence of job state, and progress auditing.

**Section sources**
- [main.py:1-30](file://backend/app/main.py#L1-L30)
- [config.py:1-24](file://backend/app/core/config.py#L1-L24)
- [dataset.py:1-64](file://backend/app/models/dataset.py#L1-L64)
- [upload_log.py:1-37](file://backend/app/models/upload_log.py#L1-L37)
- [recognition.py:1-31](file://backend/app/models/recognition.py#L1-L31)

## Architecture Overview
SawtQari uses a monolithic modular architecture with separate containers for frontend, backend API, worker processes, PostgreSQL, and optionally Redis for job brokering. The worker executes background jobs for dataset uploads and YouTube recognition, interacting with the ML layer and FAISS index while persisting progress to PostgreSQL.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Queue as "Job Queue"
participant Worker as "Worker Process"
participant DB as "PostgreSQL"
participant ML as "ML Layer"
participant FAISS as "FAISS Index"
Client->>API : POST /qari/{id}/datasets (multipart)
API-->>Client : 202 { id, status : "pending" }
API->>Queue : Enqueue job (dataset_id, file_path, metadata)
Note over Queue : Broker (Redis or in-process)
Queue-->>Worker : Dispatch job
Worker->>DB : Update status="processing", create logs
Worker->>Worker : Convert, normalize, validate, VAD
Worker->>ML : Generate embeddings per segment
Worker->>FAISS : Save embeddings with model_version
Worker->>DB : Persist segments, update status="done"
Worker-->>Client : Progress via polling endpoint
```

**Diagram sources**
- [architecture.md:70-118](file://architecture.md#L70-L118)
- [api.md:48-66](file://api.md#L48-L66)

## Detailed Component Analysis

### Dataset Processing Job Lifecycle
The dataset upload job follows a defined pipeline: conversion, normalization, validation, voice activity detection (VAD), embedding generation, FAISS indexing, metadata persistence, and cleanup. Each step is audited via UploadLog entries, and the Dataset status transitions from pending to processing to done or failed.

```mermaid
flowchart TD
Start(["Job Created"]) --> Validate["Validate Input<br/>(duration, silence, duplicates)"]
Validate --> Valid{"Valid?"}
Valid --> |No| Fail["Set status=failed<br/>Record failure_reason"]
Valid --> |Yes| Convert["Convert to WAV"]
Convert --> Normalize["Normalize Audio"]
Normalize --> VAD["Voice Activity Detection"]
VAD --> Segments["Segment Audio"]
Segments --> Embed["Generate Embeddings"]
Embed --> SaveFAISS["Save to FAISS"]
SaveFAISS --> Persist["Persist Segments & Metadata"]
Persist --> Cleanup["Delete Raw Audio"]
Cleanup --> Done["Set status=done"]
Fail --> End(["End"])
Done --> End
```

**Diagram sources**
- [architecture.md:73-88](file://architecture.md#L73-L88)
- [dataset.py:17-40](file://backend/app/models/dataset.py#L17-L40)
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)

**Section sources**
- [architecture.md:73-88](file://architecture.md#L73-L88)
- [dataset.py:17-40](file://backend/app/models/dataset.py#L17-L40)
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)

### YouTube Recognition Job Flow
YouTube recognition is an async job initiated via API, returning a job ID for polling. The worker downloads audio, preprocesses, segments, generates embeddings, queries FAISS, performs voting, and stores results.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Queue as "Job Queue"
participant Worker as "Worker"
participant DB as "PostgreSQL"
participant ML as "ML Layer"
participant FAISS as "FAISS"
Client->>API : POST /recognition/youtube {url}
API-->>Client : 202 { job_id, status : "downloading" }
API->>Queue : Enqueue job (job_id, url)
Queue-->>Worker : Dispatch job
Worker->>Worker : Download audio (yt-dlp)
Worker->>Worker : Preprocess & segment
Worker->>ML : Generate embeddings
Worker->>FAISS : Query top-K
Worker->>DB : Save recognition_history
Worker-->>Client : Poll GET /recognition/youtube/{job_id} -> status updates
```

**Diagram sources**
- [api.md:92-103](file://api.md#L92-L103)
- [architecture.md:104-118](file://architecture.md#L104-L118)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)

**Section sources**
- [api.md:92-103](file://api.md#L92-L103)
- [architecture.md:104-118](file://architecture.md#L104-L118)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)

### Message Queuing Strategies
For personal-scale deployment, lightweight task queues like arq or RQ with Redis are recommended. Alternatively, FastAPI BackgroundTasks can be used for simple cases. Celery/Kafka are considered over-engineered unless justified by specific requirements.

```mermaid
graph LR
API["FastAPI Routes"] --> Queue["Job Queue (Redis/arq/RQ)"]
Queue --> Worker["Worker Processes"]
Worker --> DB["PostgreSQL"]
Worker --> ML["ML Layer"]
Worker --> FAISS["FAISS Index"]
```

**Diagram sources**
- [architecture.md:45-49](file://architecture.md#L45-L49)

**Section sources**
- [architecture.md:45-49](file://architecture.md#L45-L49)

### Status Tracking and Progress Monitoring
- Dataset status transitions: pending → processing → done/failed, with timestamps and failure reasons.
- UploadLog records each pipeline step with success/failure and messages.
- RecognitionHistory captures recognition results, confidence, top-5 candidates, and model version.
- Frontend polls endpoints for status updates (e.g., /datasets/{id}, /recognition/youtube/{job_id}).

**Section sources**
- [dataset.py:17-40](file://backend/app/models/dataset.py#L17-L40)
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)
- [recognition.py:17-31](file://backend/app/models/recognition.py#L17-L31)
- [api.md:52-66](file://api.md#L52-L66)
- [api.md:98-103](file://api.md#L98-L103)

## Dependency Analysis
The system relies on FastAPI for routing, SQLAlchemy/asyncpg for async database operations, and optional Redis for job brokering. Dependencies are declared in requirements.txt, ensuring consistent environment setup.

```mermaid
graph TB
FastAPI["FastAPI"] --> SQLAlchemy["SQLAlchemy + asyncpg"]
FastAPI --> Pydantic["Pydantic Settings"]
Worker["Worker"] --> SQLAlchemy
Worker --> ML["ML Library"]
Worker --> FAISS["FAISS"]
Optional["Optional: Redis (arq/RQ)"] --> Worker
```

**Diagram sources**
- [requirements.txt:1-10](file://backend/requirements.txt#L1-L10)
- [architecture.md:122-134](file://architecture.md#L122-L134)

**Section sources**
- [requirements.txt:1-10](file://backend/requirements.txt#L1-L10)
- [architecture.md:122-134](file://architecture.md#L122-L134)

## Performance Considerations
- Use async I/O for database operations and external services (e.g., yt-dlp).
- Segment audio processing to parallelize embedding generation where possible.
- Cache FAISS index per model version to avoid rebuilds.
- Implement rate limiting on recognition endpoints to prevent abuse.
- Monitor worker concurrency and scale horizontally by adding more worker processes.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Check UploadLog entries for failed steps during dataset processing.
- Review Dataset.failure_reason for detailed error messages.
- Use /datasets/{id}/logs to debug preprocessing stages.
- For YouTube jobs, poll status endpoints to track progress stages (downloading, analyzing, generating_embedding).
- Ensure PostgreSQL and FAISS index are accessible and not corrupted.

**Section sources**
- [upload_log.py:16-34](file://backend/app/models/upload_log.py#L16-L34)
- [dataset.py:32-40](file://backend/app/models/dataset.py#L32-L40)
- [api.md:64-66](file://api.md#L64-L66)
- [api.md:98-103](file://api.md#L98-L103)

## Conclusion
SawtQari’s job queue management system leverages asynchronous processing to handle dataset uploads and recognition tasks efficiently. With clear status tracking, audit trails, and scalable worker architecture, it supports high-volume operations while maintaining reliability and observability. Recommended queue strategies and scaling considerations ensure adaptability for personal to small-team deployments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Configuration Options:
  - Database URL: postgresql+asyncpg connection string.
  - Upload Directory: Temporary storage for uploaded audio files.
  - FAISS Index Directory: Persistent storage for vector indices.
  - CORS Origins: Allowed origins for cross-origin requests.

**Section sources**
- [config.py:11-21](file://backend/app/core/config.py#L11-L21)