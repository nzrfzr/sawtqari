---
kind: error_handling
name: Error Handling in SawtQari Platform
category: error_handling
scope:
    - '**'
source_files:
    - backend/app/api/health.py
    - backend/tests/test_health.py
    - frontend/lib/api.ts
    - frontend/app/page.tsx
    - frontend/app/layout.tsx
---

This repository implements a minimal, pragmatic error handling strategy across its FastAPI backend and Next.js frontend. There is no centralized error type hierarchy or custom exception classes; errors are handled locally where they occur.

**Backend (FastAPI)**
- The only explicit error handling lives in `backend/app/api/health.py`, which wraps the database probe in a `try/except Exception` block. Database connectivity failures are caught and translated into a simple `{"status": "ok", "database": "error"}` response so the health endpoint never leaks stack traces or raises HTTP exceptions — it always returns 200 with a status field.
- No global exception handlers, middleware, or custom FastAPI `HTTPException` usage has been found in the current codebase. Validation and business errors are not yet implemented because the application is still in Phase 0 (setup & foundation).
- Tests in `backend/tests/test_health.py` assert that `/health` always returns 200 and that the `database` field is either `"ok"` or `"error"`, enforcing the invariant that the probe must never fail the caller.

**Frontend (Next.js / TypeScript)**
- `frontend/lib/api.ts` performs a fetch to `/api/health` and throws a plain `Error` when `res.ok` is false, propagating the HTTP status code in the message.
- `frontend/app/page.tsx` catches this error with a bare `try/catch`, sets a user-facing Indonesian message (`"Backend tidak dapat dihubungi."`), and renders an offline status card. Network failures do not crash the page.
- `frontend/app/layout.tsx` uses a silent `catch (e) {}` around localStorage/theme initialization to avoid breaking page load on storage errors.
- Error display follows design.md §7: every status indicator includes descriptive text, not color alone.

**Architecture & Conventions Observed**
- Errors are handled close to the call site rather than propagated through a shared layer.
- User-facing surfaces never expose raw stack traces or internal details; failures are collapsed into simple status fields or localized messages.
- Health probes are designed to be resilient: they swallow exceptions and return a known-good JSON shape.
- There is no unified error taxonomy, logging framework, or structured error reporting in place yet — the project is intentionally minimal at this stage.