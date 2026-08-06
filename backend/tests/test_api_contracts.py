"""Kontrak endpoint utama Fase 6 (tanpa DB/ML): envelope error api.md §8,
siklus job YouTube, fallback app_config, dan jalur 404 qari.

Melengkapi test_recognition.py (logika voting) & test_dashboard.py (summary)
sehingga semua endpoint utama punya minimal satu pengaman unit.
"""
import asyncio
import uuid

from fastapi.testclient import TestClient

from app.api.recognition import _outcome_to_response
from app.core.database import get_db
from app.main import app
from app.models.app_config import AppConfig
from app.models.qari import QariCategory
from app.services.app_config import get_confidence_thresholds
from app.services.recognition import RecognitionOutcome, TopFiveEntry
from app.workers.youtube import _MAX_JOBS, _jobs, create_youtube_job, get_youtube_job


class StubSession:
    """Stub AsyncSession serba minimal: scalar/scalars/get sesuai kebutuhan route."""

    def __init__(
        self,
        scalar_results: list | None = None,
        scalars_results: list[list] | None = None,
        get_result: object = None,
    ) -> None:
        self._scalars = list(scalar_results or [])
        self._scalars_rows = list(scalars_results or [])
        self._get_result = get_result

    async def scalar(self, _stmt: object) -> object:
        if self._scalars:
            return self._scalars.pop(0)
        return None

    async def scalars(self, _stmt: object) -> list:
        if self._scalars_rows:
            return self._scalars_rows.pop(0)
        return []

    async def get(self, _model: object, _pk: object) -> object:
        return self._get_result


def _client_with_session(stub: StubSession) -> TestClient:
    async def override_get_db():
        yield stub

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def assert_envelope(body: dict, code: str) -> None:
    """Format error wajib api.md §8: {"error": {"code", "message"}}."""
    assert set(body.keys()) == {"error"}
    assert body["error"]["code"] == code
    assert body["error"]["message"]


# --- Envelope error (api.md §8) ---------------------------------------------


def test_youtube_invalid_url_returns_envelope_400() -> None:
    # Validasi gagal sebelum job dibuat — tidak ada background task berjalan.
    response = TestClient(app).post(
        "/api/recognition/youtube", json={"url": "https://vimeo.com/12345"}
    )
    assert response.status_code == 400
    assert_envelope(response.json(), "YOUTUBE_INVALID_URL")


def test_unknown_route_returns_envelope() -> None:
    """404 bawaan FastAPI pun ikut format envelope (handler di app/api/errors.py)."""
    response = TestClient(app).get("/api/tidak-ada-route-ini")
    assert response.status_code == 404
    assert_envelope(response.json(), "DATASET_NOT_FOUND")


def test_qari_not_found_returns_envelope_404() -> None:
    client = _client_with_session(StubSession(get_result=None))
    try:
        response = client.get(f"/api/qari/{uuid.uuid4()}")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 404
    assert_envelope(response.json(), "QARI_NOT_FOUND")


# --- Siklus job YouTube (in-memory, D23) --------------------------------------


def test_youtube_job_status_endpoint_maps_registry() -> None:
    job = create_youtube_job("https://youtu.be/abc123")
    try:
        response = TestClient(app).get(f"/api/recognition/youtube/{job.job_id}")
    finally:
        _jobs.pop(job.job_id, None)
    assert response.status_code == 200
    body = response.json()
    assert body["job_id"] == str(job.job_id)
    assert body["status"] == "downloading"
    assert body["progress_stage"] == "download"
    assert body["result"] is None


def test_youtube_job_not_found_returns_envelope_404() -> None:
    response = TestClient(app).get(f"/api/recognition/youtube/{uuid.uuid4()}")
    assert response.status_code == 404
    assert_envelope(response.json(), "RECOGNITION_JOB_NOT_FOUND")


def test_youtube_registry_evicts_finished_jobs() -> None:
    """Registry dibatasi _MAX_JOBS; job selesai paling lama dibuang duluan."""
    created = [create_youtube_job("https://youtu.be/x") for _ in range(_MAX_JOBS + 10)]
    for job in created[:10]:
        job.status = "done"
    create_youtube_job("https://youtu.be/y")
    try:
        assert len(_jobs) <= _MAX_JOBS + 1
        assert created[0].job_id not in _jobs  # job done tertua terbuang
        assert get_youtube_job(created[-1].job_id) is not None
    finally:
        _jobs.clear()


# --- Pemetaan hasil recognition ke response (api.md §4) -----------------------


def test_outcome_to_response_mapping() -> None:
    qari_id = uuid.uuid4()
    outcome = RecognitionOutcome(
        qari_id=qari_id,
        name="Qari Uji",
        category=QariCategory.RAWAFED,
        confidence=97.5,
        confidence_label="Sangat yakin",
        top5=[
            TopFiveEntry(
                rank=1,
                qari_id=qari_id,
                name="Qari Uji",
                category=QariCategory.RAWAFED,
                score=97.5,
                matched_segments="5/5",
            )
        ],
        model_version="ecapa-tdnn-v1",
        history_id=uuid.uuid4(),
    )
    body = _outcome_to_response(outcome)
    assert body.result.qari_id == qari_id
    assert body.result.confidence == 97.5
    assert body.result.confidence_label == "Sangat yakin"
    assert body.top5[0].matched_segments == "5/5"
    assert body.model_version == "ecapa-tdnn-v1"

    # Jalur "tidak ditemukan" (PRD §16): qari_id=null tetap 200, bukan error.
    kosong = RecognitionOutcome(
        qari_id=None,
        name=None,
        category=None,
        confidence=18.0,
        confidence_label="Tidak ditemukan kecocokan",
        top5=[],
        model_version="ecapa-tdnn-v1",
        history_id=uuid.uuid4(),
    )
    body_kosong = _outcome_to_response(kosong)
    assert body_kosong.result.qari_id is None
    assert body_kosong.top5 == []


# --- app_config: threshold dari tabel, fallback ke default PRD ----------------


def test_confidence_thresholds_read_from_app_config() -> None:
    rows = [
        AppConfig(key="confidence_threshold_high", value="97"),
        AppConfig(key="confidence_threshold_medium", value="80"),
    ]

    async def run() -> tuple[float, float]:
        stub = StubSession(scalars_results=[rows, rows])
        return await get_confidence_thresholds(stub)

    assert asyncio.run(run()) == (97.0, 80.0)


def test_confidence_thresholds_fallback_when_row_missing_or_corrupt() -> None:
    # Baris high hilang + baris medium rusak → kembali ke default PRD (95/85).
    rows = [AppConfig(key="confidence_threshold_medium", value="bukan-angka")]

    async def run() -> tuple[float, float]:
        stub = StubSession(scalars_results=[rows, rows])
        return await get_confidence_thresholds(stub)

    assert asyncio.run(run()) == (95.0, 85.0)


# --- Bentuk response list qari (api.md §2) ------------------------------------


def test_qari_list_empty_shape() -> None:
    client = _client_with_session(StubSession(scalar_results=[0], scalars_results=[[]]))
    try:
        response = client.get("/api/qari")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0, "page": 1, "page_size": 20}


def test_recognition_history_route_params_contract() -> None:
    """Param filter riwayat sesuai api.md §5 (regresi kontrak Fase 4)."""
    spec = TestClient(app).get("/openapi.json").json()
    params = {p["name"] for p in spec["paths"]["/api/recognition/history"]["get"]["parameters"]}
    assert {"mode", "date_from", "date_to", "page", "page_size"} <= params
    # Mikrofon menerima form field "audio" (api.md §4).
    mic_spec = spec["paths"]["/api/recognition/microphone"]["post"]
    assert mic_spec["requestBody"]["content"]["multipart/form-data"]["schema"]
