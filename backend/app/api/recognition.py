"""Endpoint recognition — api.md §4 (mikrofon, YouTube) & §5 (riwayat)."""
import uuid
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.errors import ApiError, ErrorCode
from app.core.database import get_db
from app.models.qari import Qari
from app.models.recognition import RecognitionHistory, RecognitionMode
from app.schemas.recognition import (
    HistoryItem,
    HistoryList,
    RecognitionCandidate,
    RecognitionMainResult,
    RecognitionResponse,
    YouTubeJobCreated,
    YouTubeJobStatus,
    YouTubeRequest,
)
from app.services import audio
from app.services.app_config import get_confidence_thresholds
from app.services.recognition import (
    RECOGNITION_MIN_SECONDS,
    RecognitionOutcome,
    confidence_label,
    recognize_samples,
)
from app.workers.upload import upload_dir
from app.workers.youtube import (
    create_youtube_job,
    get_youtube_job,
    process_youtube_job,
    validate_youtube_url,
)

router = APIRouter(tags=["recognition"])


def _outcome_to_response(outcome: RecognitionOutcome) -> RecognitionResponse:
    """Petakan hasil service ke bentuk response api.md §4."""
    return RecognitionResponse(
        result=RecognitionMainResult(
            qari_id=outcome.qari_id,
            name=outcome.name,
            category=outcome.category,
            confidence=outcome.confidence,
            confidence_label=outcome.confidence_label,
        ),
        top5=[
            RecognitionCandidate(
                rank=entry.rank,
                qari_id=entry.qari_id,
                name=entry.name,
                category=entry.category,
                score=entry.score,
                matched_segments=entry.matched_segments,
            )
            for entry in outcome.top5
        ],
        model_version=outcome.model_version,
        history_id=outcome.history_id,
    )


@router.post("/recognition/microphone", response_model=RecognitionResponse)
async def recognize_microphone(
    # Field form bernama "audio" sesuai api.md §4.
    file: UploadFile = File(..., alias="audio"),
    session: AsyncSession = Depends(get_db),
) -> RecognitionResponse:
    """Recognition sinkron dari rekaman mikrofon (target <3 detik, PRD §6.2)."""
    suffix = Path(file.filename or "").suffix.lower() or ".bin"
    job_ref = uuid.uuid4()
    # Penanda .raw seperti upload dataset (keputusan D13): tanpa itu input .wav
    # bertabrakan dengan nama hasil konversi {ref}.wav dan ffmpeg menolak.
    raw_path = upload_dir() / f"mic_{job_ref}.raw{suffix}"
    wav_path = upload_dir() / f"mic_{job_ref}.wav"

    content = await file.read()
    raw_path.write_bytes(content)
    try:
        await audio.convert_to_wav(raw_path, wav_path)
        samples = audio.load_wav(wav_path)
        duration = samples.size / audio.TARGET_SAMPLE_RATE
        if duration < RECOGNITION_MIN_SECONDS:
            raise ApiError(
                ErrorCode.RECOGNITION_AUDIO_TOO_SHORT,
                f"Durasi rekaman {duration:.1f} detik terlalu pendek — "
                f"rekam minimal {RECOGNITION_MIN_SECONDS:.0f} detik "
                "(disarankan 15–20 detik).",
            )
        outcome = await recognize_samples(session, samples, RecognitionMode.MICROPHONE)
        return _outcome_to_response(outcome)
    finally:
        raw_path.unlink(missing_ok=True)
        wav_path.unlink(missing_ok=True)


@router.post("/recognition/youtube", response_model=YouTubeJobCreated, status_code=202)
async def start_youtube_recognition(
    payload: YouTubeRequest, background_tasks: BackgroundTasks
) -> YouTubeJobCreated:
    """Mulai recognition YouTube — async karena download bisa lama (agent.md §5.6)."""
    validate_youtube_url(payload.url)
    job = create_youtube_job(payload.url)
    background_tasks.add_task(process_youtube_job, job.job_id)
    return YouTubeJobCreated(job_id=job.job_id, status=job.status)


@router.get("/recognition/youtube/{job_id}", response_model=YouTubeJobStatus)
async def get_youtube_recognition(job_id: uuid.UUID) -> YouTubeJobStatus:
    """Polling status; saat status 'done', body sama seperti hasil mikrofon."""
    job = get_youtube_job(job_id)
    if job is None:
        raise ApiError(
            ErrorCode.RECOGNITION_JOB_NOT_FOUND,
            "Job recognition tidak ditemukan (mungkin backend sempat restart).",
            http_status=404,
        )
    return YouTubeJobStatus(
        job_id=job.job_id,
        status=job.status,
        progress_stage=job.progress_stage,
        error=job.error,
        result=_outcome_to_response(job.outcome) if job.outcome else None,
    )


@router.get("/recognition/history", response_model=HistoryList)
async def list_history(
    mode: RecognitionMode | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    page: int = 1,
    page_size: int = 20,
    session: AsyncSession = Depends(get_db),
) -> HistoryList:
    """Riwayat recognition (api.md §5); result_name via join qari.

    Filter tanggal bersifat inklusif: date_from = awal hari, date_to = akhir hari (UTC).
    """
    page = max(1, page)
    page_size = min(max(1, page_size), 100)

    filters = [RecognitionHistory.mode == mode] if mode else []
    if date_from is not None:
        batas_bawah = datetime.combine(date_from, time.min, tzinfo=UTC)
        filters.append(RecognitionHistory.created_at >= batas_bawah)
    if date_to is not None:
        batas_atas = datetime.combine(date_to, time.min, tzinfo=UTC) + timedelta(days=1)
        filters.append(RecognitionHistory.created_at < batas_atas)
    total = await session.scalar(
        select(func.count()).select_from(RecognitionHistory).where(*filters)
    )
    rows = (
        await session.execute(
            select(RecognitionHistory, Qari.name)
            .outerjoin(Qari, RecognitionHistory.result_qari_id == Qari.id)
            .where(*filters)
            .order_by(RecognitionHistory.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()
    # Threshold dibaca sekali dari app_config untuk label tiap baris (agent.md §5.4).
    threshold_high, threshold_medium = await get_confidence_thresholds(session)
    items = [
        HistoryItem(
            id=history.id,
            mode=history.mode,
            result_name=qari_name,
            confidence=history.confidence,
            confidence_label=confidence_label(
                history.confidence, threshold_high, threshold_medium
            ),
            created_at=history.created_at,
        )
        for history, qari_name in rows
    ]
    return HistoryList(items=items, total=int(total or 0), page=page, page_size=page_size)
