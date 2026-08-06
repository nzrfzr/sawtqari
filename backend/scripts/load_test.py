"""Uji beban ringan Fase 6 (planning.md) — dijalankan terhadap stack Docker hidup.

Skenario:
1. Upload 3 file audio sekaligus (bersamaan) ke satu qari uji → semua jadi "done".
2. Recognition mikrofon berulang (5x) dengan audio qari yang sudah ada di dataset.
3. Verifikasi angka dashboard & riwayat, lalu bersihkan qari uji (cascade delete)
   sehingga FAISS kembali ke kondisi semula.

Jalankan: .\\.venv\\Scripts\\python.exe scripts/load_test.py
Butuh: stack `docker compose up -d` hidup di localhost:8000.
"""
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np
import soundfile as sf

API = "http://localhost:8000/api"
SAMPLE_WAV = Path(__file__).resolve().parents[2] / "test_qari_sample.wav"
N_UPLOAD = 3
N_RECOGNITION = 5
POLL_TIMEOUT_SECONDS = 240.0
# Kredensial admin seed (migration 0003) - operasi manajemen butuh login (O2/D32).
# Kalau password sudah diganti, ubah nilai ini agar uji beban tetap bisa jalan.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "sawtqari123"


def generate_wav(path: Path, freq_hz: float, seconds: float = 40.0) -> None:
    """Nada sinus + noise kecil 16 kHz mono — cukup energi untuk lolos VAD."""
    rate = 16_000
    t = np.linspace(0.0, seconds, int(rate * seconds), endpoint=False)
    signal = 0.4 * np.sin(2 * np.pi * freq_hz * t)
    signal += 0.02 * np.random.default_rng(int(freq_hz)).normal(size=t.size)
    sf.write(path, signal.astype(np.float32), rate)


def upload_one(client: httpx.Client, qari_id: str, path: Path) -> dict:
    with path.open("rb") as fh:
        response = client.post(
            f"{API}/qari/{qari_id}/datasets",
            files={"file": (path.name, fh, "audio/wav")},
            # Field "name" wajib sesuai api.md §3.
            data={"name": path.stem},
        )
    response.raise_for_status()
    return response.json()


def wait_dataset(client: httpx.Client, dataset_id: str) -> dict:
    deadline = time.monotonic() + POLL_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        dataset = client.get(f"{API}/datasets/{dataset_id}").json()
        if dataset["status"] in ("done", "failed"):
            return dataset
        time.sleep(2.0)
    raise TimeoutError(f"Dataset {dataset_id} tidak selesai dalam {POLL_TIMEOUT_SECONDS:.0f}s")


def main() -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="sawtqari_load_"))
    qari_id: str | None = None
    try:
        with httpx.Client(timeout=120.0) as client:
            # --- Persiapan ---------------------------------------------------
            health = client.get("http://localhost:8000/health").json()
            assert health["database"] == "ok", f"DB belum siap: {health}"

            # Login admin - sesi cookie dipakai otomatis untuk semua request
            # berikutnya di client ini (operasi manajemen dilindungi, O2/D32).
            login = client.post(
                f"{API}/auth/login",
                json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
            )
            assert login.status_code == 200, f"Login gagal: {login.text}"

            baseline = client.get(f"{API}/dashboard/summary").json()
            print(f"[0] Baseline dashboard: {baseline}")

            qari = client.post(
                f"{API}/qari",
                json={"name": "Beban Uji", "category": "injaz", "country": "Uji Beban"},
            ).json()
            qari_id = qari["id"]
            print(f"[1] Qari uji dibuat: {qari_id}")

            # --- Upload bersamaan ---------------------------------------------
            paths = []
            for i in range(N_UPLOAD):
                path = tmp_dir / f"beban_{i}.wav"
                generate_wav(path, freq_hz=220.0 * (i + 1))
                paths.append(path)

            mulai = time.monotonic()
            with ThreadPoolExecutor(max_workers=N_UPLOAD) as pool:
                created = list(pool.map(lambda p: upload_one(client, qari_id, p), paths))
            assert all(c["status"] == "pending" for c in created), created
            print(f"[2] {N_UPLOAD} upload diterima (202) dalam {time.monotonic() - mulai:.2f}s")

            results = [wait_dataset(client, c["id"]) for c in created]
            durasi = time.monotonic() - mulai
            for dataset in results:
                assert dataset["status"] == "done", f"Dataset gagal: {dataset}"
            print(f"[3] Semua {N_UPLOAD} dataset done dalam {durasi:.1f}s total")

            detail = client.get(f"{API}/qari/{qari_id}").json()
            assert detail["dataset_count"] == N_UPLOAD, detail
            assert detail["embedding_count"] > 0, detail
            print(
                f"[4] Qari uji: {detail['dataset_count']} dataset, "
                f"{detail['embedding_count']} embedding masuk FAISS"
            )

            # --- Recognition berulang ------------------------------------------
            audio_bytes = SAMPLE_WAV.read_bytes()
            durations: list[float] = []
            for i in range(N_RECOGNITION):
                t0 = time.monotonic()
                response = client.post(
                    f"{API}/recognition/microphone",
                    files={"audio": ("sampel.wav", audio_bytes, "audio/wav")},
                )
                response.raise_for_status()
                durations.append(time.monotonic() - t0)
                body = response.json()
                print(
                    f"[5.{i + 1}] Recognition {durations[-1]:.1f}s -> "
                    f"confidence {body['result']['confidence']:.1f}% "
                    f"({body['result']['confidence_label']})"
                )
            print(
                f"[6] Recognition {N_RECOGNITION}x: rata-rata "
                f"{sum(durations) / len(durations):.1f}s, max {max(durations):.1f}s"
            )

            # --- Verifikasi dashboard & riwayat ---------------------------------
            after = client.get(f"{API}/dashboard/summary").json()
            assert after["total_dataset"] == baseline["total_dataset"] + N_UPLOAD, after
            assert after["total_embedding"] > baseline["total_embedding"], after
            assert (
                after["total_recognition"] == baseline["total_recognition"] + N_RECOGNITION
            ), after
            assert after["datasets_processing"] == 0, after
            print(f"[7] Dashboard setelah beban: {after}")

            # --- Pembersihan: hapus qari uji (cascade) ---------------------------
            response = client.delete(f"{API}/qari/{qari_id}")
            assert response.status_code == 204
            qari_id = None
            final = client.get(f"{API}/dashboard/summary").json()
            assert final["total_dataset"] == baseline["total_dataset"], final
            assert final["total_embedding"] == baseline["total_embedding"], final
            assert final["total_qari"] == baseline["total_qari"], final
            print(f"[8] Cleanup sukses - FAISS kembali ke {final['total_embedding']} embedding")

        print("\n[HASIL] UJI BEBAN RINGAN LULUS")
    finally:
        # File audio sementara selalu dibersihkan, apapun hasilnya.
        for path in tmp_dir.glob("*.wav"):
            path.unlink(missing_ok=True)
        tmp_dir.rmdir()
        if qari_id:
            print(f"! Qari uji {qari_id} belum terhapus - hapus manual via API.", file=sys.stderr)


if __name__ == "__main__":
    main()
