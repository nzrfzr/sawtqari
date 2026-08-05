from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.datasets import router as datasets_router
from app.api.errors import ApiError, api_error_handler, http_exception_handler
from app.api.health import router as health_router
from app.api.qari import router as qari_router
from app.core.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Konvensi error terpusat (api.md §8)
app.add_exception_handler(ApiError, api_error_handler)
app.add_exception_handler(HTTPException, http_exception_handler)

# Endpoint dipublikasikan di bawah prefix /api (api.md), alias /health di root
# untuk kemudahan probe Docker/healthcheck.
app.include_router(health_router, prefix="/api")
app.include_router(health_router)
app.include_router(qari_router, prefix="/api")
app.include_router(datasets_router, prefix="/api")
