"""Worker async pipeline upload dataset (architecture.md §2.3 & §3.1).

Implementasi sengaja sederhana untuk skala personal: dijalankan via
FastAPI BackgroundTasks, bukan Celery/Kafka (lihat architecture.md §2.3).
"""
import logging
import uuid
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select

from app.api.errors import ApiError
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.dataset import Dataset, DatasetSegment, DatasetStatus
from app.models.upload_log import UploadLog, UploadLogStatus
from app.services import audio

logger = logging.getLogger(__name__)


def upload_dir() -> Path:
    path = Path(settings.upload_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def find_raw_file(dataset_id: uuid.UUID) -> Path | None:
    """File mentah disimpan sebagai {dataset_id}{ext} di upload_dir."""
    for candidate in upload_dir().glob(f"{dataset_id}.*"):
        if candidate.suffix != ".wav":
            return candidate
    return None


async def _log_step(
    session, dataset_id: uuid.UUID, step: str, status: UploadLogStatus, message: str | None
) -> None:
    session.add(UploadLog(dataset_id=dataset_id, step=step, status=status, message=message))
    await session.commit()


async def process_dataset(dataset_id: uuid.UUID) -> None:
    """Jalankan penuh pipeline upload; dipanggil sebagai background job."""
    raw_path = find_raw_file(dataset_id)
    wav_path = upload_dir() / f"{dataset_id}.wav"

    async with SessionLocal() as session:
        dataset = await session.get(Dataset, dataset_id)
        if dataset is None:
            logger.warning("process_dataset: dataset %s tidak ditemukan", dataset_id)
            return

        async def fail(reason: str, step: str) -> None:
            dataset.status = DatasetStatus.FAILED
            dataset.failure_reason = reason
            await session.commit()
            await _log_step(session, dataset_id, step, UploadLogStatus.FAILED, reason)
            logger.info("Dataset %s gagal di tahap %s: %s", dataset_id, step, reason)

        try:
            dataset.status = DatasetStatus.PROCESSING
            await session.commit()

            if raw_path is None:
                await fail("File audio mentah tidak ditemukan.", "convert")
                return

            # 1-2. Convert ke WAV 16kHz mono
            await audio.convert_to_wav(raw_path, wav_path)
            await _log_step(session, dataset_id, "convert", UploadLogStatus.SUCCESS, None)

            # 3. Normalisasi
            samples = audio.load_wav(wav_path)
            samples = audio.normalize_peak(samples)
            audio.save_wav(wav_path, samples)
            await _log_step(session, dataset_id, "normalize", UploadLogStatus.SUCCESS, None)

            # 4. Validasi kualitas (durasi, silence ratio, duplikat)
            quality = audio.assess_quality(samples)
            duplicate = await session.scalar(
                select(Dataset.id).where(
                    Dataset.audio_hash == quality.audio_hash,
                    Dataset.id != dataset_id,
                    Dataset.status.in_(
                        [DatasetStatus.PENDING, DatasetStatus.PROCESSING, DatasetStatus.DONE]
                    ),
                )
            )
            if duplicate is not None:
                await fail(
                    "Audio terdeteksi duplikat dengan dataset yang sudah ada.", "validate"
                )
                return
            dataset.audio_hash = quality.audio_hash
            await session.commit()
            await _log_step(
                session,
                dataset_id,
                "validate",
                UploadLogStatus.SUCCESS,
                f"durasi={quality.duration_seconds:.1f}s "
                f"silence={quality.silence_ratio:.0%}",
            )

            # 5-6. VAD + segmentasi
            segments = audio.detect_segments(samples)
            if not segments:
                await fail("Tidak ada segmen suara terdeteksi (VAD).", "vad")
                return
            for seg in segments:
                session.add(
                    DatasetSegment(
                        dataset_id=dataset_id,
                        duration_seconds=seg.duration_seconds,
                        order_index=seg.order_index,
                    )
                )
            dataset.segment_count = len(segments)
            await session.commit()
            await _log_step(
                session, dataset_id, "vad", UploadLogStatus.SUCCESS, f"{len(segments)} segmen"
            )

            # 7. Embedding — STUB di Fase 1; ECAPA-TDNN asli + FAISS masuk Fase 2.
            await _log_step(
                session,
                dataset_id,
                "embedding",
                UploadLogStatus.SUCCESS,
                "stub — model asli belum diintegrasikan (Fase 2)",
            )

            # 9. Status selesai
            dataset.status = DatasetStatus.DONE
            dataset.processed_at = datetime.now(UTC)
            await session.commit()
            await _log_step(session, dataset_id, "done", UploadLogStatus.SUCCESS, None)
            logger.info("Dataset %s selesai diproses (%s segmen)", dataset_id, len(segments))
        except ApiError as exc:
            await fail(exc.message, "pipeline")
        except Exception as exc:  # noqa: BLE001 — job background tidak boleh mati diam-diam
            logger.exception("Dataset %s error tak terduga", dataset_id)
            await fail(f"Error tak terduga: {exc}", "pipeline")
        finally:
            # 8/10. Hapus file audio mentah + WAV (PRD §4: tidak disimpan permanen)
            for path in (raw_path, wav_path):
                if path is not None and path.exists():
                    path.unlink(missing_ok=True)
