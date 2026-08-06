"""Validasi kualitas embedding + usulan kalibrasi threshold (PRD §11).

Cara pakai (dari folder backend/, stack Docker/DB lokal harus hidup):

    .\\.venv\\Scripts\\python.exe scripts\\validate_embeddings.py

Yang diukur:
- Similarity intra-qari  : antar segmen qari yang SAMA  (harus tinggi)
- Similarity antar-qari  : antar segmen qari BERBEDA    (harus rendah)

Dari distribusinya diusulkan threshold medium (batas "kemungkinan besar"):
titik tengah antara max antar-qari dan min intra-qari. Angka final tetap
keputusan manusia — tulis hasilnya ke `app_config` via SQL kalau setuju.

Keterbatasan: dengan <2 qari berisi data, hanya intra-qari yang terukur.
"""
import asyncio
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from sqlalchemy import select  # noqa: E402

from app.core.database import SessionLocal  # noqa: E402
from app.models.embedding import Embedding  # noqa: E402
from app.services.faiss_store import get_faiss_store  # noqa: E402


def _pairwise_cosine(vectors: np.ndarray) -> list[float]:
    sims = vectors @ vectors.T
    n = vectors.shape[0]
    return [float(sims[i, j]) for i, j in combinations(range(n), 2)]


async def main() -> None:
    async with SessionLocal() as session:
        rows = (
            await session.scalars(select(Embedding).where(Embedding.is_active.is_(True)))
        ).all()

    if not rows:
        print("Belum ada embedding aktif — upload dataset dulu sebelum validasi.")
        return

    store = get_faiss_store()

    # Kelompokkan faiss_id per (model_version, qari_id)
    grouped: dict[tuple[str, object], list[int]] = {}
    for row in rows:
        grouped.setdefault((row.model_version, row.qari_id), []).append(row.faiss_id)

    intra_all: list[float] = []
    inter_all: list[float] = []
    for (model_version, _), faiss_ids in grouped.items():
        vectors = store.get_vectors(model_version, faiss_ids)
        sims = _pairwise_cosine(vectors)
        intra_all.extend(sims)
        if sims:
            print(f"qari {str(_)[:8]}… ({model_version}): {len(faiss_ids)} embedding, "
                  f"intra mean={np.mean(sims):.3f} min={np.min(sims):.3f}")

    # Similarity antar-qari: bandingkan mean-embedding antar qari versi model sama
    qari_vectors: dict[str, dict[object, np.ndarray]] = {}
    for (model_version, qari_id), faiss_ids in grouped.items():
        vectors = store.get_vectors(model_version, faiss_ids)
        centroid = vectors.mean(axis=0)
        centroid /= np.linalg.norm(centroid) or 1.0
        qari_vectors.setdefault(model_version, {})[qari_id] = centroid

    for model_version, centroids in qari_vectors.items():
        keys = list(centroids)
        for a, b in combinations(keys, 2):
            score = float(centroids[a] @ centroids[b])
            inter_all.append(score)
            print(f"inter-qari ({model_version}): cosine centroid = {score:.3f}")

    print("\n=== Ringkasan ===")
    if intra_all:
        print(f"Intra-qari : n={len(intra_all)} mean={np.mean(intra_all):.3f} "
              f"min={np.min(intra_all):.3f}")
    else:
        print("Intra-qari : tidak terukur (tiap qari baru punya 1 embedding).")
    if inter_all:
        print(f"Antar-qari : n={len(inter_all)} mean={np.mean(inter_all):.3f} "
              f"max={np.max(inter_all):.3f}")
        if intra_all:
            low, high = float(np.max(inter_all)), float(np.min(intra_all))
            if low < high:
                suggested = int(round((low + high) / 2 * 100))
                print(f"\nUsulan confidence_threshold_medium = {suggested} "
                      f"(titik tengah max-antar {low:.2f} ↔ min-intra {high:.2f}).")
                print("Update via SQL: UPDATE app_config SET value='<angka>' "
                      "WHERE key='confidence_threshold_medium';")
            else:
                print("\nPeringatan: distribusi overlap — model belum bisa memisahkan "
                      "qari ini dengan aman; pertimbangkan tambah data/fine-tuning.")
    else:
        print("Antar-qari : tidak terukur — butuh ≥2 qari dengan data (PRD §11).")


if __name__ == "__main__":
    asyncio.run(main())
