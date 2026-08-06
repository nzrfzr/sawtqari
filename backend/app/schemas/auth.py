"""Schemas autentikasi admin (keputusan O2/D32)."""
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class AuthStatus(BaseModel):
    """Status sesi — dipakai FE memutuskan proteksi halaman manajemen."""

    authenticated: bool
    username: str | None = None


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
