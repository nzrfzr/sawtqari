"""Pipeline audio untuk upload dataset (PRD §4, architecture.md §3.1).

Tahap audio murni: convert → normalisasi → validasi kualitas → VAD/segmentasi.
Generate embedding hidup di ML layer (services/ml), dipanggil worker upload.
"""
import asyncio
import hashlib
import shutil
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from app.api.errors import ApiError, ErrorCode
from app.core.config import settings

AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".opus", ".aac", ".wma", ".webm"}
TARGET_SAMPLE_RATE = 16_000

# Parameter validasi kualitas (PRD §3.3)
MIN_DURATION_SECONDS = 30.0
MAX_SILENCE_RATIO = 0.5

# Parameter VAD energi (sederhana, cukup untuk skala personal)
FRAME_SIZE = 512
HOP_SIZE = 256
SILENCE_GAP_SECONDS = 0.6
MIN_SEGMENT_SECONDS = 1.5
MAX_SEGMENT_SECONDS = 20.0
RELATIVE_RMS_THRESHOLD = 0.08
ABSOLUTE_RMS_FLOOR = 0.002


@dataclass
class AudioQuality:
    duration_seconds: float
    silence_ratio: float
    audio_hash: str


@dataclass
class Segment:
    start_seconds: float
    duration_seconds: float
    order_index: int
    # ID baris dataset_segment — diisi worker setelah segmen dipersist (Fase 2).
    segment_id: uuid.UUID | None = None


def require_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise ApiError(
            ErrorCode.UPLOAD_PROCESSING_FAILED,
            "ffmpeg tidak ditemukan di server — instal ffmpeg untuk memproses audio.",
            http_status=500,
        )


async def convert_to_wav(source: Path, destination: Path) -> None:
    """Konversi ke WAV 16kHz mono PCM 16-bit via ffmpeg (langkah 1-2 pipeline)."""
    require_ffmpeg()
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(source),
        "-ac",
        "1",
        "-ar",
        str(TARGET_SAMPLE_RATE),
        "-c:a",
        "pcm_s16le",
        "-y",
        str(destination),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise ApiError(
            ErrorCode.UNSUPPORTED_AUDIO_FORMAT,
            f"Gagal mengonversi audio: {stderr.decode(errors='replace').strip()[:300]}",
        )


def load_wav(path: Path) -> np.ndarray:
    samples, sample_rate = sf.read(str(path), dtype="float32", always_2d=False)
    if sample_rate != TARGET_SAMPLE_RATE:
        raise ApiError(
            ErrorCode.UPLOAD_PROCESSING_FAILED,
            f"Sample rate WAV {sample_rate} Hz, diharapkan {TARGET_SAMPLE_RATE} Hz.",
            http_status=500,
        )
    return samples


async def probe_duration(path: Path) -> float:
    """Durasi file audio (detik) via ffprobe — dipakai sampling YouTube (Fase 3)."""
    require_ffmpeg()
    proc = await asyncio.create_subprocess_exec(
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise ApiError(
            ErrorCode.RECOGNITION_PROCESSING_FAILED,
            f"Gagal membaca durasi audio: {stderr.decode(errors='replace').strip()[:300]}",
            http_status=500,
        )
    try:
        return float(stdout.decode().strip())
    except ValueError as exc:
        raise ApiError(
            ErrorCode.RECOGNITION_PROCESSING_FAILED,
            "Durasi audio tidak terbaca dari ffprobe.",
            http_status=500,
        ) from exc


async def extract_window(
    source: Path, destination: Path, start_seconds: float, duration_seconds: float
) -> None:
    """Ekstrak potongan audio jadi WAV 16kHz mono (sampling video panjang, Fase 3).

    Dipakai mode YouTube saat durasi melebihi batas full-process (keputusan D21):
    beberapa window diekstrak lalu digabung, alih-alih memproses seluruh video.
    """
    require_ffmpeg()
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        f"{start_seconds:.3f}",
        "-t",
        f"{duration_seconds:.3f}",
        "-i",
        str(source),
        "-ac",
        "1",
        "-ar",
        str(TARGET_SAMPLE_RATE),
        "-c:a",
        "pcm_s16le",
        "-y",
        str(destination),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise ApiError(
            ErrorCode.RECOGNITION_PROCESSING_FAILED,
            f"Gagal mengekstrak potongan audio: {stderr.decode(errors='replace').strip()[:300]}",
            http_status=500,
        )


def normalize_peak(samples: np.ndarray, target_peak: float = 0.95) -> np.ndarray:
    """Normalisasi peak (langkah 3 pipeline)."""
    peak = float(np.max(np.abs(samples))) if samples.size else 0.0
    if peak <= 1e-9:
        return samples
    return samples * (target_peak / peak)


def save_wav(path: Path, samples: np.ndarray) -> None:
    sf.write(str(path), samples, TARGET_SAMPLE_RATE, subtype="PCM_16")


def compress_for_storage(input_path: Path, output_path: Path) -> None:
    """Kompres WAV ke Opus 96kbps untuk penyimpanan jangka panjang (keputusan D20).

    Dipanggil saat upload sukses agar audio tetap tersedia untuk re-embedding
    ketika versi model di-upgrade, tanpa perlu upload ulang. Fungsi blocking —
    panggil lewat ``asyncio.to_thread`` dari worker.
    """
    require_ffmpeg()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(input_path),
            "-vn",
            "-c:a",
            "libopus",
            "-b:a",
            "96k",
            str(output_path),
        ],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode(errors="replace").strip()[:300]
        raise ApiError(
            ErrorCode.UPLOAD_PROCESSING_FAILED,
            f"Gagal mengompres audio untuk penyimpanan: {detail}",
            http_status=500,
        )


def stored_audio_path(dataset_id: uuid.UUID) -> Path:
    """Path konvensional audio terkompresi milik dataset (keputusan D20).

    Tidak disimpan di database — diturunkan dari ``dataset_id``, konsisten
    dengan pola pemetaan ``faiss_id`` (keputusan D17).
    """
    return Path(settings.audio_store_dir) / f"{dataset_id}.opus"


def _rms_frames(samples: np.ndarray) -> np.ndarray:
    if samples.size < FRAME_SIZE:
        return np.array([float(np.sqrt(np.mean(samples**2)))]) if samples.size else np.array([])
    n_frames = 1 + (samples.size - FRAME_SIZE) // HOP_SIZE
    frames = np.lib.stride_tricks.sliding_window_view(samples, FRAME_SIZE)[
        : n_frames * HOP_SIZE : HOP_SIZE
    ]
    return np.sqrt(np.mean(frames**2, axis=1))


def assess_quality(samples: np.ndarray) -> AudioQuality:
    """Validasi kualitas: durasi, rasio silence, hash duplikat (PRD §3.3)."""
    duration = samples.size / TARGET_SAMPLE_RATE
    if duration < MIN_DURATION_SECONDS:
        raise ApiError(
            ErrorCode.DATASET_TOO_SHORT,
            f"Durasi audio {duration:.1f} detik kurang dari minimum "
            f"{MIN_DURATION_SECONDS:.0f} detik.",
        )

    rms = _rms_frames(samples)
    if rms.size == 0:
        raise ApiError(ErrorCode.DATASET_TOO_SILENT, "Audio kosong.")
    threshold = max(float(rms.max()) * RELATIVE_RMS_THRESHOLD, ABSOLUTE_RMS_FLOOR)
    silence_ratio = float(np.mean(rms < threshold))
    if silence_ratio > MAX_SILENCE_RATIO:
        raise ApiError(
            ErrorCode.DATASET_TOO_SILENT,
            f"Rasio silence {silence_ratio:.0%} melebihi batas "
            f"{MAX_SILENCE_RATIO:.0%} — terlalu banyak bagian diam.",
        )

    return AudioQuality(
        duration_seconds=duration,
        silence_ratio=silence_ratio,
        audio_hash=compute_audio_hash(rms),
    )


def compute_audio_hash(rms_frames: np.ndarray) -> str:
    """Hash kasar envelope RMS (didecimate) — deteksi audio duplikat (PRD §3.3)."""
    if rms_frames.size == 0:
        return hashlib.md5(b"empty").hexdigest()
    step = max(1, rms_frames.size // 256)
    envelope = rms_frames[::step][:256]
    quantized = np.round(envelope / max(float(envelope.max()), 1e-9) * 100).astype(np.int32)
    return hashlib.md5(quantized.tobytes()).hexdigest()


def detect_segments(samples: np.ndarray) -> list[Segment]:
    """VAD energi sederhana: potong berdasarkan jeda silence (langkah 5-6 pipeline)."""
    rms = _rms_frames(samples)
    if rms.size == 0:
        return []
    threshold = max(float(rms.max()) * RELATIVE_RMS_THRESHOLD, ABSOLUTE_RMS_FLOOR)
    voiced = rms >= threshold

    hop_seconds = HOP_SIZE / TARGET_SAMPLE_RATE
    gap_frames = int(SILENCE_GAP_SECONDS / hop_seconds)

    segments: list[tuple[int, int]] = []
    start: int | None = None
    silence_run = 0
    for i, is_voiced in enumerate(voiced):
        if is_voiced:
            if start is None:
                start = i
            silence_run = 0
        elif start is not None:
            silence_run += 1
            if silence_run >= gap_frames:
                segments.append((start, i - silence_run + 1))
                start = None
                silence_run = 0
    if start is not None:
        segments.append((start, len(voiced)))

    result: list[Segment] = []
    order = 0
    for seg_start, seg_end in segments:
        start_s = seg_start * hop_seconds
        end_s = min(seg_end * hop_seconds, samples.size / TARGET_SAMPLE_RATE)
        # Potong segmen yang terlalu panjang jadi potongan MAX_SEGMENT_SECONDS.
        cursor = start_s
        while cursor < end_s:
            chunk_end = min(cursor + MAX_SEGMENT_SECONDS, end_s)
            if chunk_end - cursor >= MIN_SEGMENT_SECONDS:
                result.append(
                    Segment(
                        start_seconds=round(cursor, 3),
                        duration_seconds=round(chunk_end - cursor, 3),
                        order_index=order,
                    )
                )
                order += 1
            cursor = chunk_end
    return result
