from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.auth import router as auth_router
from app.api.config import router as config_router
from app.api.dashboard import router as dashboard_router
from app.api.datasets import router as datasets_router
from app.api.errors import ApiError, api_error_handler, http_exception_handler
from app.api.health import router as health_router
from app.api.qari import router as qari_router
from app.api.recognition import router as recognition_router
from app.core.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Konvensi error terpusat (api.md §8). Kelas induk Starlette dipakai agar 404
# route tak dikenal pun ikut format envelope.
app.add_exception_handler(ApiError, api_error_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

# Endpoint dipublikasikan di bawah prefix /api (api.md), alias /health di root
# untuk kemudahan probe Docker/healthcheck.
app.include_router(health_router, prefix="/api")
app.include_router(health_router)
app.include_router(auth_router, prefix="/api")
app.include_router(qari_router, prefix="/api")
app.include_router(datasets_router, prefix="/api")
app.include_router(recognition_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(config_router, prefix="/api")
