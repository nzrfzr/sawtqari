"""Konvensi error terpusat sesuai api.md §8.

Response error selalu berbentuk: {"error": {"code": "...", "message": "..."}}
dengan kode enum konsisten agar FE tidak perlu parsing string bebas.
"""
import enum

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ErrorCode(enum.StrEnum):
    INVALID_INPUT = "INVALID_INPUT"
    QARI_NOT_FOUND = "QARI_NOT_FOUND"
    DATASET_NOT_FOUND = "DATASET_NOT_FOUND"
    UNSUPPORTED_AUDIO_FORMAT = "UNSUPPORTED_AUDIO_FORMAT"
    DATASET_TOO_SHORT = "DATASET_TOO_SHORT"
    DATASET_TOO_SILENT = "DATASET_TOO_SILENT"
    DATASET_DUPLICATE = "DATASET_DUPLICATE"
    UPLOAD_PROCESSING_FAILED = "UPLOAD_PROCESSING_FAILED"
    # Fase 3 — recognition (mikrofon & YouTube)
    RECOGNITION_AUDIO_TOO_SHORT = "RECOGNITION_AUDIO_TOO_SHORT"
    RECOGNITION_PROCESSING_FAILED = "RECOGNITION_PROCESSING_FAILED"
    RECOGNITION_JOB_NOT_FOUND = "RECOGNITION_JOB_NOT_FOUND"
    YOUTUBE_INVALID_URL = "YOUTUBE_INVALID_URL"
    YOUTUBE_DOWNLOAD_FAILED = "YOUTUBE_DOWNLOAD_FAILED"
    # Keputusan O2/D32 — login admin untuk halaman manajemen
    AUTH_REQUIRED = "AUTH_REQUIRED"
    AUTH_INVALID_CREDENTIALS = "AUTH_INVALID_CREDENTIALS"


class ApiError(Exception):
    """Error domain yang dipetakan ke response {error: {code, message}}."""

    def __init__(self, code: ErrorCode, message: str, http_status: int = 400) -> None:
        self.code = code
        self.message = message
        self.http_status = http_status
        super().__init__(message)


async def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.http_status,
        content={"error": {"code": exc.code.value, "message": exc.message}},
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """HTTPException bawaan FastAPI pun dibungkus format envelope yang sama.

    Dipasang untuk `starlette.exceptions.HTTPException` (kelas induk) agar 404
    route tak dikenal juga ikut format envelope, bukan {"detail": ...} mentah.
    """
    code = ErrorCode.INVALID_INPUT
    if exc.status_code == 404:
        code = ErrorCode.DATASET_NOT_FOUND
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": code.value, "message": str(exc.detail)}},
    )
