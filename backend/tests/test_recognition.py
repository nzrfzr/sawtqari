"""Unit test logic recognition Fase 3 (tanpa DB/ML): voting PRD §6.1, label, sampling."""
import uuid

import pytest

from app.api.errors import ApiError, ErrorCode
from app.services.recognition import confidence_label, vote_segment_hits
from app.workers.youtube import (
    YOUTUBE_FULL_PROCESS_MAX_SECONDS,
    format_yt_timestamp,
    sampling_windows,
    validate_youtube_url,
)


def test_voting_formula_matches_prd() -> None:
    """skor_akhir = rata-rata(similarity) × (segmen_pilih / total_segmen)."""
    qari_a = uuid.uuid4()
    qari_b = uuid.uuid4()
    # 4 segmen: A dipilih 3 segmen (sim 0.9), B masuk top-K di 3 segmen (0.8, 0.7, 0.95).
    hits = [
        [(qari_a, 0.9), (qari_b, 0.8)],
        [(qari_a, 0.9), (qari_b, 0.7)],
        [(qari_a, 0.9)],
        [(qari_b, 0.95)],
    ]
    votes = vote_segment_hits(hits)
    by_qari = {v.qari_id: v for v in votes}

    # A: rata-rata 0.9 × 3/4 = 67.5; B: (0.8+0.7+0.95)/3 × 3/4 = 61.25.
    assert votes[0].qari_id == qari_a
    assert by_qari[qari_a].score == pytest.approx(67.5, abs=0.01)
    assert by_qari[qari_b].score == pytest.approx(61.25, abs=0.01)
    assert by_qari[qari_a].matched_segments == 3
    assert by_qari[qari_a].total_segments == 4


def test_voting_outlier_cannot_dominate() -> None:
    """PRD §6.1 poin 4: satu segmen noise tidak boleh mendominasi hasil."""
    noise_pick = uuid.uuid4()
    stable_pick = uuid.uuid4()
    hits = [[(noise_pick, 0.99)]] + [[(stable_pick, 0.9)] for _ in range(9)]
    votes = vote_segment_hits(hits)
    assert votes[0].qari_id == stable_pick  # 0.9 × 9/10 = 81 > 0.99 × 1/10 = 9.9


def test_voting_empty_input() -> None:
    assert vote_segment_hits([]) == []


def test_confidence_label_thresholds() -> None:
    assert confidence_label(96.0, 95.0, 85.0) == "Sangat yakin"
    assert confidence_label(95.0, 95.0, 85.0) == "Sangat yakin"
    assert confidence_label(90.0, 95.0, 85.0) == "Kemungkinan besar"
    assert confidence_label(84.9, 95.0, 85.0) == "Tidak ditemukan kecocokan"
    # Threshold configurable — geser angka, label ikut bergeser (agent.md §5.4).
    assert confidence_label(80.0, 90.0, 75.0) == "Kemungkinan besar"


def test_sampling_windows_total_matches_config() -> None:
    windows = sampling_windows(duration_seconds=3600.0, target_seconds=120.0, count=4)
    assert len(windows) == 4
    total = sum(length for _, length in windows)
    assert total == pytest.approx(120.0)
    # Terurut, tidak tumpang tindih, dan di dalam durasi video.
    for i, (start, length) in enumerate(windows):
        assert start >= 0
        assert start + length <= 3600.0
        if i > 0:
            assert start >= windows[i - 1][0] + windows[i - 1][1]


def test_sampling_skips_intro_outro() -> None:
    windows = sampling_windows(duration_seconds=1200.0, target_seconds=120.0, count=4)
    start_pertama = windows[0][0]
    akhir_terakhir = windows[-1][0] + windows[-1][1]
    assert start_pertama >= 1200.0 * 0.05 - 1e-6
    assert akhir_terakhir <= 1200.0 * 0.95 + 1e-6


def test_sampling_short_video_capped_at_duration() -> None:
    # Video hanya sedikit di atas batas full-process: sampling tidak mungkin
    # melebihi durasi aslinya.
    duration = YOUTUBE_FULL_PROCESS_MAX_SECONDS + 1
    windows = sampling_windows(duration_seconds=duration, target_seconds=120.0, count=4)
    assert sum(length for _, length in windows) <= duration


def test_validate_youtube_url() -> None:
    validate_youtube_url("https://www.youtube.com/watch?v=abc123")
    validate_youtube_url("https://youtu.be/abc123")
    with pytest.raises(ApiError) as exc_info:
        validate_youtube_url("https://vimeo.com/12345")
    assert exc_info.value.code == ErrorCode.YOUTUBE_INVALID_URL
    with pytest.raises(ApiError) as exc_info:
        validate_youtube_url("bukan-url")
    assert exc_info.value.code == ErrorCode.YOUTUBE_INVALID_URL


def test_format_yt_timestamp_matches_download_sections_syntax() -> None:
    # Format HH:MM:SS.mmm yang diterima --download-sections yt-dlp.
    assert format_yt_timestamp(0.0) == "0:00:00.000"
    assert format_yt_timestamp(61.5) == "0:01:01.500"
    assert format_yt_timestamp(3600.0) == "1:00:00.000"
    # Video 11 jam (kasus uji nyata) + pembulatan milidetik & clamp negatif.
    assert format_yt_timestamp(11 * 3600 + 12 * 60 + 34.567) == "11:12:34.567"
    assert format_yt_timestamp(59.9996) == "0:01:00.000"
    assert format_yt_timestamp(-5.0) == "0:00:00.000"


def test_sampling_windows_produce_valid_section_bounds() -> None:
    # Window sampling harus selalu membentuk rentang section yang valid
    # (start < end, di dalam durasi) untuk --download-sections.
    windows = sampling_windows(duration_seconds=11 * 3600.0, target_seconds=120.0, count=4)
    for start, length in windows:
        assert length > 0
        assert start < start + length <= 11 * 3600.0
