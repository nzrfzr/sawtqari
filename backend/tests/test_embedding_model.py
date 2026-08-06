"""Unit test ML layer (services/ml) — tanpa memuat model kecuali diminta.

Test model sungguhan (download weights ~80MB + inferensi torch) hanya jalan
jika env `SAWTQARI_ML_TESTS=1` di-set, supaya `pytest -q` default tetap cepat.
"""
import os

import numpy as np
import pytest

from app.api.errors import ApiError, ErrorCode
from app.services.ml import MODEL_VERSION, SpeechBrainEcapaModel

RUN_ML_TESTS = bool(os.environ.get("SAWTQARI_ML_TESTS"))
needs_model = pytest.mark.skipif(
    not RUN_ML_TESTS, reason="set SAWTQARI_ML_TESTS=1 untuk menjalankan test model nyata"
)


def test_version_stabil() -> None:
    assert SpeechBrainEcapaModel().version == MODEL_VERSION == "ecapa-tdnn-v1"


def test_embed_tolak_sample_rate_salah() -> None:
    model = SpeechBrainEcapaModel()
    with pytest.raises(ApiError) as exc_info:
        model.embed(np.zeros(16_000, dtype=np.float32), sample_rate=8_000)
    assert exc_info.value.code == ErrorCode.UPLOAD_PROCESSING_FAILED


def test_embed_tolak_segmen_terlalu_pendek() -> None:
    model = SpeechBrainEcapaModel()
    with pytest.raises(ApiError) as exc_info:
        model.embed(np.zeros(100, dtype=np.float32), sample_rate=16_000)
    assert exc_info.value.code == ErrorCode.UPLOAD_PROCESSING_FAILED


@needs_model
def test_embed_model_sungguhan_normalisasi_l2() -> None:
    pytest.importorskip("speechbrain")
    model = SpeechBrainEcapaModel()
    rng = np.random.default_rng(3)
    samples = rng.standard_normal(3 * 16_000).astype(np.float32) * 0.1

    vector = model.embed(samples, sample_rate=16_000)
    assert vector.shape == (192,)
    assert float(np.linalg.norm(vector)) == pytest.approx(1.0, abs=1e-4)

    # Deterministik: audio sama → embedding hampir identik (cosine ≈ 1).
    vector_2 = model.embed(samples, sample_rate=16_000)
    assert float(vector @ vector_2) == pytest.approx(1.0, abs=1e-4)
