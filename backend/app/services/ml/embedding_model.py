"""Interface + implementasi model embedding speaker (architecture.md §2.5).

Kontrak sengaja minimalis: `embed()` + `version`. Implementasi aktif Fase 2:
SpeechBrain ECAPA-TDNN pretrained VoxCeleb (`speechbrain/spkrec-ecapa-voxceleb`).

Model di-load lazy saat pertama kali dipakai (bukan saat import/startup) supaya:
- API tetap start walau weights belum ter-download (download terjadi saat job
  embedding pertama, hasilnya terlihat di log pipeline).
- Test yang tidak menyentuh ML tidak perlu meng-install/memuat torch.
"""
import abc
import logging
import threading

import numpy as np

from app.api.errors import ApiError, ErrorCode
from app.core.config import settings

logger = logging.getLogger(__name__)

# Versi embedding — dasar pemisahan file index FAISS (database.md §3).
# Naikkan versi (misal "ecapa-tdnn-v2") hanya jika model/parameter berubah,
# lalu index baru dibuat terpisah tanpa menimpa yang lama.
MODEL_VERSION = "ecapa-tdnn-v1"


class EmbeddingModel(abc.ABC):
    """Interface model embedding; satu-satunya kontrak yang dipakai caller."""

    @abc.abstractmethod
    def embed(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """Hitung embedding satu segmen audio.

        Return vektor float32 1-D yang sudah dinormalisasi L2, sehingga inner
        product == cosine similarity (pas dengan FAISS IndexFlatIP).
        """

    @property
    @abc.abstractmethod
    def version(self) -> str:
        """Versi embedding; disimpan di `embedding.model_version`."""


class SpeechBrainEcapaModel(EmbeddingModel):
    """ECAPA-TDNN pretrained via SpeechBrain EncoderClassifier."""

    def __init__(
        self,
        source: str | None = None,
        device: str | None = None,
        dim: int | None = None,
    ) -> None:
        self._source = source or settings.embedding_model_source
        self._device = device or settings.embedding_device
        self._dim = dim or settings.embedding_dim
        self._classifier = None  # di-load lazy di _ensure_loaded()
        self._load_lock = threading.Lock()

    @property
    def version(self) -> str:
        return MODEL_VERSION

    def _ensure_loaded(self):
        if self._classifier is not None:
            return self._classifier
        with self._load_lock:
            if self._classifier is not None:
                return self._classifier
            # Import berat sengaja di dalam sini (lazy) — lihat docstring modul.
            from speechbrain.inference.speaker import EncoderClassifier

            logger.info("Load model embedding %s (device=%s)...", self._source, self._device)
            try:
                self._classifier = EncoderClassifier.from_hparams(
                    source=self._source, run_opts={"device": self._device}
                )
            except Exception as exc:  # noqa: BLE001 — bungkus jadi error domain
                raise ApiError(
                    ErrorCode.UPLOAD_PROCESSING_FAILED,
                    f"Gagal memuat model embedding '{self._source}': {exc}",
                    http_status=500,
                ) from exc
            logger.info("Model embedding siap dipakai.")
            return self._classifier

    def embed(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        if sample_rate != 16_000:
            raise ApiError(
                ErrorCode.UPLOAD_PROCESSING_FAILED,
                f"Model mengharapkan audio 16kHz, diterima {sample_rate} Hz.",
                http_status=500,
            )
        if samples.size < 160:  # 10ms @16kHz — batas bawah masuk akal
            raise ApiError(
                ErrorCode.UPLOAD_PROCESSING_FAILED,
                "Segmen audio terlalu pendek untuk dihitung embedding-nya.",
            )

        classifier = self._ensure_loaded()
        import torch

        wav = torch.from_numpy(np.ascontiguousarray(samples, dtype=np.float32)).unsqueeze(0)
        with torch.no_grad():
            embedding = classifier.encode_batch(wav)  # (1, 1, dim)
        vector = embedding.squeeze().cpu().numpy().astype(np.float32)

        # Normalisasi L2: IndexFlatIP kemudian setara cosine similarity.
        norm = float(np.linalg.norm(vector))
        if norm <= 1e-9:
            raise ApiError(
                ErrorCode.UPLOAD_PROCESSING_FAILED,
                "Embedding yang dihasilkan model nol — audio tidak valid.",
                http_status=500,
            )
        return vector / norm


_model_singleton: EmbeddingModel | None = None
_singleton_lock = threading.Lock()


def get_embedding_model() -> EmbeddingModel:
    """Singleton lazy model aktif — dipakai worker upload & (nanti) recognition."""
    global _model_singleton
    if _model_singleton is None:
        with _singleton_lock:
            if _model_singleton is None:
                _model_singleton = SpeechBrainEcapaModel()
    return _model_singleton
