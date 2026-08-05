---
kind: external_dependency
name: Docker Compose Orchestration
slug: docker-compose
category: external_dependency
category_hints:
    - vendor_identity
scope:
    - '**'
---

Container orchestration for single-machine deployment. Defines three services: postgres (Alpine image), backend (FastAPI with auto-migration), and frontend (Next.js). Persistent volumes for PostgreSQL data and FAISS index files. Health checks ensure proper startup order. Environment variables configured via .env files.