"""Unit test FAISS store (database.md §3) — tanpa DB, tanpa model ML."""
import numpy as np
import pytest

pytest.importorskip("faiss", reason="faiss-cpu belum terpasang di environment ini")

from app.services.faiss_store import FaissStore, new_faiss_id  # noqa: E402

DIM = 8


def _normalized(rng: np.random.Generator, n: int) -> np.ndarray:
    vectors = rng.standard_normal((n, DIM)).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors


def test_new_faiss_id_positive_and_unique() -> None:
    ids = {new_faiss_id() for _ in range(1000)}
    assert len(ids) == 1000
    assert all(0 < i < 2**63 for i in ids)


def test_add_and_search_returns_nearest(tmp_path) -> None:
    store = FaissStore(index_dir=str(tmp_path), dim=DIM)
    rng = np.random.default_rng(7)
    vectors = _normalized(rng, 5)
    ids = [new_faiss_id() for _ in range(5)]
    store.add("ecapa-tdnn-v1", vectors, ids)
    assert store.count("ecapa-tdnn-v1") == 5

    scores, found = store.search("ecapa-tdnn-v1", vectors[2], k=3)
    assert found[0][0] == ids[2]
    assert scores[0][0] == pytest.approx(1.0, abs=1e-5)  # cosine diri sendiri


def test_remove_ids_menghapus_vektor(tmp_path) -> None:
    store = FaissStore(index_dir=str(tmp_path), dim=DIM)
    rng = np.random.default_rng(11)
    vectors = _normalized(rng, 4)
    ids = [new_faiss_id() for _ in range(4)]
    store.add("ecapa-tdnn-v1", vectors, ids)

    removed = store.remove("ecapa-tdnn-v1", ids[:2])
    assert removed == 2
    assert store.count("ecapa-tdnn-v1") == 2

    scores, found = store.search("ecapa-tdnn-v1", vectors[0], k=5)
    assert ids[0] not in found[0].tolist()


def test_index_persisten_antar_instans(tmp_path) -> None:
    rng = np.random.default_rng(13)
    vectors = _normalized(rng, 3)
    ids = [new_faiss_id() for _ in range(3)]

    store_a = FaissStore(index_dir=str(tmp_path), dim=DIM)
    store_a.add("ecapa-tdnn-v1", vectors, ids)

    store_b = FaissStore(index_dir=str(tmp_path), dim=DIM)
    assert store_b.count("ecapa-tdnn-v1") == 3
    _, found = store_b.search("ecapa-tdnn-v1", vectors[1], k=1)
    assert found[0][0] == ids[1]


def test_get_vectors_round_trip(tmp_path) -> None:
    store = FaissStore(index_dir=str(tmp_path), dim=DIM)
    rng = np.random.default_rng(19)
    vectors = _normalized(rng, 3)
    ids = [new_faiss_id() for _ in range(3)]
    store.add("ecapa-tdnn-v1", vectors, ids)

    fetched = store.get_vectors("ecapa-tdnn-v1", [ids[1], ids[0]])
    np.testing.assert_allclose(fetched[0], vectors[1], atol=1e-6)
    np.testing.assert_allclose(fetched[1], vectors[0], atol=1e-6)


def test_index_terpisah_per_model_version(tmp_path) -> None:
    store = FaissStore(index_dir=str(tmp_path), dim=DIM)
    rng = np.random.default_rng(17)
    store.add("ecapa-tdnn-v1", _normalized(rng, 2), [new_faiss_id(), new_faiss_id()])
    store.add("ecapa-tdnn-v2", _normalized(rng, 3), [new_faiss_id() for _ in range(3)])
    assert store.count("ecapa-tdnn-v1") == 2
    assert store.count("ecapa-tdnn-v2") == 3
