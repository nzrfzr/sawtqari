# architecture.md — Arsitektur Sistem SawtQari

## 1. Gambaran Umum
Arsitektur monolitik modular, dijalankan sebagai beberapa container via Docker Compose — cocok untuk deployment personal (single machine/home server), tapi tetap dipisah per tanggung jawab agar komponen (terutama model ML) gampang diganti sesuai PRD.

```
┌─────────────────────┐
│  Frontend (Next.js)  │  ← UI, upload, recorder, dashboard
└──────────┬───────────┘
           │ REST (HTTPS/local)
┌──────────▼───────────┐
│   FastAPI (API layer) │  ← routing, validasi, auth ringan (jika ada)
└──────────┬───────────┘
           │
   ┌───────┴────────┐
   │                 │
┌──▼──────────┐  ┌───▼─────────────┐
│ Recognition │  │  Dataset Worker  │  ← job async (queue)
│  Service    │  │  (upload pipeline)│
└──┬──────────┘  └───┬─────────────┘
   │                  │
   └────────┬─────────┘
            │
   ┌────────▼─────────┐
   │  ML Layer          │  ← SpeechBrain ECAPA-TDNN (terisolasi di services/ml)
   └────────┬─────────┘
            │
   ┌────────▼─────────┐
   │ FAISS + PostgreSQL │
   └───────────────────┘
```

---

## 2. Komponen

### 2.1 Frontend (Next.js)
Tanggung jawab: UI dashboard, form CRUD qari, upload dataset, recorder mikrofon, tampilan hasil recognition, riwayat.
Tidak menyimpan state penting di client selain UI state — semua source of truth di backend.

### 2.2 FastAPI (API layer)
Tanggung jawab: expose REST endpoint (lihat `api.md`), validasi input (Pydantic), delegasi ke `services/` untuk logic bisnis, delegasi ke `workers/` untuk job async.
Route handler dibuat **tipis** — tidak berisi logic ML/audio processing langsung.

### 2.3 Dataset Worker (async job)
Menjalankan pipeline upload dataset di background (lihat §3.1), agar request upload tidak blocking. Implementasi bisa pakai:
- **Sederhana (cocok skala personal):** `BackgroundTasks` bawaan FastAPI, atau task queue ringan seperti `arq`/`RQ` dengan Redis sebagai broker.
- Hindari Celery/Kafka penuh — over-engineered untuk skala personal use, kecuali agent menemukan alasan kuat.

### 2.4 Recognition Service
Menjalankan pipeline recognition (mikrofon/YouTube) — generate embedding dari input baru, query FAISS, jalankan voting, kembalikan hasil.

### 2.5 ML Layer (terisolasi)
Wrapper di sekitar SpeechBrain ECAPA-TDNN, **satu-satunya tempat** yang tahu detail model. Interface-nya sederhana secara sengaja:

```python
class EmbeddingModel:
    def embed(self, audio_segment: np.ndarray, sample_rate: int) -> np.ndarray: ...
    @property
    def version(self) -> str: ...
```

Kalau model diganti, hanya class ini (atau implementasi barunya) yang disentuh — sesuai requirement "mudah mengganti model ML" (PRD §9).

### 2.6 FAISS + PostgreSQL
- **PostgreSQL:** source of truth untuk metadata (qari, dataset, segmen, riwayat, config threshold, dsb) — lihat `database.md`.
- **FAISS:** index vector untuk pencarian similarity cepat, satu index per `model_version` aktif. File index disimpan di volume Docker persisten.

---

## 3. Alur Data

### 3.1 Upload Dataset
```
User upload audio (FE)
   → POST /datasets (BE, buat record status="pending")
   → Worker ambil job dari queue
       1. Convert ke WAV
       2. Normalisasi
       3. Validasi kualitas (durasi/silence/duplikat) → gagal? set status="failed", stop
       4. VAD → potong segmen
       5. Generate embedding per segmen (ML Layer)
       6. Simpan embedding ke FAISS (dengan model_version)
       7. Simpan metadata segmen ke PostgreSQL
       8. Hapus file audio mentah
       9. Update status="done"
   → FE polling/subscribe status, update UI
```

### 3.2 Recognition — Mode Mikrofon
```
User rekam 15-20 detik (FE)
   → POST /recognition/microphone (audio blob)
   → Recognition Service:
       1. Preprocessing ringan (normalisasi)
       2. VAD + segmentasi (segmen lebih sedikit dibanding dataset upload)
       3. Generate embedding per segmen
       4. Query FAISS top-K per segmen
       5. Voting (lihat PRD §6.1) → hasil akhir + Top-5
   → Simpan ke riwayat
   → Response ke FE
```

### 3.3 Recognition — Mode YouTube
```
User paste URL (FE)
   → POST /recognition/youtube {url}
   → Recognition Service (async, FE polling progress):
       1. Download audio (yt-dlp atau sejenis)
          - Jika durasi > threshold (config), ambil sampel beberapa segmen dari total durasi
       2. Convert & normalisasi
       3. VAD + segmentasi
       4. Generate embedding per segmen
       5. Query FAISS + voting
   → Hapus audio setelah selesai
   → Simpan ke riwayat
   → Response/notify ke FE
```

---

## 4. Deployment (Personal Use)
```yaml
# ringkasan docker-compose.yml
services:
  frontend:    # Next.js, port 3000
  backend:     # FastAPI, port 8000
  worker:      # proses job async (bisa 1 image sama dgn backend, command beda)
  postgres:    # port 5432, volume persisten
  # (opsional) redis: jika pakai arq/RQ untuk job queue
volumes:
  postgres_data:
  faiss_index:      # index FAISS disimpan di sini agar persisten antar restart
```

Tidak perlu load balancer, multi-replica, atau orkestrasi Kubernetes — di luar scope personal use (lihat `planning.md` §Out of Scope).

---

## 5. Observability (skala personal, tetap minimal)
- Logging terstruktur (JSON log) untuk request API & job worker — cukup ditulis ke stdout, dilihat via `docker compose logs`.
- Tabel `upload_log` & `recognition_history` di PostgreSQL sudah cukup sebagai "audit trail" tanpa perlu tools monitoring eksternal (Grafana/Prometheus opsional kalau mau, tidak wajib).

---

## 6. Keamanan (proporsional untuk personal use)
- Karena single-user, autentikasi bisa berupa satu password sederhana (basic auth atau session token) jika aplikasi diekspos di luar localhost/jaringan lokal.
- Rate limiting ringan di endpoint recognition (cegah loop tidak sengaja memicu banyak job berat) — cukup in-memory counter, tidak perlu infra khusus.
- Jangan expose FAISS index file atau koneksi PostgreSQL langsung ke internet — hanya lewat API.
