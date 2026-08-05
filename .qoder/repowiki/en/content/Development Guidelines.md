# Development Guidelines

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [agent.md](file://agent.md)
- [architecture.md](file://architecture.md)
- [api.md](file://api.md)
- [docker-compose.yml](file://docker-compose.yml)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/pyproject.toml](file://backend/pyproject.toml)
- [frontend/package.json](file://frontend/package.json)
- [frontend/.eslintrc.json](file://frontend/.eslintrc.json)
- [frontend/.prettierrc](file://frontend/.prettierrc)
- [frontend/app/layout.tsx](file://frontend/app/layout.tsx)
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
10. Appendices

## Introduction
This document provides comprehensive development guidelines for contributing to SawtQari, covering coding standards for the Python FastAPI backend and TypeScript Next.js frontend, Git workflow, environment setup, debugging, testing, feature lifecycle, AI agent conventions, performance, security, accessibility, and contribution templates. It consolidates repository conventions and operational guidance so contributors can work consistently across the monorepo.

## Project Structure
SawtQari is a modular monolith deployed via Docker Compose with separate services for Frontend (Next.js), Backend (FastAPI), Worker (async jobs), PostgreSQL, and optional Redis. The project emphasizes clear separation between thin API routes, business logic in services, isolated ML layer, and persistent storage for FAISS and PostgreSQL.

```mermaid
graph TB
subgraph "Frontend"
FE["Next.js App Router<br/>Components & Pages"]
end
subgraph "Backend"
API["FastAPI Routes<br/>(/api)"]
SVC["Services<br/>(audio, embedding, voting)"]
WKR["Workers<br/>(dataset upload, recognition)"]
end
subgraph "ML Layer"
ML["SpeechBrain ECAPA-TDNN<br/>EmbeddingModel interface"]
end
subgraph "Storage"
PG["PostgreSQL"]
FAISS["FAISS Index<br/>(per model_version)"]
end
FE --> API
API --> SVC
API --> WKR
SVC --> ML
SVC --> FAISS
SVC --> PG
WKR --> ML
WKR --> FAISS
WKR --> PG
```

**Diagram sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)

**Section sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Core Components
- Backend (FastAPI): Thin routers, Pydantic validation, async endpoints, error handling, configuration via settings.
- Frontend (Next.js): Server components for data fetching, client components for interactivity, Tailwind styling, strict TypeScript types.
- Workers: Background tasks for dataset upload and YouTube recognition to avoid blocking requests.
- ML Layer: Isolated embedding model wrapper with versioning; easy to swap models without touching other layers.
- Storage: PostgreSQL for metadata and history; FAISS for vector similarity search with per-model index.

Key implementation anchors:
- Application entrypoint and CORS middleware: [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- Settings and env loading: [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- Health endpoint probing DB: [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- Frontend root layout and theme initialization: [frontend/app/layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- Frontend home page health status display: [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

**Section sources**
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [frontend/app/layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

## Architecture Overview
The system follows a layered architecture:
- Frontend communicates over REST with the FastAPI API layer.
- FastAPI delegates business logic to services and long-running jobs to workers.
- ML operations are encapsulated behind a stable interface to allow model swapping.
- Data persistence uses PostgreSQL for relational data and FAISS for vector similarity.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "FastAPI"
participant SVC as "Recognition Service"
participant ML as "EmbeddingModel"
participant FAISS as "FAISS Index"
participant PG as "PostgreSQL"
FE->>API : POST /recognition/microphone
API->>SVC : preprocess + segment
SVC->>ML : embed(audio_segment)
ML-->>SVC : embedding vector
SVC->>FAISS : query top-K
FAISS-->>SVC : candidates
SVC->>SVC : voting + threshold
SVC->>PG : save history
SVC-->>API : result + top5
API-->>FE : JSON response
```

**Diagram sources**
- [api.md:69-104](file://api.md#L69-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

**Section sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)
- [api.md:1-159](file://api.md#L1-L159)

## Detailed Component Analysis

### Backend Coding Standards (Python/FastAPI)
- Formatting and linting: Black and Ruff configured with line length 100 and selected rule sets.
- Type hints required on all public functions.
- Pydantic schemas separate from SQLAlchemy models; never expose DB models directly in API responses.
- Endpoints should be async unless there is a strong reason not to.
- Error handling: Use HTTPException with clear messages; avoid leaking stack traces.

Configuration anchors:
- Linting/formatting and pytest config: [backend/pyproject.toml:1-20](file://backend/pyproject.toml#L1-L20)

Operational anchors:
- App creation, CORS, router inclusion: [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- Settings via pydantic-settings with env file support: [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- Health check probing DB connection: [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)

**Section sources**
- [backend/pyproject.toml:1-20](file://backend/pyproject.toml#L1-L20)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)

### Frontend Coding Standards (TypeScript/Next.js)
- Functional components and hooks only; no class components.
- Server Components for data fetching; Client Components for interactivity (upload, recorder).
- Explicit API types in types/; avoid any.
- Styling exclusively via Tailwind utility classes and design tokens; do not hardcode hex colors in components.

Tooling anchors:
- Scripts and dependencies: [frontend/package.json:1-29](file://frontend/package.json#L1-L29)
- ESLint extends Next core web vitals: [frontend/.eslintrc.json:1-4](file://frontend/.eslintrc.json#L1-L4)
- Prettier rules (semi, quotes, trailing comma, print width): [frontend/.prettierrc:1-7](file://frontend/.prettierrc#L1-L7)

UI anchors:
- Root layout with theme script and structure: [frontend/app/layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- Home page demonstrating health status UI: [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

**Section sources**
- [frontend/package.json:1-29](file://frontend/package.json#L1-L29)
- [frontend/.eslintrc.json:1-4](file://frontend/.eslintrc.json#L1-L4)
- [frontend/.prettierrc:1-7](file://frontend/.prettierrc#L1-L7)
- [frontend/app/layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [frontend/app/page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

### AI Agent Conventions (agent.md)
- Always consult planning.md to know current phase; do not implement future features prematurely.
- Tech stack must remain as defined unless justified; large dependency changes require explicit reasoning.
- Maintain folder structure discipline: thin routes, business logic in services, isolated ML layer.
- Backend: black/ruff, type hints, Pydantic schemas, async endpoints, safe error handling.
- Frontend: functional components/hooks, server/client component split, explicit types, Tailwind-only styling.
- Domain rules:
  - Do not persist raw audio after pipeline completion.
  - Model must be swappable via config and versioned embeddings.
  - FAISS delete via IndexIDMap remove_ids, not rebuild.
  - Confidence thresholds configurable; single source of truth.
  - Voting mechanism follows PRD specification.
  - Upload/recognition must be async.
- Prohibited: complex auth, premature scaling, redistributing downloaded videos, unapproved AI libraries.
- Local verification commands via docker compose and tests.

**Section sources**
- [agent.md:1-125](file://agent.md#L1-L125)

### API Workflow and Contracts
- Base URL: http://localhost:8000/api
- Health endpoint at both /api/health and /health for probes.
- Qari CRUD endpoints with pagination and search.
- Dataset endpoints returning async job IDs and status polling.
- Recognition endpoints for microphone and YouTube modes with confidence thresholds and top-5 results.
- History and dashboard summary endpoints.
- Config endpoints for runtime thresholds and active model version.
- Standardized error format with consistent codes.

**Section sources**
- [api.md:1-159](file://api.md#L1-L159)

### Data Flow: Dataset Upload
```mermaid
flowchart TD
Start(["User uploads audio"]) --> CreateJob["Create dataset record<br/>status=pending"]
CreateJob --> Enqueue["Enqueue worker job"]
Enqueue --> Preprocess["Convert to WAV<br/>Normalize"]
Preprocess --> Validate{"Quality valid?"}
Validate --> |No| Fail["Set status=failed<br/>Log failure_reason"]
Validate --> |Yes| VAD["VAD segmentation"]
VAD --> Embed["Generate embeddings<br/>(model_version)"]
Embed --> SaveIndex["Append to FAISS index"]
SaveIndex --> SaveMeta["Persist segments metadata"]
SaveMeta --> Cleanup["Delete raw audio"]
Cleanup --> Done["Update status=done"]
Fail --> End(["End"])
Done --> End
```

**Diagram sources**
- [architecture.md:73-88](file://architecture.md#L73-L88)
- [api.md:41-66](file://api.md#L41-L66)

**Section sources**
- [architecture.md:73-88](file://architecture.md#L73-L88)
- [api.md:41-66](file://api.md#L41-L66)

### Data Flow: Recognition (Microphone)
```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "FastAPI"
participant SVC as "Recognition Service"
participant ML as "EmbeddingModel"
participant FAISS as "FAISS"
participant PG as "PostgreSQL"
FE->>API : POST /recognition/microphone (audio blob)
API->>SVC : preprocess + segment
SVC->>ML : embed each segment
ML-->>SVC : vectors
SVC->>FAISS : query top-K
FAISS-->>SVC : candidates
SVC->>SVC : voting + threshold
SVC->>PG : save history
SVC-->>API : result + top5
API-->>FE : JSON response
```

**Diagram sources**
- [api.md:71-104](file://api.md#L71-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

**Section sources**
- [api.md:71-104](file://api.md#L71-L104)
- [architecture.md:90-118](file://architecture.md#L90-L118)

## Dependency Analysis
- Frontend depends on Next.js, React, Tailwind, ESLint, Prettier, TypeScript.
- Backend depends on FastAPI, Pydantic, SQLAlchemy, asyncpg, Alembic, FAISS, SpeechBrain/PyTorch.
- Docker Compose orchestrates services with persistent volumes for Postgres and FAISS index.

```mermaid
graph LR
FE["Frontend (Next.js)"] --> API["Backend (FastAPI)"]
API --> DB["PostgreSQL"]
API --> FAISS["FAISS Index"]
API --> ML["ML Layer (SpeechBrain)"]
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [architecture.md:1-150](file://architecture.md#L1-L150)

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [architecture.md:1-150](file://architecture.md#L1-L150)

## Performance Considerations
- Keep route handlers thin; offload heavy processing to services and workers.
- Use async endpoints and background jobs to prevent request timeouts.
- Cache frequently accessed metadata where appropriate; avoid caching large audio or embeddings.
- Optimize FAISS queries by selecting appropriate K and using ID-based deletion instead of rebuilding indexes.
- Limit YouTube sampling duration via configuration to control processing time.
- Log structured JSON to stdout for observability; use database audit tables for traceability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health checks:
  - Verify /health returns OK and database status.
  - Ensure CORS origins include the frontend origin.
- Database connectivity:
  - Confirm DATABASE_URL and credentials match docker-compose environment variables.
  - Run migrations before starting the backend.
- Frontend connectivity:
  - Check NEXT_PUBLIC_API_URL and INTERNAL_API_URL in docker-compose args/env.
  - Inspect browser console for network errors when calling /health.
- Worker issues:
  - Monitor logs for failed preprocessing steps and failure_reason fields.
  - Ensure raw audio cleanup occurs after successful pipelines.
- FAISS index:
  - Persist index volume across restarts.
  - Use remove_ids for deletions to avoid full rebuilds.

**Section sources**
- [backend/app/api/health.py:1-20](file://backend/app/api/health.py#L1-L20)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [api.md:1-159](file://api.md#L1-L159)

## Conclusion
These guidelines consolidate the repository’s coding standards, workflows, and operational practices. By following them, contributors can maintain consistency, ensure reliability, and deliver features efficiently while preserving backward compatibility and adhering to domain-specific constraints.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Environment Setup and Local Testing
- Initial setup:
  - Build and start services: docker compose up --build
  - Run migrations: docker compose exec backend alembic upgrade head
  - Run backend tests: docker compose exec backend pytest
  - Frontend dev mode: cd frontend && npm run dev
- Configuration:
  - Backend settings via .env and pydantic-settings.
  - Frontend API URLs via build args and environment variables.

**Section sources**
- [agent.md:98-112](file://agent.md#L98-L112)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

### Git Workflow and Branching Strategy
- Branch naming:
  - feature/<short-description>
  - fix/<short-description>
  - docs/<short-description>
  - refactor/<short-description>
- Commit message convention:
  - Short, descriptive, imperative mood.
  - Scope prefix optional (e.g., backend:, frontend:).
  - Reference related issue or planning item when applicable.
- Pull Request process:
  - Link to planning.md items and related issues.
  - Include test results and screenshots if UI changes.
  - Ensure linters pass (ruff/black for backend, next lint/prettier for frontend).
- Code review checklist:
  - Follows coding standards and naming patterns.
  - Async endpoints and proper error handling.
  - No hardcoded thresholds or model names.
  - FAISS deletion uses remove_ids.
  - Raw audio cleanup verified.
  - Tests updated and passing.

[No sources needed since this section provides general guidance]

### Adding New Features
- Start from planning.md to identify the current phase and requirements.
- Define API contracts in api.md if new endpoints are needed.
- Implement thin routes, move logic to services, isolate ML interactions.
- Add migration if schema changes are required.
- Update frontend types and components accordingly.
- Write tests and verify locally with docker compose.
- Submit PR with description, rationale, and evidence of functionality.

**Section sources**
- [agent.md:1-125](file://agent.md#L1-L125)
- [api.md:1-159](file://api.md#L1-L159)

### Modifying Existing Functionality
- Identify affected components and update interfaces carefully.
- Preserve backward compatibility where possible; deprecate gradually.
- Update configuration keys and document changes.
- Ensure FAISS operations remain efficient and correct.
- Re-run tests and validate health checks.

[No sources needed since this section provides general guidance]

### Maintaining Backward Compatibility
- Avoid breaking changes to API payloads; add new fields optionally.
- Version model versions explicitly and keep old indices until migration completes.
- Provide migration scripts for schema changes.
- Communicate changes clearly in PR descriptions.

[No sources needed since this section provides general guidance]

### Security Best Practices
- Single-user authentication minimalism; consider basic auth or session token if exposed beyond localhost.
- Rate limiting on recognition endpoints to prevent abuse.
- Do not expose FAISS index or database connections directly.
- Validate and sanitize inputs; return standardized error formats.

**Section sources**
- [architecture.md:146-150](file://architecture.md#L146-L150)
- [api.md:149-159](file://api.md#L149-L159)

### Accessibility Requirements
- Use semantic HTML and ARIA attributes where necessary.
- Ensure sufficient color contrast and keyboard navigation.
- Provide text alternatives for media and status indicators.
- Respect user preferences (e.g., dark/light mode) and avoid flashing themes.

**Section sources**
- [frontend/app/layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)

### Templates

- Commit Message Template
  - <type>(<scope>): <subject>
  - Body: describe changes, rationale, and impact
  - Footer: references to issues/planning items

- Pull Request Template
  - Title: concise summary
  - Description: motivation, changes, testing notes
  - Checklist: linters, tests, docs, migrations
  - Screenshots (if UI changes)

- Issue Report Template
  - Summary
  - Steps to reproduce
  - Expected behavior
  - Actual behavior
  - Environment details
  - Logs and attachments

[No sources needed since this section provides general guidance]

### Contribution Workflow: Idea to Deployment
- Idea submission: open an issue describing the problem and proposed solution.
- Planning alignment: map to planning.md phases and priorities.
- Implementation: follow coding standards, write tests, update docs.
- Review: code review against checklist; iterate on feedback.
- Merge: ensure CI passes (lint/test) and documentation updated.
- Deployment: docker compose up; verify health checks and key flows.

**Section sources**
- [README.md:1-25](file://README.md#L1-L25)
- [agent.md:1-125](file://agent.md#L1-L125)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)