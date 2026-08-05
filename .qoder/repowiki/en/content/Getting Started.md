# Getting Started

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [docker-compose.yml](file://docker-compose.yml)
- [backend/Dockerfile](file://backend/Dockerfile)
- [frontend/Dockerfile](file://frontend/Dockerfile)
- [backend/requirements.txt](file://backend/requirements.txt)
- [backend/pyproject.toml](file://backend/pyproject.toml)
- [frontend/package.json](file://frontend/package.json)
- [backend/app/core/config.py](file://backend/app/core/config.py)
- [backend/app/main.py](file://backend/app/main.py)
- [backend/app/api/health.py](file://backend/app/api/health.py)
- [backend/app/core/database.py](file://backend/app/core/database.py)
- [backend/alembic.ini](file://backend/alembic.ini)
- [backend/alembic/env.py](file://backend/alembic/env.py)
- [architecture.md](file://architecture.md)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Prerequisites](#prerequisites)
3. [Project Structure](#project-structure)
4. [Installation with Docker Compose](#installation-with-docker-compose)
5. [Development Environment Setup](#development-environment-setup)
6. [First-Time Configuration](#first-time-configuration)
7. [Basic Usage Examples](#basic-usage-examples)
8. [Architecture Overview](#architecture-overview)
9. [Dependency Analysis](#dependency-analysis)
10. [Performance Considerations](#performance-considerations)
11. [Troubleshooting Guide](#troubleshooting-guide)
12. [Verification Steps](#verification-steps)
13. [Conclusion](#conclusion)

## Introduction
SawtQari is a personal web application for speaker recognition (identifying the Qari from voice). It provides an Islamic-themed UI with dark and light modes, a FastAPI backend, and a Next.js frontend. The project is designed to run on a single machine using Docker Compose, making it ideal for home servers or personal development environments.

This guide helps you set up the environment, install dependencies, initialize the database, start the application, and verify that everything works. It also includes troubleshooting tips and verification steps suitable for beginners while providing enough technical depth for experienced developers.

**Section sources**
- [README.md:1-25](file://README.md#L1-L25)

## Prerequisites
Before starting, ensure your system has the following installed:
- Docker Engine and Docker Compose (v2)
- Python 3.11+ (for local development only; containerized runtime uses Python 3.12)
- Node.js 20.x (for local development only; containerized runtime uses Node 20)
- PostgreSQL client tools are optional if you need to connect directly to the DB outside containers

Notes:
- The backend requires Python >= 3.11 as declared in the project configuration.
- The frontend uses Next.js 14 with Node 20 for building and running.

**Section sources**
- [backend/pyproject.toml:1-20](file://backend/pyproject.toml#L1-L20)
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)
- [frontend/package.json:1-29](file://frontend/package.json#L1-L29)

## Project Structure
The repository is organized into two main services:
- Backend (FastAPI): API endpoints, database integration, migrations, and core settings
- Frontend (Next.js): Web UI and client-side logic
- Shared orchestration via Docker Compose for Postgres, Backend, and Frontend

```mermaid
graph TB
subgraph "Docker Services"
FE["Frontend (Next.js)<br/>Port 3000"]
BE["Backend (FastAPI)<br/>Port 8000"]
DB["PostgreSQL 16<br/>Port 5432"]
end
FE --> |"HTTP /api"| BE
BE --> |"Async SQLAlchemy + asyncpg"| DB
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

**Section sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Installation with Docker Compose
Follow these steps to run SawtQari locally using Docker Compose:

1. Clone the repository and navigate to the project root.
2. Ensure Docker and Docker Compose are running.
3. Start all services:
   - Run: docker compose up --build
   - This will build the backend and frontend images, create volumes, and start Postgres, Backend, and Frontend.
4. Wait until all services report healthy status.

What happens during startup:
- Postgres starts and becomes healthy.
- Backend runs Alembic migrations automatically before starting the server.
- Frontend builds and serves the Next.js app.

Ports exposed:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

Environment variables used by default:
- POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB
- DATABASE_URL for backend
- NEXT_PUBLIC_API_URL for frontend build-time config
- INTERNAL_API_URL for backend-facing calls inside containers

**Section sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/Dockerfile:1-13](file://backend/Dockerfile#L1-L13)
- [frontend/Dockerfile:1-25](file://frontend/Dockerfile#L1-L25)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

## Development Environment Setup
If you prefer to develop locally without containers:

Backend (Python):
- Install Python 3.11+ and pip.
- Create a virtual environment and activate it.
- Install dependencies: pip install -r requirements.txt
- Configure environment variables (DATABASE_URL, CORS origins, FAISS index directory).
- Run migrations: alembic upgrade head
- Start the server: uvicorn app.main:app --reload

Frontend (Node.js):
- Install Node.js 20.x.
- Navigate to the frontend directory.
- Install dependencies: npm install
- Set NEXT_PUBLIC_API_URL to point to your backend URL.
- Start dev server: npm run dev

Notes:
- The backend uses FastAPI and Uvicorn.
- The frontend uses Next.js with Tailwind CSS and TypeScript.

**Section sources**
- [backend/requirements.txt:1-7](file://backend/requirements.txt#L1-L7)
- [backend/app/main.py:1-21](file://backend/app/main.py#L1-L21)
- [frontend/package.json:1-29](file://frontend/package.json#L1-L29)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)

## First-Time Configuration
Key configuration points:
- Database connection string (DATABASE_URL) must be valid and reachable.
- CORS origins should include the frontend URL when running locally.
- FAISS index directory path should exist and be writable.

Defaults provided by the application:
- App name, database URL, CORS origins, and FAISS index directory are defined in the settings module.
- Docker Compose sets environment variables for Postgres credentials and URLs.

To customize:
- Override environment variables via .env file or Docker Compose environment sections.
- Adjust CORS origins if your frontend runs on a different host/port.

**Section sources**
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Basic Usage Examples
After starting the application:
- Open http://localhost:3000 in your browser to access the frontend.
- Use the health endpoint to verify backend connectivity: GET http://localhost:8000/health or http://localhost:8000/api/health.

Expected responses:
- Health endpoint returns a JSON object indicating service status and database connectivity.

Future features (as per architecture):
- Upload dataset audio files for training embeddings.
- Recognize speakers via microphone input or YouTube links.
- View recognition history and manage Qari metadata.

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [architecture.md:1-150](file://architecture.md#L1-L150)

## Architecture Overview
SawtQari follows a modular monolithic architecture deployed via Docker Compose:
- Frontend (Next.js) handles UI, recording, uploads, and dashboard interactions.
- Backend (FastAPI) exposes REST endpoints, validates inputs, and delegates business logic to services and workers.
- PostgreSQL stores metadata and recognition history.
- FAISS vector index enables fast similarity search for speaker embeddings.

```mermaid
sequenceDiagram
participant User as "User Browser"
participant FE as "Frontend (Next.js)"
participant BE as "Backend (FastAPI)"
participant DB as "PostgreSQL"
User->>FE : Open http : //localhost : 3000
FE->>BE : GET /api/health
BE->>DB : SELECT 1
DB-->>BE : OK
BE-->>FE : {"status" : "ok","database" : "ok"}
FE-->>User : Display health status
```

**Diagram sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Dependency Analysis
The application components have clear separation of concerns:
- Frontend depends on the backend API for data and operations.
- Backend depends on PostgreSQL for persistence and uses async SQLAlchemy for non-blocking queries.
- Migrations are managed by Alembic and executed at startup.

```mermaid
graph LR
FE["Frontend (Next.js)"] --> BE["Backend (FastAPI)"]
BE --> DB["PostgreSQL"]
BE --> ALEMBIC["Alembic Migrations"]
ALEMBIC --> DB
```

**Diagram sources**
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)
- [backend/alembic/env.py:1-68](file://backend/alembic/env.py#L1-L68)
- [backend/app/core/database.py:1-21](file://backend/app/core/database.py#L1-L21)

**Section sources**
- [architecture.md:1-150](file://architecture.md#L1-L150)
- [backend/alembic.ini:1-40](file://backend/alembic.ini#L1-L40)

## Performance Considerations
- Use asynchronous database connections (asyncpg) to handle concurrent requests efficiently.
- Persist FAISS index files in Docker volumes to avoid rebuilding indexes on restarts.
- Keep request handlers thin and delegate heavy processing to background workers or services.
- Monitor logs via Docker Compose for quick debugging and performance insights.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection errors: Verify DATABASE_URL format and credentials match Postgres configuration.
- CORS errors: Ensure CORS origins include your frontend URL.
- Migration failures: Check Alembic configuration and ensure models are imported correctly.
- Port conflicts: Confirm ports 3000 and 8000 are not in use by other applications.
- Health check failing: Inspect backend logs and verify Postgres is healthy.

Useful commands:
- docker compose logs -f backend
- docker compose logs -f postgres
- docker compose ps to check service status

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [backend/app/core/config.py:1-22](file://backend/app/core/config.py#L1-L22)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Verification Steps
Confirm your setup is working correctly:
1. Access the frontend at http://localhost:3000.
2. Call the health endpoint: GET http://localhost:8000/health or http://localhost:8000/api/health.
3. Verify the response indicates both service and database status as "ok".
4. Check Docker Compose logs for any errors or warnings.

Expected behavior:
- Frontend loads successfully.
- Health endpoint returns a JSON object with status fields.
- No error messages in Docker logs.

**Section sources**
- [backend/app/api/health.py:1-19](file://backend/app/api/health.py#L1-L19)
- [docker-compose.yml:1-52](file://docker-compose.yml#L1-L52)

## Conclusion
You now have SawtQari running locally with Docker Compose. The setup includes a FastAPI backend, Next.js frontend, and PostgreSQL database. Use the health endpoint to verify connectivity and explore the UI to interact with future features like dataset uploads and speaker recognition. For development, you can run services locally using Python and Node.js as described in the development setup section.

[No sources needed since this section summarizes without analyzing specific files]