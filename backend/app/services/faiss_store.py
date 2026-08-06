"""Service FAISS — satu index per `model_version` (database.md §3, agent.md §5.3).

- Index dasar `IndexFlatIP` (inner product == cosine similarity karena vektor
  dinormalisasi L2) dibungkus `IndexIDMap` agar tiap vektor punya ID integer
  eksplisit yang dipetakan ke kolom `embedding.faiss_id`.
- File index: `{faiss_index_dir}/{model_version}.index` — di Docker hidup di
  volume `faiss_index` agar persisten antar restart.
- Setiap mutasi (add/remove) langsung di-save; skala personal membuat
  strategi sederhana ini cukup tanpa kehilangan data.
"""
import logging
import re
import threading
import uuid
from pathlib import Path

import numpy as np

from app.api.errors import ApiError, ErrorCode
from app.core.config import settings

logger = logging.getLogger(__name__)

# ID FAISS harus int64 positif. Diambil 63 bit acak dari uuid4 — ruang 2^63
# membuat tabrakan praktis mustahil di skala personal.
_FAISS_ID_MASK = (1 << 63) - 1


def new_faiss_id() -> int:
    return uuid.uuid4().int & _FAISS_ID_MASK


class FaissStore:
    """Cache index FAISS per model_version, aman untuk akses serial (lock)."""

    def __init__(self, index_dir: str | None = None, dim: int | None = None) -> None:
        self._dir = Path(index_dir or settings.faiss_index_dir)
        self._dim = dim or settings.embedding_dim
        self._indexes: dict[str, object] = {}
        self._lock = threading.RLock()

    @staticmethod
    def _safe_name(model_version: str) -> str:
        name = re.sub(r"[^A-Za-z0-9._-]", "_", model_version)
        if not name:
            raise ApiError(
                ErrorCode.UPLOAD_PROCESSING_FAILED,
                f"model_version tidak valid: '{model_version}'.",
                http_status=500,
            )
        return name

    def _path(self, model_version: str) -> Path:
        return self._dir / f"{self._safe_name(model_version)}.index"

    def _load(self, model_version: str):
        import faiss  # lazy: modul ini boleh di-import tanpa faiss terpasang

        with self._lock:
            index = self._indexes.get(model_version)
            if index is not None:
                return index
            path = self._path(model_version)
            if path.exists():
                index = faiss.read_index(str(path))
                logger.info("FAISS index %s dimuat (%s vektor).", path.name, index.ntotal)
            else:
                base = faiss.IndexFlatIP(self._dim)
                index = faiss.IndexIDMap(base)
                logger.info("FAISS index %s dibuat baru (dim=%s).", path.name, self._dim)
            self._indexes[model_version] = index
            return index

    def _save(self, model_version: str) -> None:
        import faiss

        with self._lock:
            index = self._indexes.get(model_version)
            if index is None:
                return
            self._dir.mkdir(parents=True, exist_ok=True)
            path = self._path(model_version)
            tmp_path = path.with_suffix(".index.tmp")
            faiss.write_index(index, str(tmp_path))
            tmp_path.replace(path)  # atomik: jangan korup index jika mati mendadak

    def count(self, model_version: str) -> int:
        return int(self._load(model_version).ntotal)

    def add(self, model_version: str, vectors: np.ndarray, ids: list[int]) -> None:
        """Tambah vektor (harus sudah L2-normalized float32, shape (n, dim))."""
        index = self._load(model_version)
        if len(ids) != vectors.shape[0]:
            raise ValueError("Jumlah id harus sama dengan jumlah vektor.")
        with self._lock:
            index.add_with_ids(
                np.ascontiguousarray(vectors, dtype=np.float32),
                np.asarray(ids, dtype=np.int64),
            )
        self._save(model_version)

    def remove(self, model_version: str, ids: list[int]) -> int:
        """Hapus vektor by faiss_id (agent.md §5.3: remove_ids, bukan rebuild)."""
        if not ids:
            return 0
        import faiss

        index = self._load(model_version)
        before = int(index.ntotal)
        selector = faiss.IDSelectorBatch(np.asarray(ids, dtype=np.int64))
        with self._lock:
            index.remove_ids(selector)
        self._save(model_version)
        return before - int(index.ntotal)

    def search(
        self, model_version: str, query: np.ndarray, k: int
    ) -> tuple[np.ndarray, np.ndarray]:
        """Cari top-k. Return (scores, faiss_ids); scores = cosine similarity."""
        index = self._load(model_version)
        k = min(k, int(index.ntotal))
        if k <= 0:
            return np.empty((query.shape[0], 0), dtype=np.float32), np.empty(
                (query.shape[0], 0), dtype=np.int64
            )
        queries = np.atleast_2d(np.ascontiguousarray(query, dtype=np.float32))
        scores, ids = index.search(queries, k)
        return scores, ids

    def get_vectors(self, model_version: str, ids: list[int]) -> np.ndarray:
        """Ambil vektor by faiss_id — dipakai validasi akurasi (PRD §11).

        IndexIDMap tidak implement reconstruct(), jadi petakan faiss_id ->
        posisi baris via id_map lalu reconstruct dari index dasar (IndexFlatIP).
        """
        import faiss

        index = self._load(model_version)
        id_map = faiss.vector_to_array(index.id_map).tolist()
        posisi = {fid: i for i, fid in enumerate(id_map)}
        sub_index = faiss.downcast_index(index.index)

        vectors = []
        for fid in ids:
            row = posisi.get(int(fid))
            if row is None:
                raise ApiError(
                    ErrorCode.UPLOAD_PROCESSING_FAILED,
                    f"faiss_id {fid} tidak ditemukan di index {model_version}.",
                    http_status=500,
                )
            vectors.append(sub_index.reconstruct(row))
        return np.asarray(vectors, dtype=np.float32)


_store_singleton: FaissStore | None = None
_store_lock = threading.Lock()


def get_faiss_store() -> FaissStore:
    """Singleton store — satu proses, index di-cache di memory (database.md §3)."""
    global _store_singleton
    if _store_singleton is None:
        with _store_lock:
            if _store_singleton is None:
                _store_singleton = FaissStore()
    return _store_singleton
