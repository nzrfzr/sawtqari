"""Unit test pipeline audio murni (tanpa DB): normalisasi, validasi, VAD."""
import shutil
import uuid

import numpy as np
import pytest

from app.api.errors import ApiError, ErrorCode
from app.services import audio

HAS_FFMPEG = shutil.which("ffmpeg") is not None


def _tone(seconds: float, freq: float = 300.0, amplitude: float = 0.5) -> np.ndarray:
    t = np.arange(int(seconds * audio.TARGET_SAMPLE_RATE)) / audio.TARGET_SAMPLE_RATE
    return (amplitude * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def _silent(seconds: float) -> np.ndarray:
    return np.zeros(int(seconds * audio.TARGET_SAMPLE_RATE), dtype=np.float32)


def test_normalize_peak_scales_to_target() -> None:
    samples = _tone(1.0, amplitude=0.1)
    normalized = audio.normalize_peak(samples)
    assert float(np.max(np.abs(normalized))) == pytest.approx(0.95, rel=1e-3)


def test_assess_quality_rejects_short_audio() -> None:
    with pytest.raises(ApiError) as exc_info:
        audio.assess_quality(_tone(10.0))
    assert exc_info.value.code == ErrorCode.DATASET_TOO_SHORT


def test_assess_quality_rejects_mostly_silence() -> None:
    samples = np.concatenate([_tone(5.0), _silent(30.0)])
    with pytest.raises(ApiError) as exc_info:
        audio.assess_quality(samples)
    assert exc_info.value.code == ErrorCode.DATASET_TOO_SILENT


def test_assess_quality_passes_clean_voice_like_signal() -> None:
    samples = _tone(40.0)
    quality = audio.assess_quality(samples)
    assert quality.duration_seconds == pytest.approx(40.0)
    assert quality.silence_ratio < 0.5
    assert len(quality.audio_hash) == 32


def test_audio_hash_stable_for_same_input() -> None:
    samples = _tone(40.0)
    assert audio.compute_audio_hash(audio._rms_frames(samples)) == audio.compute_audio_hash(
        audio._rms_frames(samples)
    )


def test_detect_segments_splits_on_silence_gap() -> None:
    # 3 blok suara dipisah jeda 1 detik (> SILENCE_GAP_SECONDS)
    samples = np.concatenate(
        [_tone(5.0), _silent(1.0), _tone(6.0), _silent(1.0), _tone(4.0)]
    )
    segments = audio.detect_segments(samples)
    assert len(segments) == 3
    assert [s.order_index for s in segments] == [0, 1, 2]
    assert all(s.duration_seconds >= audio.MIN_SEGMENT_SECONDS - 0.1 for s in segments)


def test_detect_segments_splits_long_segment() -> None:
    samples = _tone(45.0)  # tanpa jeda → harus dipotong per MAX_SEGMENT_SECONDS
    segments = audio.detect_segments(samples)
    assert len(segments) >= 2
    assert all(s.duration_seconds <= audio.MAX_SEGMENT_SECONDS + 0.01 for s in segments)


def test_stored_audio_path_derived_from_dataset_id() -> None:
    dataset_id = uuid.uuid4()
    path = audio.stored_audio_path(dataset_id)
    assert path.name == f"{dataset_id}.opus"


@pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg tidak terpasang")
def test_compress_for_storage_produces_opus(tmp_path) -> None:
    wav_path = tmp_path / "input.wav"
    audio.save_wav(wav_path, _tone(2.0))
    opus_path = tmp_path / "arsip" / "output.opus"
    audio.compress_for_storage(wav_path, opus_path)
    assert opus_path.exists()
    assert opus_path.stat().st_size > 0
