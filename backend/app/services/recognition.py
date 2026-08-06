"""Recognition service — pipeline inti Fase 3 (PRD §6, architecture.md §3.2/§3.3).

Alur: normalisasi → VAD/segmentasi → embedding per segmen → cari top-K di FAISS
→ voting berbobot (PRD §6.1) → hasil + Top-5 → simpan riwayat.

Dipakai bersama oleh mode mikrofon (sync) dan YouTube (worker async).
"""
import asyncio
import uuid
from dataclasses import dataclass

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.embedding import Embedding
from app.models.qari import Qari, QariCategory
from app.models.recognition import RecognitionHistory, RecognitionMode
from app.services import audio
from app.services.app_config import get_confidence_thresholds
from app.services.faiss_store import get_faiss_store
from app.services.ml import get_embedding_model

# Top-K kandidat per segmen saat pencarian FAISS (PRD §6.1 poin 1).
TOP_K = 5

# Batas bawah audio recognition — di bawah ini embedding tidak stabil.
# (Berbeda dari MIN_DURATION_SECONDS milik upload dataset: itu untuk kualitas
# dataset, bukan untuk input recognition.)
RECOGNITION_MIN_SECONDS = 5.0


@dataclass
class CandidateVote:
    """Hasil voting satu kandidat qari — format PRD §7."""

    qari_id: uuid.UUID
    score: float  # skor akhir 0–100 (persen)
    avg_similarity: float
    matched_segments: int
    total_segments: int


@dataclass
class TopFiveEntry:
    rank: int
    qari_id: uuid.UUID
    name: str
    category: QariCategory
    score: float
    matched_segments: str  # misal "8/10"


@dataclass
class RecognitionOutcome:
    """Hasil lengkap satu recognition — siap dipetakan ke response api.md §4."""

    qari_id: uuid.UUID | None
    name: str | None
    category: QariCategory | None
    confidence: float
    confidence_label: str
    top5: list[TopFiveEntry]
    model_version: str
    history_id: uuid.UUID


def vote_segment_hits(
    hits_per_segment: list[list[tuple[uuid.UUID, float]]],
) -> list[CandidateVote]:
    """Voting antar segmen sesuai PRD §6.1 (bobot similarity, bukan mayoritas).

    Input: untuk tiap segmen, daftar (qari_id, cosine similarity) dari top-K
    FAISS — sudah didedupe jadi satu skor terbaik per qari per segmen.

    skor_akhir(qari) = rata-rata(similarity) × (jumlah_segmen_pilih_qari / total_segmen)
    """
    total_segments = len(hits_per_segment)
    if total_segments == 0:
        return []

    per_qari: dict[uuid.UUID, list[float]] = {}
    for hits in hits_per_segment:
        for qari_id, similarity in hits:
            per_qari.setdefault(qari_id, []).append(similarity)

    votes: list[CandidateVote] = []
    for qari_id, sims in per_qari.items():
        avg = float(np.mean(sims))
        score = avg * (len(sims) / total_segments) * 100.0
        votes.append(
            CandidateVote(
                qari_id=qari_id,
                score=round(score, 2),
                avg_similarity=avg,
                matched_segments=len(sims),
                total_segments=total_segments,
            )
        )
    votes.sort(key=lambda v: v.score, reverse=True)
    return votes


def confidence_label(confidence: float, threshold_high: float, threshold_medium: float) -> str:
    """Label sesuai PRD §12; threshold dari app_config, bukan hardcode (§5.4)."""
    if confidence >= threshold_high:
        return "Sangat yakin"
    if confidence >= threshold_medium:
        return "Kemungkinan besar"
    return "Tidak ditemukan kecocokan"


async def _embed_segments(
    samples: np.ndarray, segments: list[audio.Segment]
) -> np.ndarray:
    """Embed tiap segmen; inferensi torch di thread agar event loop tidak macet."""
    model = get_embedding_model()
    vectors: list[np.ndarray] = []
    for seg in segments:
        start = int(seg.start_seconds * audio.TARGET_SAMPLE_RATE)
        end = min(start + int(seg.duration_seconds * audio.TARGET_SAMPLE_RATE), samples.size)
        vector = await asyncio.to_thread(
            model.embed, samples[start:end], audio.TARGET_SAMPLE_RATE
        )
        vectors.append(vector)
    return np.vstack(vectors)


async def recognize_samples(
    session: AsyncSession,
    samples: np.ndarray,
    mode: RecognitionMode,
    input_reference: str | None = None,
) -> RecognitionOutcome:
    """Pipeline penuh recognition dari audio PCM 16kHz mono yang sudah dimuat.

    Tidak pernah melempar error untuk kasus "tidak ketemu" — sesuai api.md §4,
    confidence rendah dibalas 200 dengan result.qari_id=null.
    """
    samples = audio.normalize_peak(samples)
    model = get_embedding_model()

    segments = audio.detect_segments(samples)
    votes: list[CandidateVote] = []
    if segments:
        vectors = await _embed_segments(samples, segments)
        store = get_faiss_store()
        scores, ids = store.search(model.version, vectors, k=TOP_K)

        # Petakan faiss_id -> qari_id (denormalisasi di tabel embedding).
        unique_ids = {int(fid) for row in ids for fid in row if int(fid) != -1}
        faiss_to_qari: dict[int, uuid.UUID] = {}
        if unique_ids:
            rows = (
                await session.execute(
                    select(Embedding.faiss_id, Embedding.qari_id).where(
                        Embedding.faiss_id.in_(unique_ids)
                    )
                )
            ).all()
            faiss_to_qari = {row.faiss_id: row.qari_id for row in rows}

        hits_per_segment: list[list[tuple[uuid.UUID, float]]] = []
        for row_scores, row_ids in zip(scores, ids, strict=True):
            best_per_qari: dict[uuid.UUID, float] = {}
            for similarity, fid in zip(row_scores, row_ids, strict=True):
                if int(fid) == -1:  # slot kosong saat index < K
                    continue
                qari_id = faiss_to_qari.get(int(fid))
                if qari_id is None:
                    continue
                similarity = float(similarity)
                if qari_id not in best_per_qari or similarity > best_per_qari[qari_id]:
                    best_per_qari[qari_id] = similarity
            hits_per_segment.append(list(best_per_qari.items()))
        votes = vote_segment_hits(hits_per_segment)

    threshold_high, threshold_medium = await get_confidence_thresholds(session)

    # Perkaya kandidat dengan nama & kategori qari; kandidat yatim (baris qari
    # hilang — seharusnya mustahil karena FK) dibuang dari Top-5.
    qari_info: dict[uuid.UUID, Qari] = {}
    if votes:
        qaris = await session.scalars(
            select(Qari).where(Qari.id.in_([v.qari_id for v in votes[:TOP_K]]))
        )
        qari_info = {q.id: q for q in qaris}
        votes = [v for v in votes if v.qari_id in qari_info]

    best = votes[0] if votes else None
    confidence = best.score if best else 0.0

    # Qari utama hanya diisi kalau melewati threshold medium (PRD §12 & §16).
    result_qari_id: uuid.UUID | None = None
    name: str | None = None
    category: QariCategory | None = None
    if best is not None and confidence >= threshold_medium:
        result_qari_id = best.qari_id
        name = qari_info[best.qari_id].name
        category = qari_info[best.qari_id].category

    top5 = [
        TopFiveEntry(
            rank=i + 1,
            qari_id=v.qari_id,
            name=qari_info[v.qari_id].name,
            category=qari_info[v.qari_id].category,
            score=v.score,
            matched_segments=f"{v.matched_segments}/{v.total_segments}",
        )
        for i, v in enumerate(votes[:TOP_K])
    ]

    # Simpan riwayat (PRD §13) — snapshot Top-5 ikut tersimpan (database.md).
    history = RecognitionHistory(
        mode=mode,
        input_reference=input_reference,
        result_qari_id=result_qari_id,
        confidence=confidence,
        top5_json=[
            {
                "rank": e.rank,
                "qari_id": str(e.qari_id),
                "name": e.name,
                "category": e.category.value,
                "score": e.score,
                "matched_segments": e.matched_segments,
            }
            for e in top5
        ],
        model_version=model.version,
    )
    session.add(history)
    await session.commit()

    return RecognitionOutcome(
        qari_id=result_qari_id,
        name=name,
        category=category,
        confidence=confidence,
        confidence_label=confidence_label(confidence, threshold_high, threshold_medium),
        top5=top5,
        model_version=model.version,
        history_id=history.id,
    )
