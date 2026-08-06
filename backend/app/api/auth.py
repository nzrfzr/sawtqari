"""Autentikasi admin — login/logout/status/ganti password (keputusan O2/D32).

Login hanya melindungi operasi MANAJEMEN (qari CUD, dataset, dashboard);
tools pengenalan & riwayat tetap terbuka untuk siapa saja.
"""
from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.errors import ApiError, ErrorCode
from app.core.database import get_db
from app.models.admin_user import AdminUser
from app.schemas.auth import AuthStatus, ChangePasswordRequest, LoginRequest
from app.services.auth import (
    COOKIE_NAME,
    SESSION_MAX_AGE_SECONDS,
    create_session,
    destroy_session,
    hash_password,
    session_username,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


async def require_admin(
    request: Request, session: AsyncSession = Depends(get_db)
) -> AdminUser:
    """Dependensi proteksi: 401 AUTH_REQUIRED kalau sesi admin tidak valid."""
    username = session_username(request.cookies.get(COOKIE_NAME))
    if not username:
        raise ApiError(
            ErrorCode.AUTH_REQUIRED,
            "Login admin diperlukan untuk operasi ini.",
            http_status=401,
        )
    user = (
        await session.execute(select(AdminUser).where(AdminUser.username == username))
    ).scalar_one_or_none()
    if user is None:
        # Akun terhapus tapi sesi masih nyangkut — anggap tidak login.
        raise ApiError(
            ErrorCode.AUTH_REQUIRED,
            "Login admin diperlukan untuk operasi ini.",
            http_status=401,
        )
    return user


def _current_token(request: Request) -> str | None:
    return request.cookies.get(COOKIE_NAME)


@router.post("/login", response_model=AuthStatus)
async def login(
    payload: LoginRequest, response: Response, session: AsyncSession = Depends(get_db)
) -> AuthStatus:
    user = (
        await session.execute(
            select(AdminUser).where(
                AdminUser.username == payload.username.strip().lower()
            )
        )
    ).scalar_one_or_none()
    # Pesan error sama untuk user tak dikenal & password salah (tanpa bocoran info).
    if user is None or not verify_password(payload.password, user.password_hash):
        raise ApiError(
            ErrorCode.AUTH_INVALID_CREDENTIALS,
            "Username atau password salah.",
            http_status=401,
        )
    token = create_session(user.username)
    # SameSite=Lax cukup: FE & BE satu site (localhost beda port tetap same-site).
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=SESSION_MAX_AGE_SECONDS,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return AuthStatus(authenticated=True, username=user.username)


@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response) -> None:
    destroy_session(_current_token(request))
    response.delete_cookie(COOKIE_NAME, path="/")


@router.get("/me", response_model=AuthStatus)
async def auth_status(
    request: Request, session: AsyncSession = Depends(get_db)
) -> AuthStatus:
    username = session_username(_current_token(request))
    if username:
        exists = (
            await session.scalar(
                select(AdminUser.id).where(AdminUser.username == username)
            )
        ) is not None
        if exists:
            return AuthStatus(authenticated=True, username=username)
    return AuthStatus(authenticated=False, username=None)


@router.put("/password", response_model=AuthStatus)
async def change_password(
    payload: ChangePasswordRequest,
    user: AdminUser = Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> AuthStatus:
    if not verify_password(payload.current_password, user.password_hash):
        raise ApiError(
            ErrorCode.AUTH_INVALID_CREDENTIALS,
            "Password saat ini salah.",
            http_status=401,
        )
    user.password_hash = hash_password(payload.new_password)
    await session.commit()
    return AuthStatus(authenticated=True, username=user.username)
