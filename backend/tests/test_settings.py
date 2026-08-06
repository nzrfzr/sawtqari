"""Test endpoint config (api.md §7, keputusan D37): GET publik & PUT admin.

DB diganti stub session (pola test_dashboard.py) agar tidak butuh PostgreSQL.
"""
from collections.abc import AsyncIterator

from fastapi.testclient import TestClient

from app.api.auth import require_admin
from app.core.database import get_db
from app.main import app
from app.models.app_config import AppConfig


class StubConfigSession:
    """Stub AsyncSession: baris app_config disimpan di dict in-memory."""

    def __init__(self, values: dict[str, str] | None = None) -> None:
        self.values = dict(values or {})
        self.merged: list[AppConfig] = []

    async def scalars(self, _stmt: object) -> list[AppConfig]:
        return [AppConfig(key=key, value=value) for key, value in self.values.items()]

    async def merge(self, row: AppConfig) -> AppConfig:
        self.values[row.key] = row.value
        self.merged.append(row)
        return row

    async def commit(self) -> None:
        pass


def _client_with_stub(stub: StubConfigSession, as_admin: bool = True) -> TestClient:
    async def override_get_db() -> AsyncIterator[StubConfigSession]:
        yield stub

    async def override_admin():
        return object()

    app.dependency_overrides[get_db] = override_get_db
    if as_admin:
        app.dependency_overrides[require_admin] = override_admin
    return TestClient(app)


def test_get_config_returns_defaults_when_rows_missing() -> None:
    client = _client_with_stub(StubConfigSession())
    try:
        response = client.get("/api/config")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json() == {
        "confidence_threshold_high": 95.0,
        "confidence_threshold_medium": 85.0,
        "active_model_version": "ecapa-tdnn-v1",
        "youtube_sampling_duration_seconds": 120.0,
        "logo_display_mode": "text",
    }


def test_get_config_reads_stored_values() -> None:
    stub = StubConfigSession(
        {"confidence_threshold_high": "90", "logo_display_mode": "logo"}
    )
    client = _client_with_stub(stub)
    try:
        body = client.get("/api/config").json()
    finally:
        app.dependency_overrides.clear()
    assert body["confidence_threshold_high"] == 90.0
    assert body["logo_display_mode"] == "logo"


def test_put_config_requires_admin_login() -> None:
    """Tanpa cookie sesi: 401 AUTH_REQUIRED ber-envelope (api.md §8)."""
    client = _client_with_stub(StubConfigSession(), as_admin=False)
    try:
        response = client.put("/api/config", json={"logo_display_mode": "logo"})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_REQUIRED"


def test_put_config_rejects_unknown_logo_mode() -> None:
    client = _client_with_stub(StubConfigSession())
    try:
        response = client.put("/api/config", json={"logo_display_mode": "hologram"})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_INPUT"


def test_put_config_rejects_empty_payload() -> None:
    client = _client_with_stub(StubConfigSession())
    try:
        response = client.put("/api/config", json={})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_INPUT"


def test_put_config_updates_logo_mode() -> None:
    stub = StubConfigSession({"logo_display_mode": "text"})
    client = _client_with_stub(stub)
    try:
        response = client.put("/api/config", json={"logo_display_mode": "text_logo"})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()["logo_display_mode"] == "text_logo"
    # Nilai terpersist ke (stub) app_config — upsert satu baris.
    assert stub.values["logo_display_mode"] == "text_logo"
    assert [row.key for row in stub.merged] == ["logo_display_mode"]


def test_config_routes_registered() -> None:
    """Kontrak api.md §7: GET & PUT /config terdaftar di bawah prefix /api."""
    spec = TestClient(app).get("/openapi.json").json()
    assert "get" in spec["paths"]["/api/config"]
    assert "put" in spec["paths"]["/api/config"]
