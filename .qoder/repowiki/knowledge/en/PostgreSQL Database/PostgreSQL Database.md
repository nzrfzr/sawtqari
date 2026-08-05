---
kind: external_dependency
name: PostgreSQL Database
slug: postgresql
category: external_dependency
category_hints:
    - vendor_identity
scope:
    - '**'
---

Primary relational database for all metadata (qari, dataset, segments, embeddings, recognition history, app_config). Used via SQLAlchemy async engine with asyncpg driver. Docker Compose runs postgres:16-alpine container with persistent volume at /var/lib/postgresql/data. Connection configured through DATABASE_URL environment variable in backend service.