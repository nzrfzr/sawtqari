"""Worker async recognition YouTube (architecture.md §3.3, agent.md §5.6).

Download audio bisa lama, jadi proses berjalan di background (BackgroundTasks,
konsisten dengan worker upload — keputusan D1) dan FE polling statusnya.
Status job disimpan in-memory: skala personal satu proses, job hilang jika
backend restart — trade-off yang sama dengan D1 dan bisa diterima.

Sampling video panjang (keputusan D21, menyelesaikan O4): video > 10 menit
tidak diproses penuh; diambil `youtube_sampling_duration_seconds` detik
(app_config, default 120) dibagi beberapa window merata di tengah durasi.

Optimasi download (keputusan D22): untuk video panjang, durasi dibaca dulu dari
metadata YouTube tanpa download (`-J --skip-download`), lalu hanya potongan
window yang diunduh via `--download-sections` — bukan seluruh file audionya.
"""
import asyncio
import json
import logging
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import numpy as np

from app.api.errors import ApiError, ErrorCode
from app.core.database import SessionLocal
from app.models.recognition import RecognitionMode
from app.services import audio
from app.services.app_config import YOUTUBE_SAMPLING_DURATION_SECONDS, get_float
from app.services.recognition import RECOGNITION_MIN_SECONDS, RecognitionOutcome, recognize_samples
from app.workers.upload import upload_dir

logger = logging.getLogger(__name__)

# PRD §6: video lebih panjang dari ini di-sampling, bukan diproses penuh.
YOUTUBE_FULL_PROCESS_MAX_SECONDS = 600.0
# Jumlah potongan sampling; total durasinya diatur app_config (D21).
SAMPLING_WINDOW_COUNT = 4

# Tahap progres dipisah agar FE bisa tampilkan "Mengunduh..." vs "Menganalisis..."
# (PRD §6.2).
STAGE_DOWNLOAD = "download"
STAGE_PROBE = "probe"
STAGE_SAMPLING = "sampling"
STAGE_CONVERT = "convert"
STAGE_EMBEDDING = "embedding"


@dataclass
class YouTubeJob:
    job_id: uuid.UUID
    url: str
    status: str = "downloading"  # downloading | analyzing | done | failed
    progress_stage: str | None = STAGE_DOWNLOAD
    error: str | None = None
    outcome: RecognitionOutcome | None = None


_jobs: dict[uuid.UUID, YouTubeJob] = {}
_MAX_JOBS = 200


def validate_youtube_url(url: str) -> None:
    """Validasi dasar sebelum job dibuat — balasnya cepat (400), bukan async fail."""
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower().split(":")[0]
    if parsed.scheme not in ("http", "https") or not host:
        raise ApiError(ErrorCode.YOUTUBE_INVALID_URL, "URL tidak valid — harus diawali http(s).")
    if not (host == "youtu.be" or host.endswith("youtube.com")):
        raise ApiError(
            ErrorCode.YOUTUBE_INVALID_URL,
            "Hanya URL YouTube (youtube.com / youtu.be) yang didukung.",
        )


def create_youtube_job(url: str) -> YouTubeJob:
    job = YouTubeJob(job_id=uuid.uuid4(), url=url.strip())
    _jobs[job.job_id] = job
    # Batasi memori: buang job selesai paling lama kalau registry membengkak.
    if len(_jobs) > _MAX_JOBS:
        finished = [j for j in _jobs.values() if j.status in ("done", "failed")]
        for stale in finished[: len(_jobs) - _MAX_JOBS]:
            _jobs.pop(stale.job_id, None)
    return job


def get_youtube_job(job_id: uuid.UUID) -> YouTubeJob | None:
    return _jobs.get(job_id)


def sampling_windows(
    duration_seconds: float, target_seconds: float, count: int = SAMPLING_WINDOW_COUNT
) -> list[tuple[float, float]]:
    """Posisi window sampling (start, panjang) tersebar merata di tengah video.

    Total durasi window = min(target, durasi video). 5% awal/akhir dilewati
    agar intro/outro (biasanya bukan tilawah) tidak ikut terhitung.
    """
    target = max(1.0, min(target_seconds, duration_seconds))
    window_len = target / count
    usable_start = duration_seconds * 0.05
    usable_end = duration_seconds * 0.95
    span = usable_end - usable_start - window_len
    if count <= 1 or span <= 0:
        starts = [max(0.0, (duration_seconds - window_len) / 2.0)]
    else:
        starts = [usable_start + span * i / (count - 1) for i in range(count)]
    return [(start, window_len) for start in starts]


def format_yt_timestamp(seconds: float) -> str:
    """Format detik jadi ``HH:MM:SS.mmm`` — format waktu --download-sections yt-dlp."""
    total_ms = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours}:{minutes:02d}:{secs:02d}.{ms:03d}"


async def _probe_remote_duration(url: str) -> float | None:
    """Baca durasi dari metadata YouTube tanpa download (``-J --skip-download``).

    Return ``None`` kalau gagal (mis. video live tanpa durasi) — caller fallback
    ke jalur download penuh agar job tidak gagal hanya karena metadata tak terbaca.
    """
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "yt_dlp",
        "--skip-download",
        "-J",
        "--no-playlist",
        url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    stdout, _ = await proc.communicate()
    if proc.returncode != 0:
        logger.info("Probe durasi metadata gagal untuk %s — fallback download penuh", url)
        return None
    try:
        info = json.loads(stdout.decode())
        duration = info.get("duration")
        return float(duration) if duration else None
    except (ValueError, json.JSONDecodeError):
        return None


async def _download_audio_section(
    url: str, job_id: uuid.UUID, index: int, start_seconds: float, end_seconds: float
) -> Path:
    """Download hanya potongan [start, end] via ``--download-sections`` (D22).

    yt-dlp bisa memberi suffix tambahan pada nama file hasil potongan, jadi file
    dicari lewat glob prefix dan diambil yang terbesar.
    """
    template = upload_dir() / f"{job_id}.seg{index}.%(ext)s"
    section = f"*{format_yt_timestamp(start_seconds)}-{format_yt_timestamp(end_seconds)}"
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "yt_dlp",
        "-f",
        "bestaudio/best",
        "--no-playlist",
        "--restrict-filenames",
        "--download-sections",
        section,
        "-o",
        str(template),
        url,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        detail = stderr.decode(errors="replace").strip()[-300:]
        raise ApiError(
            ErrorCode.YOUTUBE_DOWNLOAD_FAILED,
            f"Gagal mengunduh potongan audio YouTube: {detail}",
        )
    candidates = sorted(
        (p for p in upload_dir().glob(f"{job_id}.seg{index}*") if p.suffix != ".part"),
        key=lambda p: p.stat().st_size,
        reverse=True,
    )
    if not candidates:
        raise ApiError(
            ErrorCode.YOUTUBE_DOWNLOAD_FAILED,
            "yt-dlp selesai tetapi file potongan audio tidak ditemukan.",
            http_status=500,
        )
    return candidates[0]


async def _download_audio(url: str, job_id: uuid.UUID) -> Path:
    """Download audio terbaik via yt-dlp; return path file hasil download."""
    template = upload_dir() / f"{job_id}.yt.%(ext)s"
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "yt_dlp",
        "-f",
        "bestaudio/best",
        "--no-playlist",
        "--restrict-filenames",
        "-o",
        str(template),
        url,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        detail = stderr.decode(errors="replace").strip()[-300:]
        raise ApiError(
            ErrorCode.YOUTUBE_DOWNLOAD_FAILED,
            f"Gagal mengunduh audio YouTube: {detail}",
        )
    for candidate in upload_dir().glob(f"{job_id}.yt.*"):
        return candidate
    raise ApiError(
        ErrorCode.YOUTUBE_DOWNLOAD_FAILED,
        "yt-dlp selesai tetapi file audio tidak ditemukan.",
        http_status=500,
    )


async def _prepare_samples(
    job: YouTubeJob, job_id: uuid.UUID, sampling_target: float, temp_paths: list[Path]
) -> np.ndarray:
    """Download + siapkan samples audio untuk embedding.

    Video panjang: cukup potongan window yang diunduh (D22). Video pendek atau
    metadata tak terbaca: download penuh lalu sampling/konversi dari file lokal.
    Semua file sementara didaftarkan ke ``temp_paths`` untuk dibersihkan caller.
    """
    job.progress_stage = STAGE_PROBE
    remote_duration = await _probe_remote_duration(job.url)

    if remote_duration is not None and remote_duration > YOUTUBE_FULL_PROCESS_MAX_SECONDS:
        # Video panjang: hanya potongan sampling yang diunduh (keputusan D22).
        job.progress_stage = STAGE_DOWNLOAD
        windows = sampling_windows(remote_duration, sampling_target)
        chunks: list[np.ndarray] = []
        for i, (start, length) in enumerate(windows):
            segment = await _download_audio_section(job.url, job_id, i, start, start + length)
            temp_paths.append(segment)
            wav = upload_dir() / f"{job_id}.win{i}.wav"
            temp_paths.append(wav)
            await audio.convert_to_wav(segment, wav)
            chunks.append(audio.load_wav(wav))
        job.status = "analyzing"
        return np.concatenate(chunks) if chunks else np.empty(0, dtype=np.float32)

    # Video pendek, atau durasi metadata tak terbaca — jalur download penuh.
    job.progress_stage = STAGE_DOWNLOAD
    source = await _download_audio(job.url, job_id)
    temp_paths.append(source)

    job.status = "analyzing"
    job.progress_stage = STAGE_PROBE
    duration = await audio.probe_duration(source)

    if duration > YOUTUBE_FULL_PROCESS_MAX_SECONDS:
        # Sampling dari file penuh (mis. metadata durasi tak terbaca sebelumnya).
        job.progress_stage = STAGE_SAMPLING
        windows = sampling_windows(duration, sampling_target)
        chunks = []
        for i, (start, length) in enumerate(windows):
            wav = upload_dir() / f"{job_id}.win{i}.wav"
            temp_paths.append(wav)
            await audio.extract_window(source, wav, start, length)
            chunks.append(audio.load_wav(wav))
        return np.concatenate(chunks) if chunks else np.empty(0, dtype=np.float32)

    job.progress_stage = STAGE_CONVERT
    wav = upload_dir() / f"{job_id}.wav"
    temp_paths.append(wav)
    await audio.convert_to_wav(source, wav)
    return audio.load_wav(wav)


async def process_youtube_job(job_id: uuid.UUID) -> None:
    """Pipeline penuh: probe → download (sampling|penuh) → recognize → riwayat."""
    job = get_youtube_job(job_id)
    if job is None:
        logger.warning("process_youtube_job: job %s tidak ditemukan", job_id)
        return

    temp_paths: list[Path] = []
    try:
        async with SessionLocal() as session:
            sampling_target = await get_float(session, YOUTUBE_SAMPLING_DURATION_SECONDS)
            samples = await _prepare_samples(job, job_id, sampling_target, temp_paths)

            if samples.size / audio.TARGET_SAMPLE_RATE < RECOGNITION_MIN_SECONDS:
                raise ApiError(
                    ErrorCode.RECOGNITION_AUDIO_TOO_SHORT,
                    "Audio yang dapat dianalisis terlalu pendek "
                    f"(minimum {RECOGNITION_MIN_SECONDS:.0f} detik).",
                )

            job.progress_stage = STAGE_EMBEDDING
            job.outcome = await recognize_samples(
                session, samples, RecognitionMode.YOUTUBE, input_reference=job.url
            )
            job.status = "done"
            job.progress_stage = None
            logger.info(
                "Recognition YouTube %s selesai (confidence=%.1f)", job_id, job.outcome.confidence
            )
    except ApiError as exc:
        job.status = "failed"
        job.progress_stage = None
        job.error = exc.message
        logger.info("Job YouTube %s gagal: %s", job_id, exc.message)
    except Exception as exc:  # noqa: BLE001 — job background tidak boleh mati diam-diam
        logger.exception("Job YouTube %s error tak terduga", job_id)
        job.status = "failed"
        job.progress_stage = None
        job.error = f"Error tak terduga: {exc}"
    finally:
        # PRD §6.3/agent.md §6: audio YouTube hanya untuk analisis sesaat,
        # tidak boleh disimpan permanen.
        for path in temp_paths:
            path.unlink(missing_ok=True)
