"""Test autentikasi admin Fase O2/D32: hash PBKDF2, sesi, dan proteksi endpoint.

Proteksi diuji TANPA DB: tanpa cookie, `require_admin` menolak sebelum query
apapun, jadi endpoint admin harus balas 401 AUTH_REQUIRED.
"""
import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.services.auth import (
    _sessions,
    create_session,
    destroy_session,
    hash_password,
    session_username,
    verify_password,
)


def test_password_hash_roundtrip() -> None:
    stored = hash_password("rahasia123")
    assert verify_password("rahasia123", stored)
    assert not verify_password("salah", stored)
    # Salt acak: dua hash untuk password sama harus berbeda.
    assert hash_password("rahasia123") != stored


def test_verify_password_rejects_corrupt_format() -> None:
    assert not verify_password("apa-saja", "bukan-format-hash")
    assert not verify_password("apa-saja", "")


def test_session_lifecycle() -> None:
    token = create_session("admin")
    try:
        assert session_username(token) == "admin"
        assert session_username("token-tak-ada") is None
        assert session_username(None) is None
        destroy_session(token)
        assert session_username(token) is None
    finally:
        _sessions.clear()


def test_admin_endpoints_require_login() -> None:
    """Tanpa cookie: operasi manajemen ditolak 401 dengan envelope (api.md §8)."""
    client = TestClient(app)
    qari_id = uuid.uuid4()

    response = client.post(
        "/api/qari", json={"name": "Tanpa Login", "category": "injaz"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_REQUIRED"

    assert (
        client.delete(f"/api/qari/{qari_id}").json()["error"]["code"] == "AUTH_REQUIRED"
    )
    assert (
        client.put(f"/api/qari/{qari_id}", json={"name": "X"}).json()["error"]["code"]
        == "AUTH_REQUIRED"
    )
    assert client.get("/api/dashboard/summary").status_code == 401


def _dependant_calls(dependant) -> list:
    """Kumpulkan semua callable dependensi (rekursif) milik sebuah route."""
    calls = [dep.call for dep in dependant.dependencies if dep.call is not None]
    for dep in dependant.dependencies:
        calls.extend(_dependant_calls(dep))
    return calls


def test_recognition_and_history_stay_open() -> None:
    """Tools pengenalan & riwayat TIDAK dilindungi require_admin (keputusan O2)."""
    from app.api.auth import require_admin
    from app.main import app

    terbuka = {
        "/api/recognition/microphone",
        "/api/recognition/youtube",
        "/api/recognition/history",
        "/api/qari",
        "/api/datasets",
        "/api/health",
    }
    for route in app.routes:
        path = getattr(route, "path", None)
        if path in terbuka:
            assert require_admin not in _dependant_calls(route.dependant), (
                f"{path} seharusnya terbuka tanpa login"
            )


def test_auth_me_without_cookie() -> None:
    # GET /auth/me tanpa sesi tidak menyentuh DB — aman dijalankan langsung.
    response = TestClient(app).get("/api/auth/me")
    assert response.status_code == 200
    assert response.json() == {"authenticated": False, "username": None}


def test_auth_routes_registered() -> None:
    spec = TestClient(app).get("/openapi.json").json()
    for path in ("/api/auth/login", "/api/auth/logout", "/api/auth/me", "/api/auth/password"):
        assert path in spec["paths"], f"{path} belum terdaftar"
