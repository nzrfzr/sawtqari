"""Unit test endpoint Fase 4 (dashboard, list dataset, filter riwayat).

DB diganti stub session agar test tidak butuh PostgreSQL; fokus pada pemetaan
response dan registrasi route.
"""
from collections.abc import AsyncIterator

from fastapi.testclient import TestClient

from app.api.auth import require_admin
from app.core.database import get_db
from app.main import app


class StubSession:
    """Stub AsyncSession: scalar() mengembalikan nilai urut sesuai query handler."""

    def __init__(self, scalar_results: list[int]) -> None:
        self._results = list(scalar_results)

    async def scalar(self, _stmt: object) -> int | None:
        if self._results:
            return self._results.pop(0)
        return None


def _client_with_scalar_results(results: list[int]) -> TestClient:
    stub = StubSession(results)

    async def override_get_db() -> AsyncIterator[StubSession]:
        yield stub

    async def override_admin():
        # Dashboard butuh login admin (O2/D32); test melewati dependensi ini.
        return object()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[require_admin] = override_admin
    return TestClient(app)


def test_dashboard_summary_maps_counts() -> None:
    # Urutan scalar: qari, dataset, embedding aktif, recognition, processing.
    client = _client_with_scalar_results([42, 87, 1240, 310, 2])
    try:
        response = client.get("/api/dashboard/summary")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json() == {
        "total_qari": 42,
        "total_dataset": 87,
        "total_embedding": 1240,
        "total_recognition": 310,
        "datasets_processing": 2,
    }


def test_dashboard_summary_empty_database() -> None:
    client = _client_with_scalar_results([0, 0, 0, 0, 0])
    try:
        body = client.get("/api/dashboard/summary").json()
    finally:
        app.dependency_overrides.clear()
    assert body["total_qari"] == 0
    assert body["datasets_processing"] == 0


def test_phase4_routes_registered() -> None:
    """Kontrak api.md: dashboard §6, daftar dataset §3, filter riwayat §5."""
    spec = TestClient(app).get("/openapi.json").json()
    assert "/api/dashboard/summary" in spec["paths"]
    assert "/api/datasets" in spec["paths"]
    history_params = {
        p["name"] for p in spec["paths"]["/api/recognition/history"]["get"]["parameters"]
    }
    assert {"mode", "date_from", "date_to", "page", "page_size"} <= history_params
