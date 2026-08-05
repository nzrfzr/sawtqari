"""Konvensi error terpusat sesuai api.md §8.

Response error selalu berbentuk: {"error": {"code": "...", "message": "..."}}
dengan kode enum konsisten agar FE tidak perlu parsing string bebas.
"""
import enum

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class ErrorCode(enum.StrEnum):
    INVALID_INPUT = "INVALID_INPUT"
    QARI_NOT_FOUND = "QARI_NOT_FOUND"
    DATASET_NOT_FOUND = "DATASET_NOT_FOUND"
    UNSUPPORTED_AUDIO_FORMAT = "UNSUPPORTED_AUDIO_FORMAT"
    DATASET_TOO_SHORT = "DATASET_TOO_SHORT"
    DATASET_TOO_SILENT = "DATASET_TOO_SILENT"
    DATASET_DUPLICATE = "DATASET_DUPLICATE"
    UPLOAD_PROCESSING_FAILED = "UPLOAD_PROCESSING_FAILED"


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


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """HTTPException bawaan FastAPI pun dibungkus format envelope yang sama."""
    code = ErrorCode.INVALID_INPUT
    if exc.status_code == 404:
        code = ErrorCode.DATASET_NOT_FOUND
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": code.value, "message": str(exc.detail)}},
    )
